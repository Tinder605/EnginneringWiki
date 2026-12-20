---
date: 2026-12-20
---

> [第3章の共有ノート](https://chatgpt.com/share/6b274c60-81d4-83ee-b28a-31fd5b09fb6c)を分割した学習メモ。過去の実験や設計に関する記述は共有ノートの記録であり、この Wiki への掲載時に再実行した結果ではない。

# 応用編：Cassandra、AWS、Rendezと他章への接続

## CassandraのCQL、Bigtable、KVSとLSMの関係

2026年6月の疑問「KVSとLSMは関係する？」「Wide ColumnはKVSの派生？」「CassandraのSSTableと索引、amount=1000の探索は？」をまとめ直す。

KVSはキーから値を取得する論理モデル。LSMはそのデータを永続化・探索する実装の一つ。KVSはハッシュログ、B-tree、LSM、RAM等でも実装可能である。

Wide-columnは大規模な行キーや列ファミリを軸にするデータモデル。Bigtableでは行キー、列ファミリ、列修飾子、タイムスタンプでセルを特定する疎なマップとして考えられる。

```text
row_key: user#21
  profile:name    → Takashi
  profile:city    → Fukuoka
  events:20261201 → lunch

row_key: user#22
  profile:name    → Aki
  events:20261203 → dinner
  events:20261210 → cafe
```

列が存在しない行では値を格納する必要がない。セルはバージョンを持てる。Bigtableの列ファミリ・行キーの設計とCassandraのCQLテーブル定義・パーティション/クラスタリングの意味は完全に同じではない。CQLの通常のテーブルでは列名と型を明示するので、行ごとに無制限に任意列を増やすJSONドキュメントと同じと考えない。Wide-columnは分析用列指向ストレージとも異なる。[Bigtable tables](https://docs.cloud.google.com/bigtable/docs/tables-and-views)

### CQLをSQLと比較

Cassandraで「会IDごとの参加履歴を開催順に読む」設計を考える。

```sql
CREATE TABLE participants_by_event (
    event_id uuid,
    joined_at timestamp,
    user_id uuid,
    amount int,
    status text,
    PRIMARY KEY ((event_id), joined_at, user_id)
) WITH CLUSTERING ORDER BY (joined_at DESC, user_id ASC);
```

- event_id：パーティションキー。同じevent_idは同じ論理パーティション、トークンに応じて担当レプリカへ配置される。
- joined_at, user_id：クラスタリング列。同じパーティション内で行を識別し、順序を決める。
- 完全な主キー：event_id + joined_at + user_id。ここでは同じ利用者が別時刻に参加する行を保存できるため、業務上の重複応募禁止とは別に制約設計が必要。

```sql
-- 値はクライアントドライバからバインドする想定
SELECT joined_at, user_id, amount
FROM participants_by_event
WHERE event_id = ?
  AND joined_at >= ?
  AND joined_at < ?;
```

指定したパーティション内のクラスタリング範囲で効率的に探索しやすい。一方、パーティションキーを指定せずにjoined_atだけで全イベントを範囲検索するのは同じコストではない。必要なクエリを先に決めてテーブル設計する。

```text
クライアント → コーディネータ
             → event_idのトークンからレプリカを選ぶ
               ├─ Memtable
               ├─ SSTable 1
               ├─ SSTable 2
               └─ SSTable 3
                   partition内のclustering範囲を探索
             → レプリカの結果を必要に応じ調整 → 返却
```

SSTableはパーティションをトークン等の内部順序で配置し、パーティション内でクラスタリング列に基づいて行を並べる。単純にevent_idの数値順に全クラスタの行が並ぶわけではない。複数SSTableに同じパーティションのデータが分かれることはある。[Cassandra storage engine](https://cassandra.apache.org/doc/latest/cassandra/architecture/storage-engine.html)

### amount=1000 のセカンダリインデックスの探索

```text
元テーブル（event_id, joined_at順）
 eventA: user21 → amount=1000
 eventB: user30 → amount=2000
 eventC: user40 → amount=1000

補助アクセス経路（概念）
 amount=1000 → [eventAの行参照, eventCの行参照]
 amount=2000 → [eventBの行参照]
```

以前の「指定項目単位で対象行一覧を持つ認識？」は概念としてよい。実際の索引はノードローカル、SSTableに対応する構造などで管理される場合があり、クラスタ全体に単一の一覧表があるとは限らない。

Cassandra 5.0のSAI（Storage-Attached Index）はSSTableに対応した索引を管理し、元のパーティションキー以外で検索することを助ける。従来の2iは各ノード内の別の隠しテーブル等を使う。索引があってもパーティションキーを指定しない検索では複数ノードへの探索や結果統合が必要になり得る。[Cassandra indexing concepts](https://cassandra.apache.org/doc/latest/cassandra/developing/cql/indexing/indexing-concepts.html)

CQLの構文がSQLに似ていることと、任意列のJOIN、全表集計、任意のWHERE条件が効率的に使えることは別。ALLOW FILTERINGでクエリが動いたとしても、全件に近い走査や広範囲の処理が発生する可能性がある。アクセスパターンに合わせ、「ユーザー別の参加履歴用」「イベント別」等のテーブルを別々に作る設計もある。複製したデータの整合性・更新費用を設計する。

例えば「amountの額別に履歴を引く」ことが主要アクセスなら、amountだけをパーティションキーにすると1000円などに負荷が偏る可能性がある。日付バケット、地域、分散キー等を含む形で、許容するfan-outやホットパーティションを検討する。これは第6章への接続である。

## AWS SAAの知識への接続

| サービス | 第3章との接続 | 重要な判断 |
|---|---|---|
| Amazon RDS（PostgreSQL/MySQL） | エンジンのページ、B-tree系索引、WAL/redo、SQL | トランザクション、JOIN、索引、実行計画が必要 |
| Amazon Aurora | RDB互換のSQL層と分散共有ストレージ。計算・保存の分離 | SQL処理の物理I/Oと分散ストレージの違い、可用性、読み書きの配置 |
| Amazon DynamoDB | パーティションキー、ソートキー、GSI/LSI。アクセスパターン先行 | GetItem/Query、ホットキー、別アクセス経路の維持費用 |
| Amazon ElastiCache | RAM内キャッシュまたはデータ構造を活用 | キャッシュのヒット・失効、原本との整合性 |
| Amazon Redshift | 列指向、圧縮、SQL分析、ソートキー、並列処理 | 大量の分析集計、物理配置、読み飛ばし |
| Amazon S3 + Athena | データファイルとSQL処理の分離、Parquet/ORC | オブジェクト保存、必要な列・パーティションだけスキャン |
| Amazon OpenSearch Service | Lucene系の転置索引等による検索、セグメント | テキスト検索、元DBと検索用データの同期 |

Auroraのストレージは複数AZにまたがる共有クラスタボリュームを使うため、通常のローカルディスクのB-tree DBと同じ書込み経路とは限らない。MySQL/PostgreSQL互換のSQL、エンジンの索引機構、ストレージサービスの耐久性をレイヤで区別する。[Aurora storage](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Overview.StorageReliability.html)

DynamoDBはLSMやB-tree等の内部実装を推測して選ぶのではなく、公開されたキーとクエリの仕様で設計する。パーティションキーはデータ分布を、ソートキーは同じパーティションキー値の中での順序付き検索を決める。GSIは本体とは異なるパーティションキー・ソートキーを選べる別のアクセス経路、LSIは同じパーティションキーと異なるソートキーを使う。GSIとLSIで整合性、投影、作成時期等の要件は異なる。[DynamoDB core components](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.CoreComponents.html)

Redshiftは列ごとの圧縮で読込量を減らし、ソート情報から不要なブロックを選別する。[Redshift column compression](https://docs.aws.amazon.com/redshift/latest/dg/t_Compressing_data_on_disk.html) / [sort keys](https://docs.aws.amazon.com/redshift/latest/dg/t_Sorting_data.html)。AthenaはS3上のCSV、JSON、Parquet等をSQLで分析可能で、列指向形式を使うと不要な列やブロックを読まない設計ができる。DWHの常時稼働、サーバレス分析のスキャン量、利用頻度、鮮度、集計の再利用性という違いから選ぶ。費用を計算する場合はリージョン・現行料金、容量・スキャン・リクエスト・転送・稼働時間を確認する。

**SAAの判断**　「主キーで大量の個別アクセス、予測困難な負荷」ならDynamoDBが候補。「既存のSQLと結合・整合性」ならRDS/Aurora。「大量の分析」ならRedshiftやS3/Athena。「短い寿命のホットな情報、読み取り高速化」ならキャッシュ。「全文検索」なら検索エンジン。サービス選定には第5・6章のレプリケーション・パーティショニング・整合性も加わる。

## Rendezに適用する

現在のRendezはReact＋FastAPI＋Supabase（PostgreSQL）を使っており、地図起点の店舗・募集・参加申請が中心。初期の規模ならまず、既存RDBで正本を管理し、実クエリに合わせ索引を設計する。

| アクセスパターン | 物理設計の候補 |
|---|---|
| 会IDで詳細 | lunchesの主キー索引 |
| 店舗の開催予定を時刻順に一覧 | (shop_id, start_at) 複合索引 |
| 自分の申請を新しい順に取得 | (user_id, created_at DESC) |
| 募集IDと申請状態で承認対象を取得 | (lunch_id, status, created_at) 等、実クエリに合わせる |
| 同じユーザーの重複申請防止 | (lunch_id, user_id) UNIQUE、履歴保持の意味に応じ条件調整 |
| 地図上で近い店舗を検索 | PostGIS等の空間索引を検討。矩形候補→距離判定 |
| 月間参加傾向 | 初期は集計SQL。負荷が増加したら集計表/MVや分析基盤へ |
| 店舗名や紹介文の全文検索 | アクセス量や検索要件次第でDB検索機能/別検索エンジン |

索引は例示で、現行テーブルのDDLを確認したわけではない。実際の列名、既存索引、更新量と実行計画を確認して追加する。インデックスをむやみに増やすとUPDATEやINSERTの費用とストレージを消費する。必要なクエリを測ってから追加する。

```sql
-- 概念例：店舗の将来の募集一覧
CREATE INDEX lunches_shop_start ON lunches(shop_id, start_at);

EXPLAIN (ANALYZE, BUFFERS)
SELECT id, start_at
FROM lunches
WHERE shop_id = 51 AND start_at >= CURRENT_TIMESTAMP
ORDER BY start_at
LIMIT 20;
```

予約・応募の定員制御は索引だけでは保証できない。例えば、第5章で議論した条件付きUPDATEはトランザクションと同時実行制御が重要。

```sql
UPDATE lunches
SET participant_count = participant_count + 1
WHERE id = 100 AND participant_count < max_participants;
```

主キー索引は対象行を探すコストを下げるが、上限超過を防ぐ保証はDBの条件評価・更新の原子性、同じトランザクション内の応募行との整合、更新件数の検査による。LSMとB-treeのどちらでも、該当製品がそのような整合性をどう保証するかは別に確認が必要。

### 小規模から大規模への進化（追加案）

```text
段階1: PostgreSQL + 適切な索引
段階2: 遅いSQLを計測し、索引/SQL/キャッシュを調整
段階3: 定型集計をMVや集計テーブルに移す
段階4: 変更またはイベントを分析用に抽出
           → S3 Parquet → Athena / DWH
段階5: 必要に応じ検索・キャッシュ・分散を追加
```

第2章のポリグロット・パーシステンスは、用途別ストレージを組み合わせて便利になる一方、別DBへの反映、遅延、障害時の再構築、運用コストを生む。「一件の応募を最初から複数DBへ書き込む」必要はない。まず正本を決め、実際のネックに応じて派生データを増やす。

## 2章・4章・5章・6章・7章とのつながり

| 章 | 本章とつながる問い |
|---|---|
| 2 データモデルとクエリ言語 | 一つの文書や行へ情報をまとめるとどんなI/Oになるか。SQLの宣言は物理インデックスをどう使うか |
| 4 エンコーディングと進化 | ファイル形式、レコード境界、スキーマの互換性、バイナリの復号。列圧縮やWALのバイト表現 |
| 5 レプリケーション | WAL等のローカルの更新記録をどのように他ノードの再現に使うか。論理ログと物理ログ、障害回復と複製 |
| 6 パーティショニング | どのデータをどのノードへ置くか。ノード内のLSM/B-tree探索と、ノード間のルーティングを分ける |
| 7 トランザクション | WALの回復、MVCCの可視性、複数行更新の原子性、索引の競合、分離レベル |

第6章の「パーティション」とB-tree内の「ページ」、LSMの「SSTable」は違う。パーティションで担当ノードやデータの管理範囲を決め、その範囲のローカルデータをストレージエンジンのページ・ラン等で探索する。

```text
WHERE event_id = 100
  ↓ 第6章：担当するパーティション／レプリカへルーティング
  ↓ 第5章：必要なレプリカから読み、整合性条件を満たす
  ↓ 第3章：各ノードのB-tree／LSMで必要なバイトを特定
  ↓ 第4章：バイトを復号してアプリの値にする
```

これは説明用の分解であり、実際の実行順は製品によって異なる。

[第3章の目次に戻る](3-overview.md)
