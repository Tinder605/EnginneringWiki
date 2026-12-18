---
date: 2026-12-11
created: 2026-12-19
---

# Amazon CloudFront

CloudFront は、利用者に近いエッジからコンテンツを配信するサービス。オリジン（S3 や HTTP サーバーなど）から取得した応答を、設定に応じてキャッシュする。キャッシュにあればエッジから返し、なければオリジンへ取りに行く。[AWS 公式: 配信の流れ](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/HowCloudFrontWorks.html)

```mermaid
flowchart LR
  U[利用者] --> E[CloudFront エッジ]
  E -->|キャッシュヒット| U
  E -->|キャッシュミス| O[オリジン]
  O --> E
```

## 主要な設定

| 用語 | 何を決めるか |
| --- | --- |
| Distribution | 配信全体の設定 |
| Origin | 元データや API を取得する先 |
| Cache behavior | パスごとのオリジン、許可する HTTP メソッド、キャッシュや HTTPS の方針 |
| Cache policy | キャッシュキーに含めるヘッダー・Cookie・クエリ文字列と TTL |
| Origin request policy | キャッシュキーには含めず、オリジンへ転送する値 |

たとえば `/api/*` とそれ以外で異なるオリジンを選べる。ただし、パスの優先順位と認証・キャッシュ設定を誤ると意図しない応答を返す。ユーザーごとに内容が変わる API をキャッシュする場合は、キャッシュキーに何を含めるかを特に確認する。[AWS 公式: Cache behavior](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistValuesCacheBehavior.html)、[Cache key](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/controlling-the-cache-key.html)、[Origin request policy](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/controlling-origin-requests.html)

## オリジンを保護する

S3 をオリジンにする場合、Origin Access Control（OAC）を使い、CloudFront 経由でだけ取得できる構成を検討する。Lambda Function URL をオリジンにする場合も OAC を利用できる。その場合、Function URL は `AWS_IAM` にし、CloudFront への呼び出し権限を設定する。[AWS 公式: S3 の OAC](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html)、[Lambda URL の OAC](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-lambda.html)

## SAA 学習で押さえる判断

- **レイテンシとオリジン負荷**: キャッシュヒット率を上げると、オリジンへのリクエストを減らせる。
- **更新頻度**: TTL とオリジンの `Cache-Control` をどう使うか。
- **アクセス制御**: オリジンへの直接アクセスを防ぐ設定と、閲覧者を制限する署名付き URL / Cookie は目的が異なる。
- **複数オリジン**: 静的ファイルと API を分けるとき、パスごとの behavior とキャッシュ方針を確認する。

関連: [SAM](../serverless/sam.md)、[Lambda](../serverless/lambda.md)、[デプロイ記事](../sam-lambda-cloudfront.md)
