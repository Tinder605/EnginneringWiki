---
date: 2026-12-19
learned_on: 2026-12-11
---

# MCP のツール連携

12月11日の振り返りでは、MCP の `tools/list` と `tools/call` を通じて、LLM を使うホストが外部機能を利用する流れを理解した。次は小さな MCP サーバーを作ってみたい。

```mermaid
sequenceDiagram
  participant U as ユーザー
  participant H as MCP ホストと LLM
  participant C as MCP クライアント
  participant S as MCP サーバー
  participant A as API・DB・ローカル処理
  U->>H: 自然言語で依頼
  H->>C: 利用できるツールを確認
  C->>S: tools/list
  S-->>C: ツール定義
  C-->>H: ツール定義
  H->>C: ツールと引数を選択
  C->>S: tools/call
  S->>A: 必要な処理を実行
  A-->>S: 結果
  S-->>C: ツール結果
  C-->>H: 結果
  H-->>U: 結果を使って回答
```

MCP サーバーそのものに LLM が必須なわけではない。ホスト側が公開されたツール定義を見て呼び出しを判断し、サーバーは API、DB、ファイル処理などを実行する。`resources` や `prompts` もあるが、この週の中心はツール呼び出しだった。

## 最初に作る候補

- ランチ店舗アプリの**既存 API が確認できれば**、読み取り専用の店舗検索ツール。
- AWS のスタック出力を読むツール。`Outputs` の学びとつながる。
- バッチ検証の結果とログを取得するツール。実行権限と隔離方法を先に決める。

既存 API のパスや認証方式は未確認。実装時には対象の仕様を確認する。MCP はバージョンにより接続手順が変わり得るため、使用する SDK とプロトコルの版を揃える。参考: [MCP のツール仕様（2026-07-28）](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)
