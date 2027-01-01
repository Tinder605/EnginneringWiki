# AWS

AWS のサービスを、単独の役割と組み合わせ方の両方から学ぶ。SAA の学習では、サービス名だけでなく、セキュリティ・可用性・性能・コストの条件から構成を選ぶ理由を説明できるようにする。[AWS SAA-C03 試験ガイド](https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/)

## 今ある記事

| 分野 | 記事 | 主な観点 |
| --- | --- | --- |
| フロントエンドのWebとモバイル | [サービス別の一覧](frontend-mobile/index.md) | Amplify Hosting、Device Farm、X-Ray、Pinpointと周辺ツール |
| Infrastructure as Code | [AWS SAM](serverless/sam.md) | CloudFormation との関係、ビルドとデプロイ、Outputs |
| Compute | [AWS Lambda](serverless/lambda.md) | イベント、Function URL、同時実行、IAM |
| Container / Serverless | [サービス別の一覧](serverless/index.md) | ECS、EKS、Fargate、Anywhere、Hybrid Nodes の役割と障害時の動き |
| Edge / 配信 | [Amazon CloudFront](edge/cloudfront.md) | オリジン、キャッシュキー、OAC |
| 構成例 | [SAM・Lambda・CloudFront のデプロイ](sam-lambda-cloudfront.md) | 各サービスを組み合わせるときの値の受け渡し |
| Database | [Aurora のインスタンスと共有ストレージ](aurora-architecture.md) | AZ、インスタンス、ストレージの区別 |
| Database / 総復習 | [AWS × DDIA 技術学習まとめ](database/saa-ddia-review.md) | 8サービスの役割、データモデル・分散処理、SAA判断軸 |
| Network | [AWS ネットワーク](network/index.md) | VPC、接続方式、経路制御、ELB、固定 IP、VPC エンドポイント、Route 53 |
| Database / 問題演習 | [データベースサービス別まとめ](database/index.md) | 20問の解答・採点・復習点、8サービスの概念図 |

最初は各サービスの役割を読み、次に構成例へ戻ると、`template.yaml` の定義とリクエストの流れを結び付けやすい。IAM、S3、API Gateway などは今後必要に応じて独立した記事にする。
