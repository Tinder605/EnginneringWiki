---
date: 2026-12-25
created: 2026-12-26
---

# JBoss EAP / WildFly の役割

開発環境と本番環境で JBoss を利用している。会話前から、アプリケーションのデプロイ、モジュール、データソースを管理できることは把握していた。ここではそれらの関係を一般論として整理する。現場の製品・バージョン・設定は未確認。

| 機能 | 一般的な役割 |
| --- | --- |
| Deployment | WAR / EAR などの配置と管理 |
| Module | クラスローダーと依存関係の管理 |
| Datasource | データベース接続の設定とプール |
| JNDI | データソースなどのリソースを名前で参照 |
| Transaction | アプリケーションのトランザクション処理を支援 |
| Management CLI | サーバーの構成・運用操作 |

JBoss EAP の公式資料は、モジュール式クラスロード、データソース、管理 CLI、管理ドメインなどを主要機能として説明している。[Red Hat JBoss EAP 8.0 の概要](https://docs.redhat.com/en/documentation/red_hat_jboss_enterprise_application_platform/8.0/html/introduction_to_red_hat_jboss_enterprise_application_platform/assembly_intro-eap_assembly-intro-eap)。データソースの設定方法は[公式の設定ガイド](https://docs.redhat.com/en/documentation/red_hat_jboss_enterprise_application_platform/8.0/html/configuration_guide/datasource_management)にある。

```mermaid
flowchart TB
    A[アプリケーションのデプロイ] --> J[JBoss EAP / WildFly]
    J --> M[モジュール・クラスロード]
    J --> DS[データソース・接続プール]
    J --> T[トランザクション管理]
    DS --> DB[(データベース)]
```

これは製品の機能を表す概念図であり、業務システムの構成図ではない。Ansible で JBoss の設定やデプロイ操作を自動化することも考えられるが、現場でそうしているかは未確認。

## 次に確認すること

- 使用中の製品名・バージョンと、Standalone / Domain のどちらで運用しているか。
- アプリが参照する Module、Datasource、JNDI 名の関係。公開用記事には実際の接続先や認証情報を載せない。
