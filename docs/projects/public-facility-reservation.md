---
date: 2026-12-25
created: 2026-12-26
---

# 公共施設予約の通知・承認フロー案

個人開発で、公共施設の予約候補を LINE へ通知し、承認後に予約操作へ進む方法を検討した。通知・承認・予約の本番実装や動作確認は未確認。

```mermaid
flowchart LR
    T[定期実行] --> N[LINE で候補を通知]
    N --> A[Postback による承認・却下]
    A --> V[送信者・予約対象・権限を確認]
    V -->|承認された場合| B[予約操作]
```

これは会話で検討した概念図。EventBridge、LINE Messaging API、Webhook、Playwright が候補に挙がった。自然言語の承認文を毎回 LLM で解析する代わりに、Postback のデータ、`userId`、予約 ID を組み合わせて承認操作を識別する考え方を整理した。LINE の Postback イベントはユーザーの操作で Webhook に送られる。[LINE Messaging API の Postback イベント](https://developers.line.biz/ja/reference/messaging-api/#postback-event)

| 確認が必要な点 | 理由 |
| --- | --- |
| 承認できる利用者の範囲 | 誤操作を防ぐため |
| 予約 ID の有効期限と重複処理 | 古いボタンや再送への対処 |
| 施設の利用規約と操作方法 | 自動予約を実行してよいか確認するため |

次は通知と承認の小さな試作で、Webhook の入力検証と重複処理を確かめる。
