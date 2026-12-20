---
date: 2026-12-20
---

> [第3章の共有ノート](https://chatgpt.com/share/6b274c60-81d4-83ee-b28a-31fd5b09fb6c)を分割した学習メモ。過去の実験や設計に関する記述は共有ノートの記録であり、この Wiki への掲載時に再実行した結果ではない。

# 実験編：自分で第3章の仕組みを確かめる

2025年11〜12月に小さなKVSや行・列指向のモックを検討し、2026年5〜7月に複数DBエンジンを実際に比較する構成へ発展させた。ここでは確認できた会話と保存済みシステム設計図から、再現できる検証計画として整理する。以前の実測グラフの原データ・数値・実行条件は今回確認できなかったため、結果の順位や時間は再現したと主張しない。

## 実験A：小さな永続ストレージを自作する

| 段階 | 何を作るか | 何を観察するか |
|---|---|---|
| A1 | 追記ログ＋線形探索 | 更新でもファイルサイズが増える、最新値を探す費用 |
| A2 | keydir（key→offset）を追加 | Point Read時に読み出す位置数が減る |
| A3 | セグメント分割＋マージ | 古い値が整理される、マージの入出力、作業容量 |
| A4 | 整列SSTable＋疎な索引 | キー範囲検索・二分探索、ブロックスキップ |
| A5 | Memtable＋複数SSTable＋墓石 | flush・新旧の競合・削除の扱い |
| A6 | Bloom filter、compaction | 不存在検索のファイル候補数、増幅率 |
| A7 | B-tree型ページ比較モック | 木の高さ、ページ分割、ローカリティ |
| A8 | 障害を模した途中終了 | 末尾の未完レコード、WALの必要性、回復確認 |

小さなログではページや媒体の性能を忠実に再現するより、まずどのデータ構造にどの順番でアクセスしているかを記録する。実機でクラッシュ耐性を試すときは本番データでなく破棄可能な作業ディレクトリで行う。

### ミニLSMの擬似コード

```python
class MiniLSM:
    # 教育用: 同時実行・WAL・耐久性・Bloom・永続化は省略
    TOMBSTONE = object()

    def __init__(self, limit=4):
        self.mem = {}
        self.runs = []       # 古い順
        self.limit = limit

    def put(self, key, value):
        self.mem[key] = value
        if len(self.mem) >= self.limit:
            self.flush()

    def delete(self, key):
        self.put(key, self.TOMBSTONE)

    def flush(self):
        if self.mem:
            # 実際のSSTableならキー順の不変ファイルを作る
            self.runs.append(tuple(sorted(self.mem.items())))
            self.mem.clear()

    def get(self, key):
        if key in self.mem:
            v = self.mem[key]
            return None if v is self.TOMBSTONE else v
        for run in reversed(self.runs):
            # 実際は疎な索引やBloom等で選別する
            left, right = 0, len(run)
            while left < right:
                mid = (left + right) // 2
                if run[mid][0] < key:
                    left = mid + 1
                else:
                    right = mid
            if left < len(run) and run[left][0] == key:
                v = run[left][1]
                return None if v is self.TOMBSTONE else v
        return None

    def compact_all(self):
        # このモックでは全runが対象でスナップショットなし。
        self.flush()
        latest = {}
        for run in self.runs:
            latest.update(run)
        self.runs = [tuple(sorted(
            (k, v) for k, v in latest.items()
            if v is not self.TOMBSTONE
        ))]
```

上記はRAM上の動作検証モデル。実物のSSTableとWALを作るにはファイル形式、レコード境界、更新順、atomicな参照切替、fsync等が必要。マージも全件辞書に載せず、整列済みrunのイテレータで順次処理するのが実機に近い。compact_allで墓石を捨てられるのは、全runを対象にし、古い値が他の場所に残らず、スナップショットや分散レプリカがないという前提に限定。

検証例：

```python
db = MiniLSM(limit=2)
db.put(1, "old")
db.put(2, "keep")
db.put(1, "new")
db.delete(2)
assert db.get(1) == "new"
assert db.get(2) is None
db.compact_all()
assert db.get(1) == "new"
assert db.get(2) is None
assert db.get(99) is None
assert db.runs == [((1, "new"),)]
```

## 実験B：行指向と列指向のモック

以前の案では、Pythonで社員データ（id, age, salary, department）を生成し、RowStoreはlist of dict、ColumnStoreはdict of listsを使って比較した。これはアクセスパターンを理解する第一歩で、ディスクI/OではなくPythonオブジェクトとメモリアクセスの費用を測るモックである。

| 検証 | RowStore | ColumnStore |
|---|---|---|
| SUM(salary) | 各行からsalaryを取り出す | salary列をまとめて走査 |
| SUM(salary) WHERE department='IT' | 各行の両属性を確認 | departmentとsalary列だけを使う |
| ID一件の全属性 | ID索引があれば一行取得 | 列ごとの同じ位置から組立て |
| 複数列のグループ集計 | 行ごとに分類・加算 | グループ列と数値列を走査 |
| RLE・辞書圧縮 | 値が列単位で連続しない | 低種類の列で圧縮しやすい可能性 |

### 再現可能なファイル構成

```text
row_column_lab/
  data_generator.py
  row_store.py
  column_store.py
  benchmark.py
  results/
  README.md
```

以前のエラー：argparseで --query sum_salary が未認識だった。CLIにオプションを追加しなければ使えない。

```python
import argparse
from datetime import datetime
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--rows", type=int, default=100_000)
parser.add_argument("--query", choices=[
    "sum_salary", "filter_sum", "point_read"
], default="sum_salary")
args = parser.parse_args()

outdir = Path("results")
outdir.mkdir(parents=True, exist_ok=True)
path = outdir / f"result_{datetime.now():%y%m%d%H%M%S}.txt"
# ここで実験・結果記録を行う
```

openだけでは存在しない親ディレクトリを作れないためPath.mkdirを先に使う。ファイル名の時刻には分の %M と月の %m が違う点に注意。ここまでのCLIコードは骨格で、実験のmainループは別途実装する。

### メモリ内のモックからディスク比較に進む

より物理構造に近い学習用に、同じ固定長整数4列をstructでバイナリに保存し、行指向ファイルと1列ずつのファイルを比較する。データ内容、件数、返却値、演算方法を揃える。例えばid, age, salary, dept_idを各4バイトで保存する。

```text
行ファイル:  [id,age,salary,dept][id,age,salary,dept] ...
列ファイル:  id.bin, age.bin, salary.bin, dept.bin
```

SUM(salary)で全行ファイルを順に走査した場合の論理読込は16×Nバイト。salary.binのみを読むなら4×Nバイト。N=100,000なら1,600,000 Bと400,000 Bで4倍差。このバイト数は説明における明示的なread量で、OSの先読みやキャッシュ、ファイルシステム物理I/Oは含まない。CPU時間も別に測る。次の段階としてParquet/DuckDB等の実際の列指向処理と、行指向SQLite/PostgreSQLで同じデータを比較できる。

## 実験C：B-tree系・LSM系の実エンジン比較

### 以前のSpring Bootアプリの構成

2026年7月に作ったシステム設計図から、次の構成を確認できた。

```text
Browser／Chart.js UI
       ↓ HTTP /api/benchmark/*
Spring Boot（Embedded Tomcat / Spring MVC）
  BenchmarkController
       ↓
  BenchmarkOrchestrator（Runner選択、実行管理）
       ↓
  DbBenchmarkRunner（共通IF）
   ├─ JDBC runner → HikariCP/JdbcTemplate → PostgreSQL・MySQL・CockroachDB
   ├─ CQL runner  → DataStax Java Driver → Cassandra・ScyllaDB
   └─ RocksDbRunner → JNI → アプリ内のローカルRocksDBファイル

  LatencyTracker（avg/p95/p99等）
  CpuMonitor（Docker Engine API / コンテナ情報）
  メトリクス（CPU、Write Amplification等）
```

Docker Composeで複数DBを起動し、Runnerが対象DBにテスト用スキーマを準備、指定シナリオを実行、計測結果を返し、後処理する方針。RocksDBは組み込みでアプリプロセス内のファイルを扱う。DBエンジンごとの設定・検証を共通IFの裏側に閉じ込める発想だった。

共有ノートではベンチマーク基盤とアプリの設計図にも言及しているが、元の図は公開用 Markdown に含まれていないため、ここでは上の文章による構成説明を参照する。

**設計図の分類の補正**　以前の図にCockroachDBがB-tree/distributed SQLと記載されていたが、現在の一般的なCockroachDBはPebbleというLSM系ストレージエンジンを使う（旧バージョンでRocksDBも使われた）。SQLの主キー・セカンダリインデックスという論理アクセス経路を持つことと、物理的にB-treeを採用することは区別する。[Cockroach LabsのPebble解説](https://www.cockroachlabs.com/blog/bulk-ingestion-and-index-backfills/)

| 実験対象（当時の図） | 主な物理ストレージ構造 | 比較時の注意 |
|---|---|---|
| PostgreSQL 16 | Heap＋B-tree等の索引 | JDBC、MVCC、WAL、索引と本体の2段探索 |
| Percona MySQL 8 / InnoDB | クラスタ化B-tree系 | JDBC、redo/undo、バッファプール、主キー配置 |
| Percona MySQL 8 / MyRocks | RocksDBベースのLSM | 対象ビルドのエンジン対応と設定を要確認 |
| CockroachDB | SQL→分散KV→Pebble（LSM系） | 分散SQL・合意形成・トランザクションの費用 |
| Cassandra | LSM系（SSTable/commit log） | CQL、パーティション、整合性レベル、レプリカ |
| ScyllaDB | LSM系 | CQL、CPUシャード、I/O・コンパクションの実装 |
| RocksDB（JNI） | 組み込みLSM | SQL解析・接続・ネットワークなし。耐久設定を比較する |

同じLSMでも物理配置、コンパクション方針、クライアント経路、整合性が異なる。Percona MySQLで双方のエンジンを比較できる構成ならSQL・ドライバをある程度そろえられるが、当該イメージが両方式を有効にしているかと機能制約は別途確認する。組み込みRocksDBとリモートSQLの結果は、エンジンの純粋な差ではなくエンドツーエンドの製品差として読む。

### 共通Runnerの考え方（再設計例）

```java
interface DbBenchmarkRunner {
    String engineName();
    void setupSchema(BenchmarkConfig config);
    void loadInitialData(BenchmarkConfig config);
    void runWarmup(BenchmarkConfig config);
    BenchmarkResult runScenario(BenchmarkConfig config);
    void teardown();
}
```

BenchmarkConfigでデータ件数、データサイズ、操作数、同時実行数、シナリオ、キー分布、seed、耐久性設定の識別子を持つ。BenchmarkResultでは各シナリオの成功／失敗件数、レイテンシ分布、計測区間、メトリクスのサンプル、エンジン設定やバージョンを返す。異なる能力のDBに無理に同じSQLを実行させるのではなく、同じ意味の操作（GET、PUTなど）を各ドライバで実装する。rangeは返却行を同じにする。

```text
benchmark-app/
  src/main/java/.../
    controller/
    config/
    orchestrator/
    engine/
      DbBenchmarkRunner.java
      postgres/
      innodb/
      myrocks/
      cockroach/
      cassandra/
      scylla/
      rocksdb/
    scenario/
    metrics/
      LatencyTracker.java
      CpuMonitor.java
      StorageMetricsCollector.java
    result/
  src/main/resources/
    static/
    application.yml
  compose.yaml
  scripts/
    benchmark.sh
    verify-result.sh
  results/
    <run-id>/
      config.json
      metrics.json
      latency.csv
      summary.md
```

かつて「metricsディレクトリは作れない？scriptsがシナリオ？」「エンジンが増えても組合せで比較できる？」と相談していた。上の構造はその考えを再構成した例。scenarioは操作内容とデータの生成、engineは実行方法、metricsは計測、scriptsは起動・設定・オーケストレーション等と責務を分離する。DockerでもJavaコードのengineディレクトリは同じ組織化でよい。composeはどの外部サービスを起動するかの担当。Dockerソケットへのアクセスはホストに対し強い権限を持ち得るので検証環境に限定し、必要なら収集経路を分離する。

### 評価シナリオ（以前の計画を再構成）

| シナリオ | 例（教育用の規模） | 何を評価するか |
|---|---|---|
| Insert Only | 空DBに100万件。連番キー／ランダムキーの2条件 | 初期書込み、page split、flush、compaction |
| Update Heavy | 同じ10万件のキーへ100万更新 | 古い版、WAL、compactionやvacuumの影響 |
| Point Read | 既存キーのランダム取得。不存在GETを別に測定 | ページ／run探索、キャッシュ、Bloom |
| Range Read | 同じ100件/1000件をキー範囲で取得 | 葉の走査、複数runマージ、返却バイト |
| Delete Heavy | 既存のうち一定割合のキーを削除 | tombstone、掃除、最終容量と負荷 |
| Mixed Read/Write | 70% GET、30% UPDATE等、別途INSERT混合 | 読書きの競合、持続的throughput、p99 |
| Secondary Index（追加） | amountの等価・範囲、索引0/1/2本 | 読取削減対書込増加、索引容量 |
| Sequential vs Random（追加） | IDを連番またはシャッフル | ページ局所性、書込み分布 |
| Cold vs Warm Read（追加） | キャッシュ条件を記録して分ける | RAMとI/Oの寄与を切り分ける |

**優先度をつけるなら** 最初はInsert Only・Update Heavy・Point Read・Range Readの4つを全エンジンで、安定して再現できる状態にする。その次にMixedとDeleteを追加し、DBが増えても同一設定で回るか確認。データサイズをRAM内に収まるものとワーキングセットがRAMを超えるものに分ける。

### 70% READ / 30% WRITEの実施方法

SELECTとINSERT/UPDATEを混ぜるという理解でよいが、テスト中の各操作の分布を明確にする。例えば10万操作のうち7万GET・3万UPDATEを作り、固定seedでシャッフル。読取り対象として初期データをロードする。UPDATEの対象をランダムに選ぶか同じ10%のホット集合に集中させるかを別条件にする。

```python
import random
rng = random.Random(42)
ops = ["GET"] * 70_000 + ["UPDATE"] * 30_000
rng.shuffle(ops)
for op in ops:
    key = rng.randrange(100_000)
    # GETまたは既存キーのUPDATEを実行
```

複数ワーカーの場合、ワーカー数や発行率、接続数が結果に影響する。閉ループ（応答後に次の要求を発行）と、一定到着率のオープンループ（キュー待ちを含む）の違いも意識する。過負荷時に待ち時間を測らないcoordinated omissionを避けるには到着から完了まで計測するテストも必要になる。

### 優先度が高い評価指標と算出方法

| 指標 | 単位・算出 | 目的 |
|---|---|---|
| Throughput | 成功した操作数 / 計測秒数（ops/s） | 持続的に処理できる件数 |
| avg latency | 全成功操作の所要時間合計 / 件数（ms） | 平均的な応答 |
| p95 / p99 | 所要時間を昇順にし上位5%・1%の境界（ms） | 遅い操作の体験、stall・I/O競合 |
| 失敗・timeout率 | エラー件数 / 要求件数 | 無理に高throughputを出していないか |
| CPU | DBとアプリの平均・ピーク、CPU時間、割当コア数 | I/O削減の代わりにCPU負担が増えていないか |
| エンジンWAF | 観測区間の追加書込みバイト / 論理書込みバイト | 更新・マージ等による書き増し |
| RAF（補助） | ブロック数または実読込バイト / 論理返却バイト | 余分な読込（not-foundは別定義） |
| 容量（補助） | DBファイル、索引、WAL、ピーク容量 | compactionや掃除の費用 |
| メモリ（補助） | RSS/コンテナ使用量/エンジンキャッシュ | キャッシュ資源と速度の関係 |

上位優先はthroughput、p95/p99、成功率、CPU・WAF（取得可能な場合）としたい。avg単独では一部の長い遅延が隠れる。例えば100回GETして99回が1ms、1回が1000msなら平均は10.99ms、最近傍順位法p95=1ms、p99=1ms、最大値は1000ms。p99が悪くなくても極端な最大値がある。逆に20回でp99を語っても高い分位は不安定。多数のサンプル・反復、max、p99.9等を必要に応じて併用する。

```python
import math
import statistics

latencies_ms = [1, 2, 2, 3, 10]
ordered = sorted(latencies_ms)
def nearest_rank(p):
    return ordered[math.ceil(p * len(ordered)) - 1]
print(statistics.mean(ordered))   # 3.6
print(nearest_rank(0.95))          # 10
print(nearest_rank(0.99))          # 10
```

分位点には補間等の別の定義もある。比較では同じ計算方式と単位を用いる。複数のワーカーのp99を単純平均して全体p99としない。ヒストグラムを合算するか、生サンプルから計算する。失敗を隠さず成功・全体レイテンシ・timeoutを別に記録する。

### 実DBからどう取得するか

| 対象 | 見るべき情報の例 |
|---|---|
| PostgreSQL | EXPLAIN (ANALYZE, BUFFERS, WAL) で計画、hit/read、ログ量。pg_stat系、テーブル/索引サイズ |
| InnoDB | Performance Schema、InnoDB関連のstatus、data/redo書込み、バッファプール統計 |
| RocksDB | Statistics、WAL/flush/compaction bytes、block cache hit/miss、L0 file count、stall |
| Cassandra/ScyllaDB | nodetool、JMXまたはメトリクス、SSTable、compaction pending、read/write latency等 |
| Docker/OS | CPU時間、RSS、ネットワーク、ブロックI/O、ストレージ上の実サイズ |

メトリクス名や集計範囲はバージョン・設定によって異なる。RocksDBならWAL、FLUSH_WRITE_BYTES、COMPACT_WRITE_BYTESなどの差分を同じ計測区間で取得し、二重計上していないか確認する。[RocksDB statistics](https://github.com/meta/rocksdb/blob/main/include/rocksdb/statistics.h) / [compaction stats](https://github.com/facebook/rocksdb/wiki/Compaction-Stats-and-DB-Status)。

PostgreSQLの例：

```sql
EXPLAIN (ANALYZE, BUFFERS)
SELECT id, amount FROM orders WHERE id = 100;

EXPLAIN (ANALYZE, BUFFERS, WAL)
SELECT created_at, amount
FROM orders WHERE user_id = 7
ORDER BY created_at DESC LIMIT 20;
```

ANALYZEはクエリを実際に実行する。UPDATEやDELETE等を使う場合は破棄可能な検証表で実施する。pg buffer readはDBがOSからページを要求したことを表し、OSのページキャッシュから供給されたか実デバイスまで読んだかまでは必ずしも分からない。[EXPLAIN](https://www.postgresql.org/docs/16/sql-explain.html)

### 公平な比較のためのチェックリスト

1. 全製品のバージョン、CPU/RAMの制限、ストレージ（volume/bind mount）、ホストを記録。
2. 同じ件数、同じpayloadサイズ、同じデータ分布、同じseed、同じ返却内容を用意。
3. 主キーの文字列長や複合キーの違い、追加索引の数、圧縮設定を記録。
4. 同等の耐久条件を確認する。RocksDBのsync/WAL、RDBのCOMMIT同期設定、Cassandraのcommit log・consistency、分散DBのノード数と複製条件を記録。完全な同等性を実現できない場合は条件の違いを明示。
5. バッチ件数、トランザクション件数、並列接続数をそろえる。1件commitと1000件batchを同列に比較しない。
6. 接続・スキーマ作成・データロード・ウォームアップ・本計測・後処理の時間を分離。
7. 各試行の初期状態とキャッシュ条件を記録。DB再起動だけではOSキャッシュが残ることがある。制御できないなら無理にcoldと呼ばない。
8. 他のDBコンテナの起動負荷を外すか記録する。Docker Desktop等の仮想化やメモリ共有も記録。
9. LSMでは本計測終了時のcompaction負債や未flush量も測り、必要なら入力終了後の落ち着くまでの時間・書込量を別枠で計測。
10. Bツリー系でもcheckpoint、vacuum/purge、dirty page残量等を確認。両方式に公平な長時間計測を行う。
11. 複数回実験し、中央値・ばらつき・外れ値の理由・成功率・返却件数を保存。
12. 結果内容を検証する。最終データの件数、サンプル値、範囲GETのID一覧、削除結果が同じか比較。
13. 1ノード比較は単一エンジンの確認、複数ノード比較は分散・可用性の確認として分離。
14. 実験時のアプリ時間、DBサーバ時間、ドライバ通信、シリアライズの時間を可能な限り分離する。

### RocksDBのPoint Readが速い場合／遅い場合を読み解く

以前の結果を見ながら「なぜRocksDBがこの結果になったか」「B-treeならPageの特定が一回でできるのか」を相談した。今回確認できたのは質問の方向性と構成図で、原データの順位・数値は未確認。そのため次は検証仮説である。

| 観測 | 仮説 | 確認すべきこと |
|---|---|---|
| 組み込みRocksDBがSQL製品より速い | JNI/同一プロセスでネットワーク・SQL解析・接続管理が少ない | アプリ内時間とリモートDBサーバ処理時間を分離。キャッシュ、sync設定 |
| RocksDBでPoint Readが遅い | L0重複、キャッシュミス、読み込み増幅、Bloom不十分 | L0数、Bloom filter統計、キャッシュ、ファイルI/O |
| B-treeでPoint Readが速い | 上位ページがRAMにあり、少ないページで目的に着く | heap fetch/クラスタ化、実行計画、buffer hit |
| B-treeのRange Readが遅い | 非クラスタ索引で行本体へのランダムアクセスが増えた | 索引のみでカバーか、返却件数、読み込みページ |
| LSMでInsertが非常に速い | Memtableに蓄積、未同期、未compactionの可能性 | 耐久設定、背景処理の負債、継続負荷でのp99 |
| Delete後すぐ容量が減らない | tombstoneや古い版が後から整理される | compaction/vacuum/purgeの進み具合、スナップショット |
| 高いWAFにもかかわらずthroughputが高い | 書込みの大部分が連続I/O、圧縮やバッチ化 | I/Oサイズ、連続性、CPU負荷、測定区間 |

**コードリーディングをするなら** 最初にBenchmarkController→orchestrator→runner→driver→計測→返却の経路を辿る。次に計測開始/終了位置（接続取得、SQL prepare、fetch、commitを含むか）、スキーマと索引、初期データ生成、並列処理、設定値、リソース解放の順。RocksDB JNIではDB、Options、ReadOptions、WriteOptions、Iterator、WriteBatch等のネイティブ資源を適切に閉じる。JVMヒープだけではないネイティブメモリのリークにも注意。変更前後で同一シナリオを実行し、機能結果を先に比較してから性能差を評価する。

[第3章の目次に戻る](3-overview.md)
