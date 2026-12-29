---
date: 2026-12-30
---

# AWS Direct Connect：専用ネットワーク接続

拠点ネットワークと AWS の間に、インターネットサービスプロバイダーを経由しない専用接続を用意するサービス。用途に応じて仮想インターフェイスを設定し、VPC や公開 AWS サービスへの経路を設計する。[AWS: Direct Connect](https://docs.aws.amazon.com/directconnect/latest/UserGuide/Welcome.html)

```mermaid
flowchart LR
  Office[拠点ルーター] --> DX[Direct Connect 接続]
  DX --> AWS[AWS ネットワーク]
  AWS --> VPC[VPC など]
```

専用経路であっても、標準の Direct Connect 接続自体が通信を暗号化するとは考えない。暗号化が必要なら、対応する暗号化オプションや [Site-to-Site VPN](site-to-site-vpn.md) との組み合わせを設計する。[AWS: 転送中の暗号化](https://docs.aws.amazon.com/directconnect/latest/UserGuide/encryption-in-transit.html)

**選定の観点:** 複数拠点からの継続的な大容量通信やネットワーク経路の要件があるかを確認する。図は概念図であり、回線速度や遅延の保証を示さない。
