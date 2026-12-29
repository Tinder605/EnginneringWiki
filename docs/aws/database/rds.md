---
date: 2026-12-30
---

# Amazon RDS：2種類の Multi-AZ 配置

[演習会話](https://chatgpt.com/share/6b335f74-ffe8-83ec-aa66-606aa604b47a)の四択7・8、Q18。Q18 は8/10点。比較対象は一般の RDS の **Multi-AZ DB インスタンス配置**と **Multi-AZ DB クラスター配置**であり、Aurora クラスターではない。

| 観点 | Multi-AZ DB インスタンス | Multi-AZ DB クラスター |
| --- | --- | --- |
| AZ・台数 | 2 AZ に Primary と Standby の2台 | 3 AZ に Writer 1台、Reader 2台 |
| 待機側での読み取り | 不可 | Reader が読み取りを提供 |
| 複製 | 同期 | 準同期。コミットに少なくとも1台の Reader からの確認が必要 |
| 障害時 | 稼働中の Standby を昇格 | Reader の1台を昇格 |

[AWS: Multi-AZ DB インスタンス](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZSingleStandby.html)、[AWS: Multi-AZ DB クラスター](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/multi-az-db-clusters-concepts.html)

```mermaid
flowchart LR
  subgraph I[Multi-AZ DB インスタンス]
    P[AZ A: Primary] -->|同期複製| S[AZ B: Standby<br/>通常は読み取り不可]
  end
  subgraph C[Multi-AZ DB クラスター]
    W[AZ A: Writer] -->|準同期複製| R1[AZ B: Reader]
    W -->|準同期複製| R2[AZ C: Reader]
  end
```

**回答の修正点:** 「3〜15台」は Aurora Replica の台数と混同している。RDS Multi-AZ DB クラスターは基本構成が3台。また、障害時に Standby を起動するのではなく、すでに稼働する Standby/Reader が昇格する。[Aurora の共有ストレージ](../aurora-architecture.md)とは構成と複製方式を分けて覚える。
