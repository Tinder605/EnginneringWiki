# AWS データベース

2026年12月27日の [AWS データベースサービス × DDIA 技術学習まとめ](saa-ddia-review.md) は、8サービスをデータモデル、レプリケーション、パーティショニング、整合性、用途から整理した総復習ノート。12月29日の問題演習は下記のサービス別記事と採点結果を参照。

## 全体像

![AWS データベース × DDIA 総復習。DynamoDB、ElastiCache、Keyspaces、Neptune、QLDB、RDS、Redshift、Timestream](../../assets/aws/database/saa-ddia-review.png)

2026年12月27日の学習用インフォグラフィック。提供状況や公開設計に関する補足は [総復習の記事](saa-ddia-review.md) と下記の個別記事を参照。

```mermaid
flowchart TB
  App[業務アプリ] --> OLTP[RDS / DynamoDB / Keyspaces]
  App <--> Cache[ElastiCache]
  App --> Graph[Neptune: 関係探索]
  App --> Ledger[QLDB: 台帳の概念<br/>サポート終了]
  OLTP --> ETL[データ連携・ETL]
  ETL --> Analytics[Redshift: 分析]
  S3[S3: データレイク] -->|外部テーブル| Analytics
  Sensor[IoT・メトリクス] --> Stream[収集・ストリーム加工]
  Stream --> TS[Timestream: 時系列保存]
  Analytics --> BI[可視化・分析]
  TS --> BI
```

用途の概念図であり、特定の実装や提供中のサービス構成を表すものではない。QLDB はサポート終了済みで、Timestream の提供形態については [時系列 DB の記事](timestream.md) を参照。

## サービス別演習

[共有会話の問題演習](https://chatgpt.com/share/6b335f74-ffe8-83ec-aa66-606aa604b47a)をサービス別に整理した。四択は **9/10**、記述式は回答した6問で **36/60**。記述式の Q15・Q16・Q17・Q20 は未回答であり、以下の記事の解説は復習用の補足であって採点済み回答ではない。図はすべて構成や処理を説明する**概念図**で、実際にデプロイした構成ではない。

| サービス | 問題 | 学んだ点・復習点 |
| --- | --- | --- |
| [DynamoDB](dynamodb.md) | 四択1・2、Q11・12 | 強い読み取り、GSI、リーダーとクオラムの違い |
| [ElastiCache](elasticache.md) | 四択3・4、Q13・14 | Pub/Sub の通知欠落、非同期複製、ネットワーク遅延 |
| [Keyspaces](keyspaces.md) | 四択5・6、Q15 | Partition Key / Clustering Key、Cassandra との関係 |
| [Neptune](neptune.md) | Q16 | ノードとエッジによる友人の友人の探索 |
| [QLDB](qldb.md) | Q17 | ジャーナルと SSTable の目的の違い、サービス終了 |
| [RDS](rds.md) | 四択7・8、Q18 | Multi-AZ DB インスタンスとクラスター |
| [Redshift](redshift.md) | 四択9、Q19 | Spectrum、Parquet、分散実行 |
| [Timestream](timestream.md) | 四択10、Q20 | 時系列保存、IoT データパイプライン |

## 採点結果と復習優先度

| 問題 | 概念 /4 | 正確性 /4 | 説明 /2 | 合計 /10 | 主な不足 |
| --- | ---: | ---: | ---: | ---: | --- |
| Q11 | 3 | 1 | 2 | 6 | 結果整合性と読み取りクオラムを混同 |
| Q12 | 3 | 2 | 1 | 6 | リーダーレス方式との比較が不足 |
| Q13 | 3 | 3 | 1 | 7 | 通常時の Publish / Subscribe が不足 |
| Q14 | 3 | 3 | 1 | 7 | DB 負荷削減の説明が不足 |
| Q18 | 4 | 2 | 2 | 8 | RDS クラスターと Aurora の台数を混同 |
| Q19 | 1 | 1 | 0 | 2 | Spectrum の実行過程が不足 |

四択で間違えたのは Keyspaces / Cassandra の **Clustering Key**。共有会話では、整合性とクオラム、列指向と分散クエリ、Partition Key と Clustering Key を優先復習項目としている。SAA-C03 本番は選択式で、ここでの記述式は理解確認のために作られた問題。[AWS 公式試験ガイド](https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/)
