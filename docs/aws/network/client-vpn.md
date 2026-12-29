---
date: 2026-12-30
---

# AWS Client VPN：個人端末からのリモート接続

自宅 PC などの**個人端末**から、AWS 内や拠点内の非公開リソースへ接続するためのマネージド VPN。クライアントアプリから Client VPN エンドポイントへ TLS の VPN 接続を張る。[AWS: Client VPN](https://docs.aws.amazon.com/vpn/latest/clientvpn-admin/what-is.html)

```mermaid
flowchart LR
  PC[自宅 PC] -->|TLS VPN| Endpoint[Client VPN エンドポイント]
  Endpoint --> VPC[VPC 内の非公開リソース]
```

**SAA 復習問題:** 自宅 PC から非公開の管理画面へ接続する場合の候補。VPN の作成だけで利用可能とはならず、認証・認可、ターゲットネットワークとの関連付け、経路、Security Group などを確認する。[AWS: Client VPN の仕組み](https://docs.aws.amazon.com/vpn/latest/clientvpn-admin/how-it-works.html) 拠点ネットワーク全体を接続する [Site-to-Site VPN](site-to-site-vpn.md) とは接続元が異なる。図は概念図。
