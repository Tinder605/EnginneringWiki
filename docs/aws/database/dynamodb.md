---
date: 2026-12-29
---

# Amazon DynamoDB：読み取り整合性とクオラム

[演習会話](https://chatgpt.com/share/6b335f74-ffe8-83ec-aa66-606aa604b47a)の四択1・2、Q11・12。Q11 と Q12 は各6/10点。

## 更新直後の読み取り（Q11）

プロフィール更新が成功した直後でも、デフォルトの**結果整合性のある読み取り**では古い値が返る可能性がある。更新が止まれば値は最終的に収束する。ベーステーブルと LSI では `ConsistentRead=true` により**強い整合性のある読み取り**を選べ、読み取り開始前に成功した書き込みを反映する。GSI と DynamoDB Streams は結果整合性の読み取りのみ。[AWS: 読み取り整合性](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.ReadConsistency.html)

```mermaid
flowchart LR
  A[プロフィール更新成功] --> B[レプリカへの反映]
  B --> C[結果整合性の読み取り<br/>反映前なら旧値もあり得る]
  A --> D[強い整合性の読み取り<br/>成功済み更新を反映]
```

**回答の修正点:** 「複数レプリカにアクセスして最新状態を取得すること」が結果整合性の意味ではない。また「書き込んだレプリカへ読む」と一般的な保証の定義を置き換えない。まず API が保証する読み取り結果を説明し、内部の実現方法は分けて考える。

## `ConsistentRead=true` とリーダーレス読み取り（Q12）

強い読み取りを指定しても、読み取り先のレプリカ数が増えるとは限らない。公開された DynamoDB の構成説明では、パーティションの**リーダー**が強い読み取りを処理する。一方、リーダーレス方式の一例では複数のレプリカを読み、バージョンなどを比較する。[AWS Database Blog: DynamoDB のパーティションと読み取り](https://aws.amazon.com/blogs/database/part-2-scaling-dynamodb-how-partitions-hot-keys-and-split-for-heat-impact-performance/)、[Amazon Science: DynamoDB 論文](https://www.amazon.science/publications/amazon-dynamodb-a-scalable-predictably-performant-and-fully-managed-nosql-database-service)

| 方式 | 強い読み取りの考え方 | 注意 |
| --- | --- | --- |
| 公開された DynamoDB の単一リージョン構成 | リーダーが強い読み取りを処理 | `ConsistentRead` が読み取りレプリカ数を増やす、とは言えない |
| 一般的なリーダーレス方式の例 | 複数レプリカから読み、値の版を比較 | DynamoDB の実装に当てはめない |

```mermaid
flowchart LR
  subgraph D[DynamoDB 公開構成の概念]
    Client1[読み取り要求] --> Leader[リーダー<br/>強い読み取り]
    Leader -. 複製 .-> F1[フォロワー]
    Leader -. 複製 .-> F2[フォロワー]
  end
  subgraph L[リーダーレス方式の一般例]
    Client2[読み取り要求] --> R1[レプリカ1]
    Client2 --> R2[レプリカ2]
    R1 --> Compare[版を比較]
    R2 --> Compare
  end
```

固定された `N` 個のレプリカから書き込み成功に `W` 個、読み取りに `R` 個必要な単純モデルでは、`W + R > N` なら読み書き集合は少なくとも1つ重なる。演習のシミュレーターは `N=5, W=2, R=2` で重複しない可能性を示した。この不等式だけであらゆる障害や競合下の強い整合性を保証するわけではない。

**復習:** 結果整合性、強い整合性、read-after-write、読み取りクオラムを別の概念として説明できるようにする。グローバルテーブルの複数リージョン整合性は別の設定なので、単一リージョンの設問と混同しない。[AWS: グローバルテーブルの整合性](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.ReadConsistency.html#HowItWorks.ReadConsistency.GlobalTables)
