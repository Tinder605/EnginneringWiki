---
date: 2026-12-30
---

# AWS Global Accelerator：グローバルな固定入口

Global Accelerator は AWS エッジから広告される固定 Anycast IP を入口にし、AWS のグローバルネットワークを通してリージョン内のエンドポイントへ通信を送る。IPv4 のアクセラレーターには固定 IPv4 が2つ割り当てられる。[AWS: 構成要素](https://docs.aws.amazon.com/global-accelerator/latest/dg/introduction-components.html)

```mermaid
flowchart LR
  User[世界の利用者] --> IP[固定 Anycast IP]
  IP --> Backbone[AWS グローバルネットワーク]
  Backbone --> Tokyo[東京の ALB / NLB / EC2]
  Backbone --> Other[別リージョンの ALB / NLB / EC2]
```

標準アクセラレーターは設定とエンドポイントの正常性などに基づいて転送する。[Elastic IP](elastic-ip.md) は単一リージョンのリソースに関連付ける固定 IPv4 で、役割が異なる。リージョン内のターゲット分散には ALB / NLB を組み合わせられるが、必須ではない。[AWS: 仕組み](https://docs.aws.amazon.com/global-accelerator/latest/dg/introduction-how-it-works.html)、[エンドポイント](https://docs.aws.amazon.com/global-accelerator/latest/dg/about-endpoints.html)

**SAA 復習問題:** 世界共通の固定 IP で複数リージョンのアプリへ接続したい場合の候補。公開エンドポイントへのインターネットアクセスを想定するこの図に VPN は不要。[Route 53](route53.md) は DNS 応答を制御するサービスで、パケットの経路自体を Global Accelerator と同じように中継するものではない。図は概念図。
