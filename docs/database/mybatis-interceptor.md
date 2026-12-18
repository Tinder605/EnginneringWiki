---
date: 2026-12-19
learned_on: 2026-12-11
---

# MyBatis Interceptor と異常系テスト

会話中の「Interruption」は `Interceptor` のことと考えられる。MyBatis のプラグイン機構で処理の途中に介入し、意図した例外を発生させて後続の異常系処理を確かめる、という学びだった。

```mermaid
flowchart LR
  A[アプリケーション] --> B[MyBatis]
  B --> C[Interceptor]
  C -->|通常| D[SQL 実行]
  C -->|テスト時に例外を注入| E[エラー処理を検証]
```

MyBatis が介入点として提供するのは `Executor`、`ParameterHandler`、`ResultSetHandler`、`StatementHandler` の一部メソッド。実際にどこへ介入したか、発生させた例外の型、SQL を実行したかどうかは会話からは確認できない。

**SQL インジェクションを成立させること**と、**SQL インジェクション検知時に似た例外を注入すること**は異なる。今回の内容は後者に近い可能性があるため、テストの目的と対象を確認してから具体例を追加する。参考: [MyBatis のプラグイン設定](https://mybatis.org/mybatis-3/configuration)
