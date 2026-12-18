---
date: 2026-12-11
created: 2026-12-19
week_start: 2026-12-07
week_end: 2026-12-13
---

# December Week 2, 2026

2026年12月7日〜13日の学び。12月11日の振り返り会話から整理した。

![December Week 2 の振り返り画像](../assets/weekly/2026-december-week-2.png)

## 今週の記事

<!-- weekly-links:start -->
### AWS

- [SAM・Lambda・CloudFront のデプロイ](../aws/sam-lambda-cloudfront.md)

### AWS / Edge

- [Amazon CloudFront](../aws/edge/cloudfront.md)

### AWS / Serverless

- [AWS Lambda](../aws/serverless/lambda.md)
- [AWS SAM](../aws/serverless/sam.md)

### Architecture

- [MCP のツール連携](../architecture/mcp-tools.md)
- [Python Playwright でブラウザを操作する](../architecture/playwright-python.md)
- [ワークスペースを分けたバッチ検証](../architecture/sandbox-batch-testing.md)

### Database

- [MyBatis Interceptor と異常系テスト](../database/mybatis-interceptor.md)
<!-- weekly-links:end -->

## 振り返り

第1週は Java のデータ表現と性能を中心に学んだ。第2週は、AWS へのデプロイ、ブラウザ操作、MCP、SQL 処理への介入、実行環境の分離へ関心が広がった。個々の仕組みを知るだけでなく、アプリケーションを動かし、外部機能とつなぎ、結果を検証する流れを考えた週だった。

会話では、SAM の `Outputs` から Lambda URL を得る方法について `Ref` と `GetAtt` を区別した。また、バッチの専用ワークスペースは作業領域の分離であり、外部へのアクセスを遮断するサンドボックスと同一ではない点も確認した。

## 次に試すこと

- Playwright でページ遷移、入力、結果の確認を行う。
- 読み取り専用のツールを1つ持つ MCP サーバーを試作する。
- バッチ検証でログに加えて終了コードとタイムアウトも確認する。

画像は共有会話で選ばれた版を使用した。画像中の構成とコードは学習用の概念であり、実アプリの構成を確認したものではない。
