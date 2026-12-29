---
date: 2026-12-30
---

# Amazon Route 53：DNS ルーティング

Route 53 のルーティングポリシーは DNS 問い合わせに対して返すレコードを選ぶ。DNS は名前解決を担い、アプリケーションの通信パケットが Route 53 自体を経由するわけではない。[AWS: ルーティングポリシー](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy.html)

| ポリシー | 主な判断基準 |
| --- | --- |
| Simple | 基本的な DNS 応答 |
| Weighted | 設定した重み |
| Latency | AWS が測定するリージョン間の遅延情報 |
| Geolocation | DNS 問い合わせ元の地理的位置 |
| Geoproximity | 地理的な近接性とバイアス |
| Failover | 正常性に応じた主系・待機系 |
| Multivalue Answer | 複数の正常なレコード |
| IP-based | 問い合わせ元の IP 範囲 |

```mermaid
flowchart LR
  Client[利用者] --> DNS[Route 53<br/>名前解決]
  DNS -. DNS 応答 .-> Client
  Client -->|応答された宛先へ通信| App[アプリケーション]
```

**SAA 復習問題:** 新バージョンへ DNS 応答の約10%を割り当てるなら Weighted を検討する。これは HTTP リクエスト数の厳密な10%ではなく、DNS キャッシュなどの影響を受ける。Geolocation は問い合わせ元の位置に基づき、EC2 のリージョン名だけで決まらない。[Global Accelerator](global-accelerator.md) との違いは DNS の判断と通信経路の役割。図は概念図。
