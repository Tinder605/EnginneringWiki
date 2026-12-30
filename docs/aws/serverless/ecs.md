---
date: 2026-12-30
created: 2026-12-31
---

# Amazon ECS：Task と Service

[共有会話](https://chatgpt.com/share/6b3573a0-b06c-83ec-b2ad-e197dcd0c1fe)で、ECS と EKS の差分、Task の複数起動、AZ 配置、フェイルオーバーを学んだ。ECS は AWS のコンテナ管理サービスで、Task の実行先として Fargate や EC2 などを選ぶ。[AWS 公式: 実行環境の選択](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/capacity-launch-type-comparison.html)

## Task の数と配置

| 要素 | 役割 |
| --- | --- |
| Cluster | Task をまとめて管理する単位 |
| Task Definition | コンテナイメージや CPU・メモリなどの実行構成 |
| Task | Task Definition から起動した実行単位 |
| Service | 指定した Task 数を維持し、停止した Task の代替を起動する |

`DesiredCount: 3` は常に 3 個の Task を維持したいという指定であり、1 個の主系と 2 個の待機系を意味しない。Web/API なら、通常時から 3 個がリクエストを処理できる。Task が停止したとき、Service は代替を起動する。[AWS 公式: ECS Service](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs_services.html)

```mermaid
flowchart LR
  U[利用者] --> A[ALB]
  A --> T1[Task 1 / AZ-a]
  A --> T2[Task 2 / AZ-c]
  A --> T3[Task 3 / AZ-d]
  S[ECS Service: 希望数 3] -.維持.-> T1
  S -.維持.-> T2
  S -.維持.-> T3
```

これは**概念図**。実際の AZ 配置には異なる AZ のサブネット、利用可能な容量、配置設定などが関わる。Fargate の Task はアクセス可能な AZ への分散がベストエフォートで、ECS の AZ リバランシングには適用条件がある。[AWS 公式: AZ リバランシング](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service-rebalancing.html)

## 障害時に分けて見る動き

1. ALB はターゲットのヘルスチェック結果に基づき、正常な宛先への転送を試みる。
2. ECS Service は希望数を満たすように代替 Task の起動を試みる。
3. 失った AZ が復旧した後の偏りは、設定に応じて AZ リバランシングで調整できる。

代替 Task の起動には容量とネットワークの条件が必要。ALB も全ターゲットが不健康な場合などには通常の「正常な宛先へ切り替える」説明が当てはまらない。[ALB のヘルスチェック](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html)、[ECS Service](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs_services.html)

## 設定の読み方

```yaml
# CloudFormation の抜粋。Cluster、Task Definition、サブネット等の定義は省略。
Type: AWS::ECS::Service
Properties:
  Cluster: !Ref AppCluster
  TaskDefinition: !Ref AppTaskDefinition
  DesiredCount: 3
  LaunchType: FARGATE
  NetworkConfiguration:
    AwsvpcConfiguration:
      Subnets:
        - !Ref PrivateSubnetA
        - !Ref PrivateSubnetC
      SecurityGroups:
        - !Ref AppSecurityGroup
      AssignPublicIp: DISABLED
```

これは会話の `DesiredCount` と複数 AZ のサブネット指定を読むための**抜粋**で、そのままデプロイできる完全なテンプレートではない。新規構成では AWS が推奨する Capacity Provider の選択も検討する。[AWS 公式: ECS の実行方式](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/capacity-launch-type-comparison.html)

関連: [EKS](eks.md)、[Fargate](fargate.md)、[ECS Anywhere](ecs-anywhere.md)、[全体像](index.md)
