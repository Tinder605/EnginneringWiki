---
date: 2026-12-11
created: 2026-12-19
---

# SAM・Lambda・CloudFront のデプロイ

12月11日の振り返りでは、SAM によるデプロイ、Lambda と CloudFront の組み合わせ、`template.yaml` の `Outputs` でデプロイ後の値を取り出すことが話題になった。実際のテンプレートは未共有のため、構成図は学んだ要素の**概念図**である。

各サービスの基本から読みたい場合は [SAM](serverless/sam.md)、[Lambda](serverless/lambda.md)、[CloudFront](edge/cloudfront.md) を参照する。

```mermaid
flowchart LR
  U[ブラウザ] --> CF[CloudFront]
  CF --> S3[静的ファイルの配信元]
  CF --> URL[Lambda Function URL]
  URL --> L[Lambda]
  SAM[SAM template.yaml] -. 定義・デプロイ .-> CF
  SAM -. 定義・デプロイ .-> L
  SAM -. Outputs .-> O[デプロイ後の URL など]
```

## `Outputs` と `Ref` / `GetAtt`

`Outputs` はスタックから値を取り出す場所。`!Ref` が返す値はリソース種別で異なる。Lambda 関数に `!Ref` を使っても Function URL は得られない。URL リソースの `FunctionUrl` 属性を `!GetAtt` で参照する。

```yaml
Transform: AWS::Serverless-2016-10-31
Resources:
  MyFunction:
    Type: AWS::Serverless::Function
    Properties:
      Runtime: python3.12
      Handler: app.handler
      CodeUri: src/
      FunctionUrlConfig:
        AuthType: AWS_IAM
Outputs:
  LambdaUrl:
    Value: !GetAtt MyFunctionUrl.FunctionUrl
```

これは**説明用の最小例**で、実アプリの設定ではない。SAM は `FunctionUrlConfig` から `<FunctionLogicalId>Url` という論理 ID の `AWS::Lambda::Url` を生成し、その `FunctionUrl` 属性が URL を返す。実際に CloudFront から呼び出すには、オリジン設定や認証方式を別途設計する必要がある。

CloudFront から `AWS_IAM` の Function URL をオリジンとして呼び出す構成には、Lambda URL 向けの OAC とリソースポリシーが必要になる。[AWS 公式: Lambda URL オリジンの制限](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-lambda.html)

参考: [SAM が生成するリソース](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/sam-specification-generated-resources-function.html)、[AWS::Lambda::Url の戻り値](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lambda-url.html)
