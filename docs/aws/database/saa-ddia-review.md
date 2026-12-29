---
date: 2026-12-27
created: 2026-12-29
updated: 2026-12-30
---

# AWSデータベースサービス × DDIA 技術学習まとめ

2026年12月27日のAWS SAA対策・分散データベースの復習。12月29日の演習・採点は [サービス別の演習まとめ](index.md) を参照。

今回の会話で扱った **DynamoDB／ElastiCache／Keyspaces／Neptune／QLDB／RDS／Redshift／Timestream** を整理する。サービス名の暗記ではなく、データモデル・レプリケーション・パーティショニング・読み取り整合性・データの用途から判断できることを目指す。

> 注：内部実装に関する記述は公開された設計やドキュメントに基づく。互換サービスは元のOSSと内部実装まで同じとは限らない。QLDBとTimestream for LiveAnalyticsにはサービス提供状況の変更がある。

## 1. 全体マップ：何のためのDBか

| サービス | データモデル・性質 | 主な目的 | DDIAとの接点 |
| - | - | - | - |
| DynamoDB | キーバリュー／ドキュメント | 大量のオンライン読み書き、低遅延 | 2章・5章・6章 |
| ElastiCache | インメモリKV（Valkey／Redis OSSなど） | キャッシュ、セッション、リアルタイム通知 | 5章・6章、データフロー |
| Keyspaces | ワイドカラム、Cassandra互換 | 大量の分散データの読み書き | 2章・5章・6章 |
| Neptune | グラフDB | ノード間の関係を探索 | 2章 |
| QLDB | 台帳DB（サポート終了） | 変更履歴・監査・改ざん検証 | 3章・ログの概念 |
| RDS | リレーショナルDB | 業務トランザクション、SQL | 2章・5章・7章 |
| Redshift | 分析用DWH・列指向 | 大規模集計・分析（OLAP） | 3章・6章 |
| Timestream | 時系列DB | 時刻付きメトリクスやセンサーデータの蓄積・分析 | 2章・3章、ストリーム処理 |

```mermaid
flowchart LR
  A[業務アプリ] --> B[RDS / DynamoDB / Keyspaces]
  A <--> C[ElastiCache]
  A --> D[Neptune: 関係探索]
  B --> E[連携・ETL]
  E --> F[Redshift: DWH]
  G[センサー・アプリログ] --> H[IoT Core / Kinesis / MSK]
  H --> I[Flink: 加工・集計]
  I --> J[Timestream: 時系列DB]
  H --> F
  K[S3: データレイク] -->|Spectrum・外部テーブル| F
  F --> L[BI・ダッシュボード]
  J --> L
  J --> M[SageMaker AI: 学習・推論]
```

※ これは役割を説明する構成例で、各接続には必要な連携設定・権限・変換処理が必要。すべてのサービスを同時に採用するわけではない。

## 2. DynamoDB：読み取り整合性とレプリケーション

### 2.1 サーバーレス・フルマネージドの意味

- サーバーレス：特定のDBサーバーを利用者が直接管理する必要がない。

- フルマネージド：基盤の運用、障害対応などをAWSが管理する。

- オンデマンド／プロビジョンドはキャパシティの設定・課金方式。サーバーレスと対立する概念ではない。

### 2.2 PK・SKとデータ配置

- Partition Key（PK）：値をハッシュしてデータの論理的な配置を決める。

- Sort Key（SK）：同じPKを持つアイテムを論理的に並べる。Shared Keyではない。

- パーティションキーの指定によるQueryは、対象を絞ることができる。内部の物理パーティションと論理PKは必ずしも1対1ではない。

- FilterExpressionは読んだアイテムに対する後段のフィルタリング。検索対象を増やさず、消費読み取り容量も原則減らさない。PK/SK以外を効率的に検索するにはアクセスパターンに応じてGSIなどを設計する。

```python
response = table.query(
    KeyConditionExpression=Key("PK").eq("AREA#天神"),
    FilterExpression=Attr("detail.price").lte(2000)
        & Attr("detail.category").eq("cafe"),
    ConsistentRead=True,  # ベーステーブルの例
)
```

### 2.3 結果整合性と強い整合性

例：在庫10個を9個へ更新し、書き込み成功が返った直後に読む。

| 項目 | 結果整合性 | 強い整合性 |
| - | - | - |
| 読み取り結果 | 10が返る場合もある。その後収束 | 成功済みの先行書き込みを反映（例では9） |
| API設定 | `ConsistentRead=False`（既定） | `ConsistentRead=True` |
| 読み取り容量（4KB以下の例） | 0.5単位 | 1単位 |
| ベーステーブル | ○ | ○ |
| LSI | ○ | ○ |
| GSI・Streams | ○ | × |

強い整合性でも、読み取り直後の別の更新を禁止するわけではない。グローバルテーブルでは、複数リージョン間の整合性モード（MREC/MRSC）も別途考慮する。

### 2.4 今回の重要な訂正：ConsistentReadはRを増やすのか？

DDIAで学んだリーダーレス複製では、読み取りクオラムR、書き込みクオラムW、レプリカ数Nの関係 `R + W > N` によって、読み書きの集合が重なることを狙う（ただし、この条件だけであらゆる状況の線形化可能性が保証されるわけではない）。

一方、**AWSの2022年のDynamoDB設計論文では、各レプリケーショングループにリーダーがあり、Multi-Paxosを利用する** と説明されている。

```mermaid
flowchart TB
  App[アプリケーション] -->|Write / Strong read| L[リーダーレプリカ]
  App -.->|Eventual read| L
  App -.->|Eventual read| F1[フォロワー1]
  App -.->|Eventual read| F2[フォロワー2]
  L -->|WAL複製| F1
  L -->|WAL複製| F2
```

- 強い読み取り：公開設計上、リーダーが処理する。

- 結果整合性読み取り：レプリケーショングループ内の適切なデータ保持レプリカで処理可能。

- 書き込み：通常3レプリカ中の2台から永続化の確認を得て成功を返す（公開設計の通常例）。

- `ConsistentRead=True` を設定したからといって、単純に読み取りクオラムRを増やす実装だとは言えない。

2007年のAmazon Dynamo（リーダーレス型の設計の代表例）と、AWSの商用DynamoDBは区別すること。APIの整合性保証をまず覚え、内部構成は公開資料の範囲で理解する。

## 3. ElastiCache：共有キャッシュ、Pub/Sub、レプリケーション

### 3.1 なぜ高速・便利か

Valkey／Redis OSSはデータの主要なアクセスをメモリで行う。ElastiCacheはこれらのマネージドサービス（Memcachedも選択肢）。アプリケーション間で共有するキャッシュとして利用し、RDSなどの本体DBへの読み取りを減らす。

例えば毎秒1,000件の読み取りでキャッシュヒット率95%なら、単純な例ではDBへの読み取りを毎秒50件程度にできる。キャッシュミスや更新方式によって実際の件数は変わる。

- インメモリでも通信遅延は消えない。仮にネットワーク50ms、DB処理5msとキャッシュ処理0.1msなら、合計55msと50.1ms。近いネットワークほど処理時間の短縮が効きやすい（数値は説明用の仮定）。

- 通常は同じVPCやリージョンにバックエンドとキャッシュを配置。別VPCならピアリングなど、オンプレミスならVPN等の経路を構成可能。接続経路・セキュリティグループ・認証が必要。

- キャッシュ利用時も元データの更新、無効化、TTL、キャッシュミス対策をアプリ側で設計する。

### 3.2 Pub/Subは複製ではなくアプリへの通知

```mermaid
flowchart TB
  A[アプリA: Publisher] -->|SET stock 9| K[Redisのデータストア]
  A -->|PUBLISH stock-updated| C[Redisの通知チャネル]
  C -->|通知| B[アプリB: Subscriber]
  C -->|通知| D[アプリC: Subscriber]
  B -->|必要なら再取得| K
  D -->|必要なら再取得| K
  X[アプリD: GETのみ] --> K
```

Redisコマンドのイメージ：

```redis
# B/C の購読用接続
SUBSCRIBE stock-updated

# A の更新・発行用接続
SET stock 9
PUBLISH stock-updated "stock=9"
```

- SETはデータ更新。PUBLISHはチャネルへのメッセージ発行。通常は別々の操作。

- SUBSCRIBEはチャネル購読。GETしているだけのアプリには通知されない。

- 購読アプリは接続を維持しており、通知をきっかけとして画面更新、Redis再取得、ローカルキャッシュ無効化などを自分で実装できる。

- アプリA・B・Cが個々のローカルメモリを持っていても、Pub/Subだけではデータを直接同期しない。

- 例外的にKeyspace NotificationsでRedisの操作イベントを配信する設計も可能な場合があるが、通常の業務イベントPublishとは別。利用環境の対応を確認する。

### 3.3 Pub/SubとWebSocket、欠落対策

Pub/Subは発行者と購読者をチャネルで仲介するメッセージング方式。WebSocketはクライアントとサーバー間で継続的な双方向通信を行うプロトコル。組み合わせられるが同じものではない。

食事相手募集アプリのリアルタイム通知例：バックエンドAがPublish → Redis → バックエンドBが受信 → WebSocket → スマホ画面更新。Lambda中心の構成なら、長時間接続を維持する購読処理の実行基盤やAPI Gateway WebSocket等を別途設計する。

Redis Pub/Subはat-most-once配送で、切断中の通知は保存・再配信されない。取りこぼしが許されない場合は、再接続時に元データを読み直す、TTL／バージョンを使う、Redis Streamsなど永続的なメッセージングを別途検討する。

### 3.4 DBレプリケーションとフェイルオーバー

```mermaid
flowchart LR
  App[アプリ] -->|読み書き| P[AZ-A: Primary]
  P -->|通常は非同期複製| R1[AZ-B: Replica]
  P -->|通常は非同期複製| R2[AZ-C: Replica]
  App -.->|読み取り| R1
  App -.->|読み取り| R2
```

- プライマリが読み書き、リードレプリカが読み取りを担当。

- Multi-AZと自動フェイルオーバーにより、障害時は適切なレプリカがプライマリに昇格する。

- 通常の非同期複製では障害直前の未複製データを失う可能性がある。耐久性を有効にした新しいValkey構成には別の保証があるため、同じ前提とは限らない。

- クラスターモードでは複数のシャードに分割し、シャードごとにプライマリ／レプリカを持てる。

- Pub/SubのSubscriber（アプリ）とReplica（DBの複製）は別物。

## 4. Amazon Keyspaces：Cassandra互換のワイドカラムDB

### 4.1 位置付け

- サーバーレスなCassandra互換データベース。キャッシュではなく、永続データを大量に読み書きするDB。

- Keyspaceはテーブルをまとめる論理的な単位。Cassandra Query Language（CQL）で操作する。

- 既存のCassandraアプリケーションをAWSへ移行する用途に適する。ただしAPIや機能の互換範囲を事前確認する。

- 用途：IoTテレメトリ、アクセス履歴、イベント履歴など、大量のデータをキーで効率よく取得する。

### 4.2 データモデル例

```sql
CREATE TABLE telemetry.readings (
    device_id text,
    day date,
    measured_at timestamp,
    temperature double,
    PRIMARY KEY ((device_id, day), measured_at)
);
```

- `(device_id, day)`：複合Partition Key。

- `measured_at`：Clustering Column。同じパーティション内の行を識別・順序付け。

- 日付でバケットを分ける例は、一つの機器のデータが無制限に同じ論理パーティションへ蓄積されることを防ぐ設計の一例。

- CQLはSQLに似ているが、RDBの自由なJOINを前提にするのではなく、アクセスパターンに合わせてモデル化する。

### 4.3 Keyspacesの整合性レベル

AWS公開仕様では3AZに複製し、書き込みは`LOCAL_QUORUM`。読み取りは次の選択肢がある。

| 読み取りレベル | 保証・特徴 | 4KBあたりの容量例 |
| - | - | - |
| ONE / LOCAL_ONE | 最近の更新が反映されない場合あり | 0.5 |
| LOCAL_QUORUM | 成功済みの先行書き込みを反映 | 1 |

クオラムの概念としてN=3、W=2、R=2なら `2+2>3`。ただしAWS内部実装をCassandraと同一とは断定しない。

### 4.4 CassandraとCockroachDBの混同を解消

| 観点 | Apache Cassandra | CockroachDB |
| - | - | - |
| DBモデル | ワイドカラム型NoSQL | 分散リレーショナルDB |
| クエリ言語 | CQL | SQL |
| データ分散 | ハッシュ／トークンリング | キー範囲（Range） |
| 通常の複製 | 固定リーダーを前提としない、コーディネーターが調整 | Range単位のRaftリーダー・フォロワー |
| 整合性 | 調整可能なクオラム等 | Raft合意と分散トランザクション |
| AWSサービスとの関係 | Keyspacesは互換サービス | Keyspacesとは別物 |

Cassandraにも条件付き更新を扱う軽量トランザクションなど別の合意系機能がある。通常の書き込みのレプリケーション構成と混同しないこと。

## 5. Neptune・QLDB：データモデルの違い

### Neptune

グラフDBはノード（頂点）とエッジ（関係）を扱う。友人関係、推薦、ネットワーク依存関係、不正検知など、関係をたどるクエリに適する。RDBでもJOINで表現可能だが、多段の関係探索を中心にする場合、グラフモデルは自然にアクセスパターンを表現できる。

### QLDB（2025年7月31日サポート終了）

台帳DB。更新履歴を追記専用ジャーナルに記録し、ハッシュチェーンによって履歴の検証が可能な設計。データそのものを更新できないというより、更新・削除の操作をコミットしても、その履歴をジャーナルで追跡できることが重要（法令対応のデータ秘匿化には例外あり）。AWSはAurora PostgreSQL等への移行を案内している。

| 追記型の概念 | 主目的 | 古いデータ |
| - | - | - |
| LSMツリー | 書き込み性能・ストレージエンジン | コンパクション等で不要な旧版を整理 |
| QLDBジャーナル | 監査・変更履歴・改ざん検証 | 原則として履歴を保持 |

DDIA第3章の復習：SSTableはSorted String Table。LSMツリーではメモリ上のデータをソート済みSSTableとして書き出し、コンパクションで統合する。Bツリーはページ単位で探索・更新する。QLDBとLSMツリーを同一の技術と捉えない。

## 6. Amazon RDS：Multi-AZの3つの構成を区別

### 6.1 図解

```mermaid
flowchart TB
  subgraph A[Multi-AZ DBインスタンス: 合計2台]
    A1[AZ-A: Primary 読み書き] -->|同期型複製| A2[AZ-B: Standby 待機専用]
  end
  subgraph B[Multi-AZ DBインスタンス + Read Replica: 構成例 合計3台]
    B1[AZ-A: Primary 読み書き] -->|同期型複製| B2[AZ-B: Standby 待機専用]
    B1 -->|非同期複製| B3[AZ-C: Read Replica 読み取り専用]
  end
  subgraph C[Multi-AZ DBクラスター: 合計3台]
    C1[AZ-A: Writer] -->|準同期複製| C2[AZ-B: Reader 読み取り・昇格]
    C1 -->|準同期複製| C3[AZ-C: Reader 読み取り・昇格]
  end
```

| 比較 | Multi-AZ DBインスタンス | Multi-AZ DBインスタンス + Read Replica | Multi-AZ DBクラスター |
| - | - | - | - |
| 台数 | 2台 | 3台の例 | 3台（1 Writer＋2 Reader） |
| AZ | 2つ | 3つに配置可能 | 3つ、各1台 |
| 待機用DB | 読み取り不可 | 読み取り不可 | Readerが待機も兼用 |
| 読み取り負荷分散 | × | 追加レプリカで○ | ○ |
| フェイルオーバー | Standbyへ自動切り替え | Standbyへ自動切り替え。通常のRead Replicaは専用Standbyではない | ReaderがWriterに昇格 |
| 複製 | 同期型 | Standbyは同期型、Read Replicaは非同期 | 準同期（少なくとも1 Readerの確認を待つ） |

- Multi-AZ DBクラスターは3つのAZそれぞれに1台、合計3台。9台ではない。

- 「クラスターが増える」のではなく、1つのクラスター内に3つのDBインスタンスが存在する。

- RDS Multi-AZ DBクラスターのReaderは読み取り可能だが、レプリカの反映遅延があり得る。

- 通常のRead Replicaの手動昇格と、マルチAZの自動フェイルオーバーは別機能。

- Multi-AZ DBクラスターはMySQL・PostgreSQL用。Auroraの共有分散ストレージ構成（コンピュートとストレージの分離）とは別の仕組み。

**SAAでの判断**：高可用性のみならMulti-AZ、読み取りスケーリングならRead Replica、両方を兼ねる選択肢としてMulti-AZ DBクラスター。

## 7. Redshift：DWH、Spectrum、ストリーミング取り込み

### 7.1 OLTPとOLAP

| OLTP（RDSなど） | OLAP（Redshiftなど） |
| - | - |
| 個別の注文・予約を更新 | 大量の注文・予約を集計 |
| 短いトランザクション | 複雑なSQL、JOIN・GROUP BY |
| 業務データの整合性 | 分析性能、列指向、並列処理 |

Redshiftはデータを蓄積して分析するDWHであり、単に業務DB上へビューを作る機能ではない。ETLや連携でデータを集めるほか、条件に応じ外部データを直接参照できる。

### 7.2 Spectrum：S3のファイルを外部テーブルとして扱う

```mermaid
flowchart LR
  A[SQL] --> P[Redshift クエリプランナー]
  P -->|内部データ| R[Redshift内部テーブル]
  P -->|外部参照| S[Spectrum / データレイククエリエンジン]
  G[Glue Data Catalog: スキーマ・場所] -.-> S
  D[S3: Parquet / CSV] -->|必要な範囲を読み取る| S
  S -->|絞り込み・部分集計| J[結合・最終集計]
  R --> J
  J --> O[結果]
```

例：S3にアクセスログ、Redshiftにユーザー情報がある食事相手募集アプリの利用状況を分析。

```sql
SELECT u.area, COUNT(*) AS access_count
FROM spectrum.access_logs AS l
JOIN users AS u ON l.user_id = u.id
WHERE l.event_date >= DATE '2026-12-01'
  AND l.event_date < DATE '2027-01-01'
GROUP BY u.area;
```

外部テーブルにはGlue Data Catalogなどでファイル構造、データ型、S3の場所を定義しておく。S3自体がSQLを実行するわけではない。永続的にRedshiftへ全データをコピーせずに、分析SQLで参照できる。

### 7.3 大量データでも全量をメモリに載せない：MPPとプッシュダウン

1. SQLを解析し、クエリ実行計画を生成する。

2. パーティションキーに対する条件から対象のファイルや区間を絞る（Partition Pruning）。

3. Parquetなどの列指向形式では、不要なカラムを読み取らない（Column Pruning）。

4. WHEREの条件や一部の集計を可能な範囲でデータレイククエリ処理側で実行する（Predicate/Aggregation Pushdown）。

5. 複数の処理単位で並列に読み込み・部分集計し、必要に応じてRedshift内のデータとJOINして最終結果を返す。

例：仮に1TBのログが日付別に分けられているなら、12月だけを指定するクエリは他の期間のファイルを読み飛ばせる可能性がある。すべてのクエリで最小限のデータだけ転送される保証はなく、テキスト形式では全ファイル走査が必要なこともある。大きな中間結果はメモリ・ディスク・通信を消費する。

公開仕様における実行基盤の違い：RA3では独立したSpectrumの処理リソースを使う。RGおよびRedshift Serverlessでは統合データレイククエリエンジンが自身のコンピュート上で処理する。いずれもクエリプランやデータ形式が効率を左右する。

### 7.4 Streaming Ingestionとの使い分け

- Kinesis Data Streams / Amazon MSKから直接、Redshiftのマテリアライズドビューへ流れるデータを取り込む。

- ストリームへの接続を外部スキーマで定義し、ビューのREFRESHで新規データを取り込む（自動更新の設定も可能）。毎回S3を一時保存先として介す必要はない。

- SpectrumはすでにS3にあるファイルをその場で分析する。ストリーミング取り込みとは保存の有無が異なる。

- AthenaはS3上のデータを主にSQLで手軽に分析する選択肢。Redshift内のDWHデータと合わせて継続的な分析をするならRedshift/Spectrumを検討する。

## 8. Timestream：時系列DBと収集・活用サービスの構成

### 8.1 何を保存・分析するのか

| timestamp | device_id | temperature |
| - | - | -: |
| 10:00:00 | sensor-001 | 24.5 |
| 10:00:01 | sensor-001 | 24.7 |
| 10:00:02 | sensor-001 | 24.6 |

温度、CPU使用率、通信量、アクセス件数などの時刻付きデータを蓄積し、時間帯ごとの平均、変動、異常、傾向を分析する。

### 8.2 入力と出力を分ける

```mermaid
flowchart LR
  A[IoTデバイス] --> B[IoT Core: 受信]
  X[工場・エッジ機器] --> Y[Greengrass: エッジ処理]
  Y --> B
  B --> C[Kinesis / MSK: イベント転送]
  C --> D[Flink: ストリーム加工・集計]
  D --> E[Timestream: 保存・分析]
  T[サーバーの計測値] --> U[Telegraf: 収集エージェント]
  U --> E
  E --> F[QuickSight / Grafana: 可視化]
  E --> G[SageMaker AI: ML活用]
```

役割の一覧：

| サービス | 役割 |
| - | - |
| AWS IoT Core | IoTデバイスの接続・メッセージの受信・ルーティング |
| AWS IoT Greengrass | エッジコンピューティング、ローカル処理 |
| Kinesis Data Streams | ストリームデータを保持・転送 |
| Amazon MSK | マネージドApache Kafka、イベントストリーミング |
| Managed Service for Apache Flink（旧Kinesis Data Analytics for Apache Flink） | ストリームの変換・ウィンドウ集計 |
| Telegraf | オープンソースのメトリクス収集エージェント |
| Timestream | 時系列データの蓄積・クエリ |
| QuickSight／Grafana | ダッシュボード・可視化・監視 |
| SageMaker AI | データを使うモデルの学習・推論 |

Timestream自身が収集基盤やIoTサービスを展開するのではなく、上流の入力サービスと下流の活用ツールに連携する。接続可否・手順はサービスのバージョンやコネクタによって異なる。

### 8.3 LiveAnalyticsのストレージ階層

- Memory Store：直近データの高スループット書き込み、低遅延の検索。

- Magnetic Store：古いデータを低コストで長期保存。

- 保持ポリシーに従い自動で移行し、クエリ側は両方を透過的に分析できる。

**注意（提供状況）**：Timestream for LiveAnalyticsは2025年6月20日から新規顧客のアクセス受付を終了。既存利用者へのサービスは継続しており、新規利用ではAWSがTimestream for InfluxDBを代替候補として案内している。LiveAnalyticsのメモリ・磁気ストアの仕様とInfluxDBの仕様は同一ではない。

## 9. DDIAで学んだこととの対応表

| DDIAの概念 | AWSでの具体例 | 注意点 |
| - | - | - |
| データモデル（2章） | RDS、DynamoDB、Keyspaces、Neptune | アクセスパターンに適したモデルを選ぶ |
| Bツリー / LSMツリー（3章） | RDBのBツリー、CassandraのLSM系 | QLDBの追記履歴とは目的が異なる |
| 列指向（3章） | Redshift、Parquet | 分析では不要列のスキャンを削減できる |
| リーダー型複製（5章） | RDS、ElastiCache、公開設計上のDynamoDB | リードレプリカと読み取り整合性を混同しない |
| リーダーレス・クオラム（5章） | Cassandra、Keyspacesで提供される整合性レベル | 互換サービスの内部方式まで断定しない |
| パーティショニング（6章） | DynamoDBのPK、Keyspaces、Redis Cluster、S3の区画 | リバランシングやホットパーティションに注意 |
| トランザクション（7章） | RDS、DynamoDB Transactions | 複数アイテムの強い読み取りだけでは原子性を保証しない |
| 合意形成（9章） | CockroachDBのRaft、公開設計上のDynamoDBのMulti-Paxos | クオラムは合意形成アルゴリズム全体と同じではない |
| ストリーム処理（11章） | Kinesis、MSK、Flink | Pub/Subの通知と永続的なストリームを区別 |

## 10. SAA：判断のためのミニ問題

1. DynamoDBで書き込み成功直後の最新値が必要だ。ベーステーブルの読み取り設定は？

2. Redisを購読しているアプリが切断中にPublishされた通知は、再接続後に受け取れるか？

3. 既存Cassandraワークロードをサーバー管理なしにAWSへ移す。候補は？

4. RDSで2つのAZへ1台ずつ配置され、待機側は普段読み取り不可。何の構成か？

5. RDSで3つのAZそれぞれに1台を置き、2台は読み取りもフェイルオーバーも担当する。何の構成か？

6. S3上のParquetをRedshiftへ永続コピーせず、内部の顧客テーブルとJOINする。機能は？

7. IoTセンサーの時系列データを保存して時間帯別に集計する。DBの種類は？

8. データ間の多段の関係を直接探索したい。AWSサービスは？

9. 監査履歴の追記保存とLSMツリーのコンパクションは同じ目的か？

10. S3上のデータが大きい場合、全量読み込みが不要になる可能性がある仕組みを2つ挙げる。

### 解答

1. `ConsistentRead=True`。GSIには指定できない。

2. 受け取れない。Redis Pub/Subは原則再配信しない。

3. Amazon Keyspaces（機能互換性を確認）。

4. Multi-AZ DBインスタンス。

5. Multi-AZ DBクラスター。

6. Redshift Spectrum／データレイククエリ。

7. 時系列DB（現在の新規候補としてTimestream for InfluxDBなど）。

8. Amazon Neptune。

9. 異なる。監査履歴の保持と書き込みの効率化は別の目的。

10. Partition Pruning、Column Pruning、Predicate/Aggregation Pushdownなど。

## 11. 一言で覚えるチェックリスト

- DynamoDB：強い読み取りはAPI保証。設計論文ではリーダー読み取り。単純なRの増加ではない。

- ElastiCache：共通キャッシュ。Pub/Subは購読者に通知、レプリケーションはDB複製。

- Keyspaces：Cassandra互換、CQL、ワイドカラム、LOCAL_QUORUM。

- Neptune：グラフの関係探索。

- QLDB：追記台帳と監査。サポート終了済み。

- RDS：Multi-AZ Instance=2台・Standbyは読み取り不可。Cluster=3台・Readerは読み取りと昇格を兼用。

- Redshift：分析SQLから実行計画を作り並列処理。SpectrumはS3のデータを直接分析。

- Timestream：時系列DB。収集・加工・蓄積・可視化・MLの流れを見る。

## 参考資料（公式資料中心）

- [DynamoDB read consistency](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.ReadConsistency.html)

- [Amazon DynamoDB: A Scalable, Predictably Performant, and Fully Managed NoSQL Database Service（USENIX ATC 2022）](https://www.usenix.org/system/files/atc22-elhemali.pdf) — §3、§6

- [ElastiCache利用例・Pub/Sub](https://docs.aws.amazon.com/AmazonElastiCache/latest/dg/elasticache-use-cases.html)

- [Redis Pub/Sub](https://redis.io/docs/latest/develop/pubsub/)

- [ElastiCache Multi-AZ・自動フェイルオーバー](https://docs.aws.amazon.com/AmazonElastiCache/latest/dg/AutoFailover.html)

- [ElastiCacheへのアクセス](https://docs.aws.amazon.com/AmazonElastiCache/latest/dg/accessing-elasticache.html)

- [Amazon Keyspaces](https://docs.aws.amazon.com/keyspaces/latest/devguide/what-is-keyspaces.html)

- [Keyspacesの整合性](https://docs.aws.amazon.com/keyspaces/latest/devguide/consistency.html)

- [KeyspacesとCassandraの機能差](https://docs.aws.amazon.com/keyspaces/latest/devguide/functional-differences.html)

- [Apache Cassandra architecture](https://cassandra.apache.org/doc/latest/cassandra/architecture/overview.html)

- [CockroachDB architecture](https://docs.cockroachlabs.com/docs/stable/architecture/glossary)

- [QLDBサポート終了](https://aws.amazon.com/jp/blogs/news/migration-from-amazon-qldb/)

- [RDS Multi-AZ deployment](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZ.html)

- [RDS Read Replicas](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html)

- [RDS Multi-AZ DB cluster](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/multi-az-db-clusters-concepts.html)

- [Redshift Spectrum overview](https://docs.aws.amazon.com/redshift/latest/dg/c-spectrum-overview.html)

- [Spectrum query performance](https://docs.aws.amazon.com/redshift/latest/dg/c-spectrum-external-performance.html)

- [Redshift streaming ingestion](https://docs.aws.amazon.com/redshift/latest/dg/materialized-view-streaming-ingestion.html)

- [Timestream for LiveAnalytics](https://docs.aws.amazon.com/timestream/latest/developerguide/what-is-timestream.html)

- [Timestream for LiveAnalyticsの新規アクセス終了](https://docs.aws.amazon.com/timestream/latest/developerguide/AmazonTimestreamForLiveAnalytics-availability-change.html)
