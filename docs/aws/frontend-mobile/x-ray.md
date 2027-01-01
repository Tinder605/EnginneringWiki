---
date: 2027-01-01
created: 2027-01-01
---

# AWS X-Ray

## 役割と利用場面

X-Rayは1つのリクエストが複数サービスを通る過程をトレースし、処理時間やエラーを調べるためのサービス。Trace IDで関連する処理を結び、計装した処理を可視化する。[AWS: X-Rayの概念](https://docs.aws.amazon.com/xray/latest/devguide/xray-concepts.html)

RENDEZのAPIが遅いときに、API処理、外部API呼び出し、DBアクセスのどこに時間がかかるかを調べる利用例が会話で挙がった。これは**説明用の例**で、実測値や実装済みのトレースではない。

```mermaid
flowchart LR
  U[Webアプリ] --> API[API: 受信処理]
  API --> Ext[外部APIへの呼び出し]
  API --> DB[DBへの呼び出し]
  API -.計装した処理を送信.-> XR[X-Ray]
```

この図は概念図。外部APIやDBの**呼び出し元での所要時間**は、対応するHTTPクライアントやDBクライアントを計装すると追跡できる。一方、相手サービス内部の処理経路やCPU使用率は、呼び出し元の計装だけでは分からない。相手側も計装し、Trace IDを伝播して観測データを連携する必要がある。[AWS: 下流サービスとトレース](https://docs.aws.amazon.com/xray/latest/devguide/xray-concepts.html)、[AWS: OpenTelemetryへの移行](https://docs.aws.amazon.com/xray/latest/devguide/xray-sdk-migration.html)

## CloudWatch・OpenTelemetryとの関係

| 名称 | ここでの役割 |
| --- | --- |
| CloudWatch | メトリクス・ログ・アラームで状態や異常を確認 |
| X-Ray | 個別リクエストの処理経路と時間を確認 |
| OpenTelemetry | アプリを計装し、トレース情報を収集・伝播・送信 |

CloudWatch Application Signalsもトレースと連携できるため、CloudWatchとX-Rayを完全に切り離して考えない。[AWS: CloudWatchとの統合](https://docs.aws.amazon.com/xray/latest/devguide/xray-services-cloudwatch.html)

**2026年2月25日からX-Ray SDKとDaemonはメンテナンスモード**。これはX-Rayサービス自体の終了ではない。新しいアプリの計装ではOpenTelemetryベースの方法を検討する。[AWS: 移行ガイド](https://docs.aws.amazon.com/xray/latest/devguide/xray-sdk-migration.html)

## 未確認事項

RENDEZや業務システムへの計装の有無、外部サービスへのTrace ID伝播、実際のボトルネックは確認していない。
