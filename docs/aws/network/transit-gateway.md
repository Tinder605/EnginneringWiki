---
date: 2026-12-30
---

# AWS Transit Gateway：複数ネットワークのハブ

多数の VPC や拠点ネットワークを集約する中央のルーター。VPC Peering をすべての組み合わせに張る代わりに、各ネットワークを Transit Gateway へアタッチし、Transit Gateway 側と VPC 側のルートを設計する。[AWS: Transit Gateway](https://docs.aws.amazon.com/vpc/latest/tgw/what-is-transit-gateway.html)

```mermaid
flowchart TB
  TGW[Transit Gateway]
  A[VPC A] <--> TGW
  B[VPC B] <--> TGW
  C[VPC C] <--> TGW
  Office[拠点] <-->|VPN 等| TGW
```

**SAA 復習問題:** 10個の VPC を集中的に接続・管理するなら Transit Gateway が候補。アタッチしただけですべてが相互通信できるわけではなく、ルートテーブルの関連付け・伝播と通信許可を確認する。[AWS: Transit Gateway のルートテーブル](https://docs.aws.amazon.com/vpc/latest/tgw/tgw-route-tables.html) 図は概念図。
