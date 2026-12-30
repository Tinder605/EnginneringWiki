---
date: 2026-12-30
created: 2026-12-31
---

# Amazon EKS Anywhere

[共有会話](https://chatgpt.com/share/6b3573a0-b06c-83ec-b2ad-e197dcd0c1fe)では、ECS Anywhere と EKS Anywhere の管理機構の場所を比較した。EKS Anywhere は自社環境で Kubernetes クラスターを構築・運用するための製品で、コントロールプレーンとワーカーノードを自社環境に置く。クラスターのライフサイクルと保守は利用者が担う。[AWS 公式: EKS のデプロイ形態](https://docs.aws.amazon.com/eks/latest/userguide/eks-deployment-options.html)

```mermaid
flowchart LR
  C[自社環境: Kubernetes コントロールプレーン] --> N[自社環境: ワーカーノード]
  N --> P[Pod]
```

これは**概念図**。AWS 上に管理機構がある [EKS Hybrid Nodes](eks-hybrid-nodes.md) とは接続要件と運用責任が異なる。通信が不安定または切断される環境も候補となるが、実際のアプリがどの依存先を必要とするかは別途確認する。[AWS 公式: EKS のデプロイ形態](https://docs.aws.amazon.com/eks/latest/userguide/eks-deployment-options.html)

関連: [EKS](eks.md)、[ECS Anywhere](ecs-anywhere.md)、[全体像](index.md)
