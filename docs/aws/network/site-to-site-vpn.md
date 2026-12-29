---
date: 2026-12-30
---

# AWS Site-to-Site VPN：拠点と AWS の接続

拠点ネットワークと AWS を IPsec トンネルで接続する。AWS 側の接続先には Virtual Private Gateway（VGW）または Transit Gateway を利用でき、拠点側には Customer Gateway デバイスがある。接続には2つのトンネルが用意される。[AWS: Site-to-Site VPN の構成](https://docs.aws.amazon.com/vpn/latest/s2svpn/how_it_works.html)

```mermaid
flowchart LR
  Office[拠点ネットワーク] --> CGW[Customer Gateway]
  CGW <-->|IPsec トンネル| VGW[VGW または<br/>Transit Gateway]
  VGW --> VPC[AWS VPC]
```

拠点 CIDR へのルートと Security Group などの許可を設定する。標準的な構成ではインターネット上の暗号化されたトンネルを使う。個人端末からの接続には [Client VPN](client-vpn.md)、専用接続には [Direct Connect](direct-connect.md) を比較する。Direct Connect と VPN は組み合わせられる。[AWS: VPN の作成と経路](https://docs.aws.amazon.com/vpn/latest/s2svpn/SetUpVPNConnections.html) 図は概念図。
