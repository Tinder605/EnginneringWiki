# AWS Serverless / コンテナ

この分類では Lambda と SAM に加え、12月30日の共有会話から12月31日に整理したコンテナ関連サービスをサービスごとに記録する。ECS と EKS は**管理方式**であり、実行環境に EC2 や Fargate を選べる。Fargate はサーバー管理を AWS に任せる**実行基盤**。したがって、この分類にあるすべての構成がサーバーレスになるわけではない。[AWS 公式: コンテナサービスの選択](https://docs.aws.amazon.com/decision-guides/latest/decision-guides/choosing-aws-container-service.html)

![AWS SAA コンテナ総復習。ECS、EKS、Fargate、Anywhere、AZ 分散と障害時の概念図](../../assets/aws/serverless/ecs-eks-saa.png)

この画像は[共有会話](https://chatgpt.com/share/6b3573a0-b06c-83ec-b2ad-e197dcd0c1fe)の**最後に作成された画像**で、画像内の日付は会話の日付（2026年12月30日）。記事の日付は整理した12月31日とした。構成と「毎秒120件」の値は説明用の例で、実際の配置・性能測定・復旧時間を示さない。用語の対応も一対一の製品互換を意味しない。

## サービス別の記事

| 記事 | 主な観点 |
| --- | --- |
| [Amazon ECS](ecs.md) | Task、Service、希望数、AZ 分散と障害時の動き |
| [Amazon EKS](eks.md) | Kubernetes の Pod、Deployment、Service、配置条件 |
| [AWS Fargate](fargate.md) | ECS / EKS で使うサーバーレス実行基盤 |
| [Amazon ECS Anywhere](ecs-anywhere.md) | AWS の ECS 管理機構と外部インスタンス |
| [Amazon EKS Anywhere](eks-anywhere.md) | 自社環境で管理する Kubernetes クラスター |
| [Amazon EKS Hybrid Nodes](eks-hybrid-nodes.md) | AWS 上の EKS 管理機構と自社環境のノード |
| [AWS Lambda](lambda.md) | イベントに応じたコード実行 |
| [AWS SAM](sam.md) | サーバーレスアプリケーションの定義とデプロイ |

## 会話で整理した対応関係

| 観点 | ECS | EKS / Kubernetes |
| --- | --- | --- |
| 稼働数の維持 | ECS Service の `DesiredCount` | Deployment の `replicas` と ReplicaSet |
| 実行構成 | Task Definition | Pod template |
| 実行単位 | Task | Pod |
| 通信の入口 | ALB の Target Group など | Kubernetes Service。外部公開には別途 LoadBalancer 等の構成が必要 |

対応は役割を理解するための**概念上の比較**。たとえば ECS Service と Kubernetes Service は同名でも役割が違う。[ECS Service](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs_services.html)、[Kubernetes Service](https://kubernetes.io/docs/concepts/services-networking/service/)

## 障害時の用語

- **冗長化**: 複数の処理先を用意すること。
- **フェイルオーバー**: 障害後、正常な処理先へトラフィックや処理を切り替えること。DB に限定されない。
- **自動復旧**: 停止・不健康になった実行単位の不足分を補うこと。
- **レプリケーション**: データや状態を複製すること。複数の API コンテナを起動しても、そのメモリ内の状態は自動で共有されない。

画像の例では、ALB の宛先切り替えと ECS Service の代替 Task 起動は別の動き。残った Task に処理が集中するため、必要な余力と配置先を確保する。ALB が正常なターゲットへ経路を切り替える条件は、ターゲットグループのヘルスチェック設定にも依存する。[ALB のヘルスチェック](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html)
