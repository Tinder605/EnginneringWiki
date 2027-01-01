---
date: 2027-01-01
created: 2027-01-01
---

# AWS Amplify Hosting

## 役割と利用場面

Amplify HostingはWebアプリのホスティングと継続的デプロイを支援する。Gitリポジトリを接続すると、設定したブランチへのpushなどを契機にビルド・デプロイできる。[AWS: Amplify Hosting](https://docs.aws.amazon.com/amplify/hosting/userguide/welcome.html)、[継続的デプロイ](https://docs.aws.amazon.com/amplify/latest/userguide/continuous-deployment.html)

会話では、RENDEZのReactフロントエンドや社会人サークル運営アプリの管理画面を公開する案が出た。既存のAPIやSupabaseを維持し、**Webの公開部分だけ**にAmplify Hostingを使うことも検討できる。これは採用案であり、導入済みという意味ではない。

## GitHub Actionsで自前デプロイする場合との比較

| 観点 | GitHub Actions → S3/CloudFront の例 | Amplify Hosting の例 |
| --- | --- | --- |
| ビルド・デプロイ | ワークフローを自分で記述 | Git連携後、Amplifyが実行 |
| AWSへの認証 | OIDC用IAMロールなどを設定 | WebホスティングだけならGitHub ActionsからAWSへ認証する設定は不要 |
| 配信と更新 | S3/CloudFrontやキャッシュ更新を管理 | Hostingが配信を管理 |
| 追加のAWS操作 | 必要な権限を個別に設定 | ビルドから別のAWSリソースを操作するなら権限設定が必要 |

```mermaid
flowchart LR
  G[GitHubへのpush] --> A[Amplify Hosting]
  A --> B[依存関係の取得・ビルド]
  B --> C[Webコンテンツの公開]
  C --> U[利用者のブラウザ]
```

GitHub連携にはAmplify GitHub Appへのリポジトリアクセス許可など、初期設定が必要。認証管理が**すべて不要になるわけではない**。GitHub ActionsでもOIDCを使えば長期アクセスキーを保存せずにAWSへアクセスできる。[AWS: GitHubリポジトリへのアクセス設定](https://docs.aws.amazon.com/amplify/hosting/userguide/setting-up-GitHub-access.html)、[GitHub: AWSのOIDC設定](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws)

## 未確認事項

RENDEZの実際のビルド設定、公開先、バックエンドとの接続方法、導入の有無はこの学習会話だけでは確認していない。
