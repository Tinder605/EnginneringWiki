---
date: 2027-01-01
created: 2027-01-01
---

# フロントエンドのWebとモバイル

2026年12月30日の学習を、サービスごとに整理する。RENDEZを例にした構成やテストケースは**検討例**であり、導入・動作検証済みの実装を示すものではない。

| 段階 | サービス | 覚え方 | 記事 |
| --- | --- | --- | --- |
| 公開 | AWS Amplify Hosting | Gitと連携してWebフロントエンドをビルド・配信 | [Amplify](amplify.md) |
| テスト | AWS Device Farm | クラウド上のモバイル端末で動作確認 | [Device Farm](device-farm.md) |
| 運用 | AWS X-Ray | 1リクエストの処理経路と遅延を追跡 | [X-Ray](x-ray.md) |
| 利用者への連絡 | Amazon Pinpoint（旧） | 旧マーケティング機能と現在の移行先を区別 | [Pinpoint](pinpoint.md) |

## 1枚まとめ

![AWS SAA アプリ開発・運用総復習。Amplify、Playwright、Device Farm、Pinpoint、CloudWatch、X-Rayを比較した図](../../assets/aws/frontend-mobile/saa-app-development-operations.png)

元会話の最後に作成された画像。RENDEZを使った説明例であり、図中の構成や「2秒」「1.5秒」は実装・計測結果を示さない。Pinpointの欄は旧サービスの学習用で、現在の選択肢は[サービス別の記事](pinpoint.md)を参照する。

```mermaid
flowchart LR
  Git[Gitリポジトリ] --> Amplify[Amplify Hosting: Webの公開]
  Test[Playwright: ブラウザE2E] -.-> Web[公開前のWebアプリ]
  Farm[Device Farm: 端末検証] -.-> Web
  Amplify --> Web
  Web --> API[API]
  API -.計装した処理.-> XRay[X-Ray: トレース]
  API -.通知の設計.-> Message[End User Messaging / SESなど]
```

この図は役割を並べた**概念図**。RENDEZの実際の構成や、サービス間の実装済み接続を表していない。PlaywrightはAWSサービスではなく、ブラウザ操作と期待結果の検証に使うツール。Device Farmは端末を提供し、Playwrightのテストをそのままモバイル実機で実行する関係ではない。[Playwrightのテスト](https://playwright.dev/docs/writing-tests)、[Device Farmの概要](https://docs.aws.amazon.com/devicefarm/latest/developerguide/welcome.html)

## 学習時の判断軸

- ReactなどのWebフロントエンドの公開とGit連携なら **Amplify Hosting**。
- Webの画面操作を自動検証するなら **Playwright**。端末固有の問題を確認するなら **Device Farm**。
- リクエストの経路や遅延箇所を調べるなら **X-Ray**。ログ・メトリクス・アラームとの組み合わせは **CloudWatch** を参照する。
- **Pinpointのエンゲージメント機能は2026年10月30日にサポート終了**。新規の通知・メール・キャンペーンは用途に応じた後継サービスを選ぶ。[AWSの移行案内](https://docs.aws.amazon.com/pinpoint/latest/userguide/migrate.html)
