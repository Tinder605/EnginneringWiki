---
date: 2026-12-30
---

# Amazon ElastiCache：Pub/Sub とキャッシュの効果

[演習会話](https://chatgpt.com/share/6b335f74-ffe8-83ec-aa66-606aa604b47a)の四択3・4、Q13・14。記述式は両問とも7/10点。

## Pub/Sub によるローカルキャッシュ更新（Q13）

アプリ A・B・C が各自のローカルキャッシュを持つ例。B と C は先にチャネルを `SUBSCRIBE` し、A が元データを更新した後、更新情報や無効化通知を `PUBLISH` する。B・C は受信してキャッシュを更新、または無効化して再取得する。切断中の通知は Redis Pub/Sub に蓄積されないため、再接続時に元 DB や Redis から正しい状態を取得し直す設計が要る。[AWS: ElastiCache の Pub/Sub](https://docs.aws.amazon.com/AmazonElastiCache/latest/dg/elasticache-use-cases.html)

```mermaid
sequenceDiagram
  participant A as アプリ A
  participant DB as 元 DB
  participant P as ElastiCache Pub/Sub
  participant B as アプリ B
  participant C as アプリ C
  B->>P: SUBSCRIBE
  C->>P: SUBSCRIBE
  A->>DB: データ更新
  A->>P: PUBLISH 更新・無効化通知
  P-->>B: 通知
  P-->>C: 通知（接続中のみ）
  Note over C,P: 切断中の通知は再送されない
  C->>DB: 再接続後に再取得
```

Q13 の回答では切断時の欠落と再取得は説明できていたが、通常時の Subscribe・Publish・キャッシュ更新の順序が不足した。耐久的なイベント配送が必要なら、Pub/Sub と Redis Streams / SQS の保持・再配信の違いを別途検討する。

## リードレプリカとネットワーク遅延（四択4・Q14）

ElastiCache for Redis OSS の通常のプライマリからリードレプリカへの複製は**非同期**。[AWS: レプリケーション](https://docs.aws.amazon.com/AmazonElastiCache/latest/dg/Replication.Redis.Groups.html)

インメモリ処理が速くても、アプリから遠いキャッシュへの**ネットワーク往復**は残る。共有会話の簡易モデルでは、RDS 処理5 ms、Redis 処理0.1 ms、双方へのネットワーク遅延50 ms と仮定し、直接参照55.0 ms、キャッシュヒット50.1 ms とした。これは測定値ではない。

| 簡易モデルのケース | 1回の応答時間 | 元 DB への読み取り（1,000件/秒、ヒット率95%） |
| --- | ---: | ---: |
| RDS 直接参照 | 50 + 5 = 55 ms | 1,000件/秒 |
| Redis にヒット | 50 + 0.1 = 50.1 ms | 50件/秒（キャッシュミス分のみ） |

```mermaid
flowchart LR
  A[毎秒1,000件の読み取り] --> C{キャッシュ}
  C -->|95% ヒット| H[Redis 応答]
  C -->|5% ミス| D[元 DB: 毎秒50件]
```

ネットワークが支配的なら単発応答の改善は小さいが、元 DB の CPU・I/O とアクセス数を削減できる。Q14 では前者は説明できていたが、この負荷削減の利点が不足した。図と数値はキャッシュミス時の追加遅延、更新、障害を含まない概念例。
