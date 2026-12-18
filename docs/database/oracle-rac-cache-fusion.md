---
date: 2026-12-18
created: 2026-12-19
---

# Oracle RAC と Cache Fusion

2026年12月18日の振り返りでは、Oracle Autonomous Database（会話中では OAD と呼称）を理解する入口として、**データベースとインスタンスを分けて考える**ことを確認した。ここでは Oracle RAC の一般的な仕組みを記録する。会話に登場した実環境の構成を示すものではない。

## RAC と Data Guard は何を共有するか

| 観点 | Oracle RAC | Oracle Data Guard |
| --- | --- | --- |
| データベース | 複数インスタンスで1つのデータベースを利用 | プライマリとスタンバイが別々のデータベースを保持 |
| 主な目的 | インスタンス障害への対応、処理能力の拡張 | データ保護、災害復旧、可用性 |
| 整合性の要点 | インスタンス間のバッファキャッシュの調整 | REDO の転送とスタンバイへの適用 |

```mermaid
flowchart LR
  subgraph RAC[Oracle RAC の概念図]
    A[Instance A<br/>Buffer Cache] <--> G[GCS / GRD<br/>Cache Fusion]
    G <--> B[Instance B<br/>Buffer Cache]
    A --> D[(共有データベース)]
    B --> D
  end
  subgraph DG[Data Guard の概念図]
    P[(Primary DB)] -->|REDO 転送| S[(Standby DB)]
  end
```

Oracle の [RAC アーキテクチャの説明](https://docs.oracle.com/en/database/oracle/oracle-database/26/racad/introduction-to-oracle-rac/overview-of-oracle-rac-architecture-and-processing.html)では、GCS・GES・GRD が協調して Cache Fusion を実現すると説明される。[Autonomous Database の高可用性資料](https://docs.oracle.com/en/database/oracle/oracle-database/26/haovw/autonomous-database-serverless.html)も RAC と Autonomous Data Guard に言及している。ただし、利用していた環境の構成、サービス設定、スタンバイの有無は未確認。

## 共有 DB でもキャッシュ調整が必要な理由

各インスタンスは自分のメモリにデータブロックを保持する。A が更新しようとするブロックを B も保持している場合、ディスクを共有するだけでは B の保持するブロックの状態を管理できない。Oracle RAC は GCS と GRD でブロックの状態やアクセスを調整し、Cache Fusion でインスタンス間のブロック転送を行う。読み取り時に必要なバージョンは、SCN や UNDO を用いる読み取り一貫性とも関係する。[Oracle の RAC インスタンス解説](https://docs.oracle.com/en/database/oracle/oracle-database/26/adrac/rac_db_instance.html)は、インスタンス間の直接的なブロック転送を説明している。

| 用語 | 役割 |
| --- | --- |
| GCS | グローバルなキャッシュの調整 |
| GRD | ブロックなどの状態を追跡する分散ディレクトリ |
| Cache Fusion | インスタンス間のブロック転送とキャッシュ整合性 |
| SCN | データベース内の変更の論理的な順序を示す番号 |

**SCN が大きいキャッシュを単純に選ぶ仕組みではない。** ブロックのアクセス権の調整と、ある時点のデータを読むための一貫性制御は別の役割を持つ。TTL による期限切れや、分散データベースでの LWW による競合解決とも区別する。

## 今回の学びと未確認事項

RAC は複数インスタンスから共有 DB にアクセスする話、レプリケーションはデータの複製、パーティショニングはデータの分割を扱う。前週のマスタキャッシュ二重化問題とも「複数の場所に保持するデータの整合性」という観点でつながった。ただし、これらの機構は同一ではない。

- **確認した概念**: RAC では独立したインスタンスのバッファキャッシュを調整する。
- **未確認**: 実環境の RAC / Data Guard 構成、Cache Fusion の待機イベント、Aurora の共有ストレージとの詳細な差。
- **次の検証**: RAC の `gc current` / `gc cr` 統計と、Data Guard の REDO 転送方式を公式資料で追う。

出典: [12月第3週の共有会話](https://chatgpt.com/share/6b25623b-2a84-83ec-a618-4c97b8ff243e)。
