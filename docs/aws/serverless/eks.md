---
date: 2026-12-30
created: 2026-12-31
---

# Amazon EKS：Kubernetes の実行単位

[共有会話](https://chatgpt.com/share/6b3573a0-b06c-83ec-b2ad-e197dcd0c1fe)では ECS と EKS の用語を比べ、同じ FastAPI を 3 個動かす設定を考えた。EKS は AWS が Kubernetes のコントロールプレーンを管理するサービス。アプリの実行先には EC2 ノードや Fargate などを選ぶ。[AWS 公式: EKS のデプロイ形態](https://docs.aws.amazon.com/eks/latest/userguide/eks-deployment-options.html)

## ECS の用語との比較

| 役割 | ECS | EKS / Kubernetes |
| --- | --- | --- |
| アプリの実行単位 | Task | Pod |
| 実行構成 | Task Definition | Pod template |
| 希望数と更新 | ECS Service | Deployment が ReplicaSet を管理 |
| 安定した接続先 | ALB の Target Group など | Kubernetes Service |

これは役割の対応であり、一対一で置き換えられるリソース一覧ではない。Kubernetes Service は Pod への安定した接続先を提供し、Deployment は指定した Pod 数を維持する。[Kubernetes Deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)、[Kubernetes Service](https://kubernetes.io/docs/concepts/services-networking/service/)

## 3 個の Pod を定義する例

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: fastapi
spec:
  replicas: 3
  selector:
    matchLabels:
      app: fastapi
  template:
    metadata:
      labels:
        app: fastapi
    spec:
      containers:
        - name: fastapi
          image: example.invalid/fastapi:1.0
          ports:
            - containerPort: 8000
          resources:
            requests:
              cpu: 250m
              memory: 512Mi
---
apiVersion: v1
kind: Service
metadata:
  name: fastapi
spec:
  selector:
    app: fastapi
  ports:
    - port: 80
      targetPort: 8000
```

`example.invalid` は説明用の架空のイメージ名。これは Kubernetes の対応関係を読むための例で、EKS クラスター、ノード、外部公開用ロードバランサーなどは定義していない。`replicas: 3` だけでは 3 AZ への分散は保証されない。AZ にまたがるノードを用意し、必要なら `topologySpreadConstraints` で配置条件を指定する。[Kubernetes: Pod Topology Spread Constraints](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/)

## 障害時の見方

Pod が失われた場合、Deployment / ReplicaSet は希望数を満たす新しい Pod を作ろうとする。既存 Pod への通信切り替え、Pod の再作成、ノード容量の確保は別の段階として考える。ECS の Task と同様、複数 Pod のメモリ内状態は自動で複製されない。[Kubernetes Deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)

関連: [ECS](ecs.md)、[Fargate](fargate.md)、[EKS Anywhere](eks-anywhere.md)、[EKS Hybrid Nodes](eks-hybrid-nodes.md)、[全体像](index.md)
