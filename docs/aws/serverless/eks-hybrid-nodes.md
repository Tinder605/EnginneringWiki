---
date: 2026-12-30
created: 2026-12-31
---

# Amazon EKS Hybrid Nodes

[共有会話](https://chatgpt.com/share/6b3573a0-b06c-83ec-b2ad-e197dcd0c1fe)では、EKS Anywhere に加えて EKS Hybrid Nodes を比較した。EKS Hybrid Nodes は **AWS リージョン上の EKS コントロールプレーン**に、自社環境のサーバーや VM をワーカーノードとして接続する方式。ノード側の運用は利用者が担う。[AWS 公式: EKS Hybrid Nodes](https://docs.aws.amazon.com/eks/latest/userguide/hybrid-nodes-overview.html)

```mermaid
flowchart LR
  C[AWS リージョン: EKS コントロールプレーン] --> N[自社環境: Hybrid Node]
  N --> P[Pod]
```

これは**概念図**。コントロールプレーンとノードの間には安定した接続と適切なネットワーク経路が必要。切断が想定される環境では [EKS Anywhere](eks-anywhere.md) を含めて比較する。[AWS 公式: EKS のデプロイ形態](https://docs.aws.amazon.com/eks/latest/userguide/eks-deployment-options.html)

関連: [EKS](eks.md)、[ECS Anywhere](ecs-anywhere.md)、[全体像](index.md)
