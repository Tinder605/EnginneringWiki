# AWS データベース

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
