---
date: 2026-12-30
created: 2026-12-31
---

# AWS Fargate：コンテナの実行基盤

[共有会話](https://chatgpt.com/share/6b3573a0-b06c-83ec-b2ad-e197dcd0c1fe)では ECS / EKS をコンテナの**管理方式**、EC2 / Fargate を**実行環境**として分けて考えた。Fargate はコンテナ実行用のサーバーを自分でプロビジョニング・管理せずに使える実行基盤。[AWS 公式: コンテナサービスの選択](https://docs.aws.amazon.com/decision-guides/latest/decision-guides/choosing-aws-container-service.html)

| 組み合わせ | 実行単位 | 自分で管理する主なもの |
| --- | --- | --- |
| ECS + Fargate | Task | アプリ、Task Definition、サービス設定、ネットワークなど |
| ECS + EC2 | Task | 上記に加え、EC2 の容量と OS など |
| EKS + Fargate | Pod | アプリ、Kubernetes リソース、Fargate Profile など |
| EKS + EC2 | Pod | 上記に加え、ノード容量と OS など |

EKS で Fargate を使う場合、対象 Pod は Fargate Profile のセレクターで選ぶ。Pod の実行にはプライベートサブネットなどの条件もある。[AWS 公式: EKS と Fargate](https://docs.aws.amazon.com/eks/latest/userguide/fargate.html)、[導入手順](https://docs.aws.amazon.com/eks/latest/userguide/fargate-getting-started.html)

会話の比較例では、ECS Task Definition の `Cpu: '256'`・`Memory: '512'` と、Pod のリソース要求 `cpu: 250m`・`memory: 512Mi` を並べた。記法と設定対象は異なるため、単純な文字列の対応表として扱わない。[ECS Task Definition](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_definitions.html)、[Kubernetes リソース管理](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)

関連: [ECS](ecs.md)、[EKS](eks.md)、[全体像](index.md)
