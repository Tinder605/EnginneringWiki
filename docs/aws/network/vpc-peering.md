---
date: 2026-12-30
---

# VPC Peering：2つの VPC を直接接続

VPC Peering は2つの VPC をプライベート IP で接続する。対向 VPC の CIDR を Peering 接続へ向けるルートと、必要な通信許可を設定する。CIDR が重なる VPC 間には作成できず、接続は**非推移的**。[AWS: Peering の仕組み](https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html)

```mermaid
flowchart LR
  A[VPC A] <-->|Peering| B[VPC B]
  B <-->|Peering| C[VPC C]
  A -.- X[A と C の通信には<br/>別の接続が必要]
  X -.- C
```

A–B と B–C が接続されても、A–C の経路として B を中継できない。接続数が多く、ハブ型の経路管理が必要なら [Transit Gateway](transit-gateway.md) を比較する。図は概念図。[AWS: VPC 接続方式の比較](https://docs.aws.amazon.com/whitepapers/latest/aws-vpc-connectivity-options/vpc-peering.html)
