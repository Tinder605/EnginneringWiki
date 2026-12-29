# AWS ネットワーク

VPC 内外の接続、通信経路、負荷分散、AWS サービスへのプライベート接続、DNS の振り分けをサービスごとに整理した。比較と復習問題は [SAA ネットワーク総復習](saa-review.md) にまとめた。

## 全体像

![AWS SAA ネットワーク総復習。VPC・ネットワーク接続・ELB・固定 IP・VPC エンドポイント・Route 53](../../assets/aws/network/saa-network-review.png)

2026年12月30日の学習用インフォグラフィック。細かな条件や補足は [総復習の記事](saa-review.md) を参照。

以下はサービスの位置付けを示す概念図で、すべてを同時に採用する構成ではない。

```mermaid
flowchart TB
  User[インターネット利用者] --> DNS[Route 53: DNS]
  User --> GA[Global Accelerator: グローバルな固定入口]
  User --> IGW[Internet Gateway]
  GA --> LB[ALB / NLB]
  IGW --> LB
  subgraph VPC[VPC]
    LB --> App[アプリケーション]
    App --> EP[Interface / Gateway Endpoint]
    App --> NAT[NAT Gateway]
  end
  EP --> AWS[AWS サービス]
  NAT --> Internet[インターネット]
  Office[拠点ネットワーク] --> Link[Site-to-Site VPN / Direct Connect]
  Link --> TGW[Transit Gateway 等]
  TGW --> VPC
```

DNS は接続先の名前解決を行うものであり、通信パケットが Route 53 を経由するという意味ではない。

| 分類 | 記事 | 主な観点 |
| --- | --- | --- |
| VPC 基本 | [Amazon VPC](vpc.md) | CIDR、サブネット、IGW、ルート、SG / NACL |
| 外向き通信 | [NAT Gateway](nat-gateway.md) | Private Subnet からの通信 |
| VPC 間 | [VPC Peering](vpc-peering.md) | 直接接続、非推移性 |
| 複数ネットワーク | [Transit Gateway](transit-gateway.md) | ハブと経路管理 |
| 個人端末 | [Client VPN](client-vpn.md) | リモートアクセス |
| 拠点 | [Site-to-Site VPN](site-to-site-vpn.md) | IPsec、VGW / TGW |
| 専用接続 | [Direct Connect](direct-connect.md) | 専用経路と暗号化 |
| 負荷分散 | [Elastic Load Balancing](elastic-load-balancing.md) | ALB / NLB / GWLB / CLB |
| 固定 IP | [Elastic IP](elastic-ip.md) | リージョン内の固定 IPv4 |
| グローバル入口 | [Global Accelerator](global-accelerator.md) | Anycast IP、複数リージョン |
| プライベート接続 | [VPC Endpoint / PrivateLink](vpc-endpoints.md) | Interface 型と Gateway 型 |
| DNS | [Route 53](route53.md) | Weighted、Latency、Geolocation など |

## 関連記事

- [AWS SAA：ネットワーク総復習](saa-review.md)
- [CloudFront](../edge/cloudfront.md)
- [AWS データベース](../database/index.md)
