---
date: 2026-12-11
created: 2026-12-19
updated: 2026-12-19
---

# MCP のツール連携

12月11日の会話で、MCP サーバーにも LLM があり自然言語を解釈する、という当初のイメージを修正した。基本的な構成では、**サーバーは利用可能なツールを公開して実行し、ホスト側が LLM とツール呼び出しを結び付ける**。この区別から、Google Cloud などが提供する連携基盤の価値も考えた。以下は学んだ仕組みと検討した設計案であり、実際に MCP サーバーを構築した記録ではない。

## Host・Client・Server の役割

| 要素 | 担当すること | 会話で修正した理解 |
| --- | --- | --- |
| MCP Host | ユーザーとの対話、LLM の利用、ツール結果の取り込みを管理する AI アプリ | LLM の判断を担うのは通常こちらのアプリ側 |
| MCP Client | Host 内で MCP Server とのプロトコル通信を行う | `tools/list` と `tools/call` を送る |
| MCP Server | ツール定義を公開し、呼び出された処理を実行する | LLM の内蔵は必須ではない |
| 外部 API・DB | 実際のデータや業務機能を提供する | MCP Server の背後に置けるが、MCP 自体とは別 |

この役割分担は [MCP のアーキテクチャ概要](https://modelcontextprotocol.io/docs/2026-07-28/learn/architecture)と[ツール仕様](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)に基づく。Host が LLM にどのツール情報をどう渡すかは、MCP が一律に決める範囲ではない。

次の図は**概念図**。特定の製品や自作アプリの実装を表していない。

```mermaid
sequenceDiagram
  participant U as ユーザー
  participant H as MCP Host と LLM
  participant C as MCP Client
  participant S as MCP Server
  participant A as 外部 API・DB
  U->>H: 自然言語で依頼
  H->>C: 利用可能なツールを確認
  C->>S: tools/list
  S-->>C: 名前・説明・入力スキーマ
  C-->>H: ツール定義
  H->>H: 利用するツールと引数を判断
  H->>C: 呼び出しを依頼
  C->>S: tools/call（名前・引数）
  S->>A: 必要に応じて処理を依頼
  A-->>S: 結果
  S-->>C: ツール結果
  C-->>H: ツール結果
  H-->>U: 結果を使って回答
```

`tools/list` はツールの名前、説明、`inputSchema` などを返す。`tools/call` はツール名と引数を指定する。Server は API や DB を呼び出す代わりに、その内部で処理を完結させてもよい。また MCP にはツール以外に `resources` と `prompts` もあるが、この会話ではツールの発見と実行を中心に学んだ。[MCP ツール仕様](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)

### 「サーバー側に LLM がある」という理解との違い

会話で想定していた「クライアントが自然言語を送ると、サーバー側の LLM が解釈して処理を選ぶ」構成も、独自アプリとしては作れる。ただし、**MCP Server に LLM を置くことは MCP の要件ではない**。MCP が標準化するのは Host 側と Server 側の能力公開・呼び出しのインターフェースであり、LLM の配置や推論方法はアプリの設計による。[MCP アーキテクチャ概要](https://modelcontextprotocol.io/docs/2026-07-28/learn/architecture)

## 標準化と集約は別の話

MCP に対応すると、複数のサービスが**同じ種類の操作でツールを公開**できる。各 Server が一つの Server に自動的に合体するわけではない。Host は複数の MCP Server と接続でき、各 Client がそれぞれとの通信を担当する。複数の Server を単一の接続先にまとめる Gateway は、採用する場合に別途設計する構成である。[MCP アーキテクチャ概要](https://modelcontextprotocol.io/docs/2026-07-28/learn/architecture)

| 観点 | 個別連携 | MCP を採用した連携 |
| --- | --- | --- |
| ツールの発見 | 連携先ごとの API や設定を読む | `tools/list` で公開ツールを取得する |
| 実行の窓口 | 連携先ごとに呼び出し方が異なる | `tools/call` を使う |
| 背後の業務 API | 連携先ごとに存在する | 引き続き存在し、Server が呼び出せる |
| 認証・権限・契約 | 個別に考慮する | 引き続き個別に考慮する |

会話中の「N 個の AI アプリと M 個のサービスなら N×M の個別接続が、共通規格への N+M の対応に近づく」という説明は、**インターフェース実装数を理想化したモデル**。実際の工数や接続数が必ずその通りになるという計測結果ではない。接続先ごとの認証、データ形式、権限、運用は残る。

### REST API・データ連携・A2A との位置付け

| 方式 | 主に扱うこと | MCP との関係 |
| --- | --- | --- |
| REST API / gRPC | アプリ間でデータや機能を呼び出す | MCP Server の背後で利用できる |
| ETL / CDC / データ共有 | データを転送・同期・共有する | MCP を使わずに成立する |
| MCP | AI アプリにツールやコンテキストを公開する | 既存 API の上に置くこともできる |
| A2A | エージェント間の発見・通信・協調 | ツール公開とは異なる用途を扱う |

Google Cloud と Salesforce の連携も、すべてが MCP によるものとは言えない。例えば Salesforce Data 360 と BigQuery のゼロコピー共有は、MCP とは別のデータ連携として説明されている。[Google Cloud の Salesforce Data 360 連携資料](https://docs.cloud.google.com/cortex/docs/source-system-integration/salesforce-data-cloud)。A2A については[Google のプロトコル解説](https://developers.googleblog.com/developers-guide-to-ai-agent-protocols/)を参照。

## Google Cloud を使うと何が増えるか

会話での問いは「GCP を使えば、他サービスの MCP 連携を GUI で簡単に設定できるのか」だった。**利用する製品と接続先によるが、GUI で MCP ツールを組み込む方法がある**。Gemini Enterprise の Workflow Builder では、MCP Server をワークフローのステップとして追加する方法と、Gemini agent のステップでツールとして利用可能にする方法が文書化されている。前者は設定したステップで実行し、後者はモデルが必要に応じて呼び出す。利用には管理者による機能の有効化と、アクセス可能な MCP Server の準備が必要。[Workflow Builder の MCP 接続手順](https://docs.cloud.google.com/gemini/enterprise/docs/workflow-builder/connect-mcp-servers)

Google Cloud が提供するリモート MCP Server には、対応サービスについて IAM による制御や監視などの運用機能がある。一方で、**Google Cloud の IAM は任意の外部 MCP Server にそのまま適用されるわけではない**。外部サービスの認証・権限や独自ロジックは接続先ごとに設計する。[Google Cloud MCP Server 概要](https://docs.cloud.google.com/mcp/overview)、[IAM による制御](https://docs.cloud.google.com/mcp/control-mcp-use-iam)

| 選択肢 | 会話から整理した利点 | 確認が必要な点 |
| --- | --- | --- |
| 自前の Host / Client / Server | 接続方法や実行方法を自分で決められる | 認証、権限、運用、監視の実装 |
| Gemini Enterprise Workflow Builder | GUI で対応する MCP 接続をワークフローや agent に組み込める | 機能の有効化、接続先、利用条件 |
| Google Cloud のリモート MCP Server | 対応する Google サービスのツールと管理機能を利用できる | 対応サービス、IAM 設計、監査設定 |
| Cloud Run 等で独自 Server を公開 | 自分のツールをリモートで提供できる | Server 自体の実装と運用 |

この表は採用判断のための整理で、費用や開発時間の比較を実測したものではない。Google Cloud の提供内容は製品ごとに異なる。[Google Cloud MCP Server 概要](https://docs.cloud.google.com/mcp/overview)

### 業務エージェントの例

「売上データを調べて報告する」という会話中の例を、**未実装の概念図**として示す。Salesforce、BigQuery、Slack 等がこの構成で接続済みだと確認したものではない。

```mermaid
flowchart LR
  U[利用者の依頼] --> H[AI アプリ・エージェント]
  H --> C[MCP Client]
  C --> S1[売上情報の MCP Server]
  S1 --> D1[売上データソース]
  C --> S2[報告用の MCP Server]
  S2 --> D2[連絡サービス]
  D1 --> S1 --> C --> H
  H --> C
```

実際の設計では、読み取りと送信の権限、送信前の確認、エラー時の扱いを決める必要がある。MCP のツール仕様も、ツールの公開・実行の可視化とユーザーによる拒否の機会を推奨している。[MCP ツール仕様](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)

## 次に試すこと

- 読み取り専用のツールを一つ持つ MCP Server を作り、`tools/list` の定義と `tools/call` の結果を確認する。
- ランチ店舗アプリの**既存 API が確認できれば**、店舗検索ツールを候補にする。API のパスと認証方式は未確認。
- AWS のスタック出力やバッチ検証結果を読むツールも候補。実行権限と作業領域の隔離方法を先に決める。
- 使用する SDK が対応する MCP プロトコルの版を確認する。

**未確認**: 自作サービスへの MCP 導入、Google Cloud 上での接続設定、各外部サービスとの接続方式、工数・費用の効果。実際に試した後で検証結果を追記する。
