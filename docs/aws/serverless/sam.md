---
date: 2026-12-11
created: 2026-12-19
---

# AWS SAM

AWS Serverless Application Model（SAM）は、サーバーレスアプリケーションをコードで定義するためのフレームワーク。SAM テンプレートは CloudFormation を拡張したもので、`AWS::Serverless::Function` などを簡潔に記述できる。デプロイ時に CloudFormation のリソースへ変換される。[AWS 公式: SAM とは](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/what-is-sam.html)

## 何を担当するか

```mermaid
flowchart LR
  A[template.yaml] --> B[SAM CLI: build / deploy]
  B --> C[CloudFormation テンプレートへ変換]
  C --> D[CloudFormation スタック]
  D --> E[Lambda などの AWS リソース]
```

| 要素 | 役割 |
| --- | --- |
| SAM テンプレート | リソースと設定を宣言する |
| SAM CLI | ローカルでのビルド・テスト・デプロイを支援する |
| CloudFormation | 変換後の定義に従ってリソースを作成・更新する |

`sam build` はコードと依存関係からデプロイ用の成果物を準備し、`sam deploy` はそれを使ってスタックを更新する。SAM 独自のリソースと通常の CloudFormation リソースは同じテンプレートに書ける。[AWS 公式: SAM の動作](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/what-is-sam-overview.html)、[ビルド](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/serverless-building.html)、[デプロイ](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/serverless-deploying.html)

## テンプレートを読む

```yaml
Transform: AWS::Serverless-2016-10-31
Resources:
  MyFunction:
    Type: AWS::Serverless::Function
    Properties:
      Runtime: python3.12
      Handler: app.handler
      CodeUri: src/
Outputs:
  FunctionArn:
    Value: !GetAtt MyFunction.Arn
```

この例では `Transform` が SAM の変換を指定し、`Resources` が関数を宣言し、`Outputs` がスタックの出力を定義する。出力する値に応じて `!Ref` と `!GetAtt` を使い分ける。Function URL の出力例は[デプロイ記事](../sam-lambda-cloudfront.md)で扱う。

## SAA 学習で押さえる判断

- **CloudFormation との関係**: SAM は CloudFormation の代替ホスティング基盤ではなく、サーバーレス向けの簡潔な記法と開発ツールを提供する。
- **再現性**: コンソールで個別に作る代わりにテンプレートをバージョン管理し、環境差分を確認できる。
- **権限**: デプロイする人・CI の権限と、実行時に Lambda が使うロールの権限は別に設計する。
- **変更管理**: `Outputs` はデプロイ後に決まる ARN や URL を他の設定へ渡す際に使う。

関連: [Lambda](lambda.md)、[CloudFront](../edge/cloudfront.md)、[SAM・Lambda・CloudFront のデプロイ](../sam-lambda-cloudfront.md)
