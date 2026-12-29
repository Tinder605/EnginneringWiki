---
date: 2026-12-30
---

# VPC Endpoint と AWS PrivateLink：AWS サービスへの経路

VPC 内から対応する AWS サービスへ、Internet Gateway や NAT Gateway を使わない経路を作る。Interface Endpoint はサブネット内の ENI とプライベート IP を入口とし、AWS PrivateLink を利用する。Gateway Endpoint は S3 と DynamoDB 向けで、ルートテーブルにプレフィックスリストへの経路を追加する。Gateway 型は PrivateLink を使わない。[AWS: PrivateLink](https://docs.aws.amazon.com/vpc/latest/privatelink/what-is-privatelink.html)、[Gateway Endpoint](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html)

```mermaid
flowchart LR
  EC2[Private Subnet の EC2] --> ENI[Interface Endpoint<br/>ENI・private IP]
  ENI --> PL[AWS PrivateLink] --> Service[Secrets Manager 等]
  EC2 --> Route[ルートテーブル]
  Route --> GW[Gateway Endpoint] --> S3[S3 / DynamoDB]
```

| 比較 | Interface 型 | Gateway 型 |
| --- | --- | --- |
| 接続方法 | ENI とプライベート IP、Private DNS 等 | ルートテーブルとプレフィックスリスト |
| PrivateLink | 利用する | 利用しない |
| 対応例 | Secrets Manager、SQS、KMS 等 | S3、DynamoDB |
| エンドポイントの追加料金 | 時間・データ処理などの料金あり | 追加料金なし |
| Security Group | エンドポイント ENI に設定できる | エンドポイント自体には設定しない |
| オンプレミスからの利用 | 構成次第で可能 | 直接利用できない |

**SAA 復習問題:** 同一 VPC から S3 へ NAT なしで接続するなら Gateway Endpoint、Secrets Manager へプライベート接続するなら Interface Endpoint。S3 と DynamoDB にも Interface 型の選択肢があるため、オンプレミスなどの要件で選び分ける。[AWS: S3 の2種類のエンドポイント](https://docs.aws.amazon.com/AmazonS3/latest/userguide/privatelink-interface-endpoints.html) IAM やエンドポイントポリシーによる認可は別途必要。図は概念図。
