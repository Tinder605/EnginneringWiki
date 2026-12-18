---
date: 2026-12-11
created: 2026-12-19
---

# AWS Lambda

AWS Lambda は、イベントや HTTP リクエストを受けてコードを実行するサービス。アプリケーションコードはハンドラーに置き、実行に必要な権限は実行ロールに与える。サーバーの常時運用を自分で行わずに、イベントに応じた処理を構成できる。[AWS 公式: Lambda の概要](https://docs.aws.amazon.com/lambda/latest/dg/welcome.html)

## リクエストが処理される流れ

```mermaid
flowchart LR
  A[イベント源または HTTP エンドポイント] --> B[Lambda 呼び出し]
  B --> C[実行環境]
  C --> D[ハンドラー]
  D --> E[応答・ログ・外部サービス]
```

初回や追加の同時実行時には実行環境の初期化が必要になることがある。既存の環境が再利用される場合もあるため、リクエストをまたいで残るメモリ上の状態を正しさの前提にはしない。[AWS 公式: 実行環境](https://docs.aws.amazon.com/lambda/latest/dg/concepts-basics.html)

## HTTP で呼び出す方法

| 方法 | 考える点 |
| --- | --- |
| Function URL | 単一の関数をシンプルな HTTP エンドポイントとして公開する。認証方式は `AWS_IAM` または `NONE`。 |
| API Gateway | 複数の API ルートや API 管理機能が必要な場合の候補。 |

Function URL を `NONE` にした場合、IAM 認証は行われない。公開範囲と関数のリソースポリシーを確認する。`AWS_IAM` を使う場合は呼び出し側の署名・権限を設計する。[AWS 公式: HTTP 呼び出し方法の選択](https://docs.aws.amazon.com/lambda/latest/dg/furls-http-invoke-decision.html)、[Function URL のアクセス制御](https://docs.aws.amazon.com/lambda/latest/dg/urls-auth.html)

## SAA 学習で押さえる判断

- **イベント源**: HTTP、オブジェクト作成、キュー、スケジュールなど、何が関数を起動するか。
- **同時実行**: リクエスト数が増えたときの実行数と、後段の DB・API にかかる負荷。
- **Reserved concurrency**: 関数が使える同時実行数を確保し、上限も設ける。
- **Provisioned concurrency**: 初期化済み実行環境を用意し、起動時の遅延を抑える。追加料金が発生する。
- **IAM**: 実行ロール、呼び出し権限、Function URL の認証を分けて考える。

[AWS 公式: 同時実行の設定](https://docs.aws.amazon.com/lambda/latest/dg/configuration-concurrency.html)

関連: [SAM](sam.md)、[CloudFront](../edge/cloudfront.md)、[デプロイ記事](../sam-lambda-cloudfront.md)
