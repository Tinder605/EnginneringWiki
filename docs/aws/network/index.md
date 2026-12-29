# AWS ネットワーク

VPC 内外の接続、通信経路、負荷分散、AWS サービスへのプライベート接続、DNS の振り分けを整理する。2026年12月30日の [SAA ネットワーク総復習](saa-review.md) に詳しい仕組み・比較・復習問題を掲載した。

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

| 分類 | サービス・考え方 | 学習する観点 |
| --- | --- | --- |
| [ネットワークの基本](saa-review.md#vpc-cidr) | VPC、CIDR、サブネット | ネットワークの境界と IP アドレス |
| [ネットワーク間接続](saa-review.md#network-connectivity) | VPC Peering、Transit Gateway、Client VPN、Site-to-Site VPN、Direct Connect | 接続元・接続先・暗号化・推移性 |
| [経路制御](saa-review.md#routing) | IGW、NAT Gateway、ルートテーブル、Security Group、Network ACL | 経路と通信許可の違い |
| [負荷分散](saa-review.md#load-balancing) | ALB、NLB、GWLB、CLB | プロトコルと OSI 参照モデル |
| [固定 IP](saa-review.md#static-ip) | Elastic IP、Global Accelerator | リージョン内の固定入口とグローバル入口 |
| [プライベート接続](saa-review.md#vpc-endpoints) | Interface Endpoint、Gateway Endpoint | ENI とルートテーブル |
| [DNS](saa-review.md#route53) | Route 53 | Weighted、Latency、Geolocation など |

## 関連記事

- [AWS SAA：ネットワーク総復習](saa-review.md)
- [CloudFront](../edge/cloudfront.md)
- [AWS データベース](../database/index.md)
