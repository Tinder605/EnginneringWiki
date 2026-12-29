---
date: 2026-12-30
---

# Amazon VPC：CIDR・サブネット・経路と許可

[ネットワーク総復習](saa-review.md)で確認した VPC の基本。VPC はリージョン内の論理的に分離されたネットワークで、サブネットは1つの AZ に属する。CIDR は IP アドレス範囲を表す。[AWS: VPC](https://docs.aws.amazon.com/vpc/latest/userguide/what-is-amazon-vpc.html)、[AWS: サブネット](https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html)

| IPv4 CIDR | 総アドレス数 | AWS サブネットで通常利用可能 |
| --- | ---: | ---: |
| `/16` | 65,536 | 65,531 |
| `/24` | 256 | 251 |
| `/28` | 16 | 11 |

総数は `2^(32 - プレフィックス長)`。AWS は各サブネットで IPv4 アドレスを5個予約する。[AWS: サブネットの IP アドレス](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html)

## Public / Private とルート

Internet Gateway（IGW）への直接ルートを持つサブネットが Public Subnet、持たないものが Private Subnet。IGW は VPC に取り付けるだけで通信を許可するものではなく、ルートとパブリック IP、通信許可も必要。Private Subnet からの外向き通信には [NAT Gateway](nat-gateway.md) などを使える。[AWS: Internet Gateway](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html)

```mermaid
flowchart LR
  Internet[インターネット] <--> IGW[Internet Gateway]
  IGW <--> Public[Public Subnet<br/>IGW へのルート]
  Private[Private Subnet<br/>IGW への直接ルートなし] --> NAT[NAT Gateway]
  NAT --> IGW
```

| ルートの宛先例 | ターゲット例 | 用途 |
| --- | --- | --- |
| VPC の CIDR | `local` | VPC 内部 |
| `0.0.0.0/0` | `igw-...` | IPv4 インターネット |
| `0.0.0.0/0` | `nat-...` | NAT 経由の外向き通信 |
| S3 のプレフィックスリスト | `vpce-...` | Gateway Endpoint |
| 対向 VPC の CIDR | `pcx-...` / `tgw-...` | Peering / Transit Gateway |

これは**別々のルート設定例**。ルートテーブルは送信先を選び、原則として最長プレフィックス一致で評価する。Security Group はステートフルな通信許可、Network ACL はステートレスなサブネット単位の制御。経路があっても許可がなければ通信できない。[AWS: ルートの例](https://docs.aws.amazon.com/vpc/latest/userguide/route-table-options.html)、[AWS: Security Group と NACL の比較](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Security.html)

**確認箇所:** VPC コンソール → ルートテーブル → ルート／サブネットの関連付け。上の図は概念図で、実際のデプロイ構成ではない。
