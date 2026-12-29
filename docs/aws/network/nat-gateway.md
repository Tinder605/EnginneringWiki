---
date: 2026-12-30
---

# NAT Gateway：Private Subnet からの外向き通信

[総復習](saa-review.md)で扱った Public NAT Gateway は、Private Subnet のリソースが IPv4 の外部通信を開始するための経路。インターネット側から、未要求の接続を Private Subnet のインスタンスへ開始する用途ではない。[AWS: NAT Gateway のユースケース](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-scenarios.html)

```mermaid
flowchart LR
  EC2[Private Subnet の EC2] -->|外向き| NAT[Public Subnet の<br/>Public NAT Gateway]
  NAT --> IGW[Internet Gateway]
  IGW --> Internet[インターネット]
```

Private Subnet のルートテーブルでは対象通信を NAT Gateway に向け、Public NAT Gateway のある Public Subnet から IGW へ出る。S3 や DynamoDB だけが宛先なら [Gateway Endpoint](vpc-endpoints.md) を検討できる。ルートの具体例は [VPC](vpc.md) に整理した。[AWS: NAT へのルート](https://docs.aws.amazon.com/vpc/latest/userguide/route-table-options.html)

**設計上の区別:** NAT Gateway は通信の出口、[Internet Gateway](vpc.md) は VPC とインターネットの接続口、[VPC Endpoint](vpc-endpoints.md) は対応する AWS サービスへの専用経路。図は概念図。
