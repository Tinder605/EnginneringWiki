---
date: 2026-12-30
---

# Amazon Keyspaces：Cassandra 互換とキー設計

[演習会話](https://chatgpt.com/share/6b335f74-ffe8-83ec-aa66-606aa604b47a)の四択5・6、Q15。Q15 は未回答。既存の Apache Cassandra アプリケーションをサーバー運用の負担を抑えて AWS で利用する問いでは、CQL とドライバーを利用できるマネージドサービス **Amazon Keyspaces** が該当する。ただし Cassandra と完全に同じ機能ではない。[AWS: Keyspaces の仕組み](https://docs.aws.amazon.com/keyspaces/latest/devguide/how-it-works.html)、[機能差](https://docs.aws.amazon.com/keyspaces/latest/devguide/functional-differences.html)

## 四択で間違えた Clustering Key

四択10問中の唯一の誤答。**Partition Key** はデータを格納するパーティションを決め、**Clustering Column/Key** は同一パーティション内の行の識別・順序を決める。共有会話では前者を後者の役割として選んでいた。[AWS: Keyspaces の主キー](https://docs.aws.amazon.com/keyspaces/latest/devguide/how-it-works.html)

```mermaid
flowchart TB
  PK[Partition Key] --> P1[パーティション A]
  PK --> P2[パーティション B]
  CK[Clustering Key] --> S1[A 内の行の順序]
  CK --> S2[B 内の行の順序]
```

| キー | 主な役割 | 覚え方 |
| --- | --- | --- |
| Partition Key | どのパーティションに置くか | 配置 |
| Clustering Key | パーティション内でどの行か、どの順序か | 内部の並び |

## Cassandra と CockroachDB の比較（Q15、未回答）

この設問は製品内部を問う発展問題。以下は復習用の整理で、Keyspaces の内部実装を Cassandra と同一視しない。

| 観点 | Apache Cassandra 系 | CockroachDB |
| --- | --- | --- |
| データモデル | ワイドカラム型、パーティションとクラスタリング列 | 分散 SQL のリレーショナル表 |
| クエリ | CQL | SQL |
| 複製・整合性 | レプリカと読み書きの整合性レベルを扱う | Range 単位の Raft 複製と分散トランザクション |
| 書き込みの捉え方 | 選んだ整合性レベルに応じて応答条件が変わる | Raft とトランザクションの規則に従いコミットする |

Keyspaces 自体は同一リージョンの複数 AZ に3重複製し、サポートする Cassandra 整合性レベルが定められている。[AWS: Keyspaces の整合性](https://docs.aws.amazon.com/keyspaces/latest/devguide/consistency.html) CockroachDB 側の分散トランザクションは[公式の処理説明](https://docs.cockroachlabs.com/docs/v25.4/architecture/life-of-a-distributed-transaction)を参照。実務で移行を判断する場合は CQL の対応範囲を個別に検証する。
