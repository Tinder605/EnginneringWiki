---
date: 2026-12-18
created: 2026-12-19
---

# Spring AOP と JDK / CGLIB Proxy

12月18日の会話では、`@Transactional` を入口に、AOP と Proxy の関係を掘り下げた。AOP はトランザクション、キャッシュ、非同期処理のような横断的処理を分離する考え方。Spring AOP は通常、対象 Bean の前に Proxy を置き、メソッド呼び出しに処理を差し込む。[Spring Framework の Proxy 解説](https://docs.spring.io/spring-framework/reference/core/aop/proxying.html)を参照。

```mermaid
flowchart LR
  C[呼び出し元] --> P[Proxy]
  P -->|Advice: トランザクション開始など| T[対象 Bean]
  T --> P
  P -->|Advice: 完了処理| C
```

| 用語 | 意味 |
| --- | --- |
| Aspect | 横断的処理をまとめたもの |
| Advice | 実際に差し込む処理 |
| Pointcut | 対象メソッドを選ぶ条件 |
| Join Point | 処理を差し込める箇所。Spring AOP では主にメソッド実行 |
| Target | 本来の処理を持つ Bean |

## 2種類の Proxy

| 観点 | JDK Dynamic Proxy | CGLIB Proxy |
| --- | --- | --- |
| 生成方法 | インターフェースを実装 | 対象クラスを継承 |
| 呼び出し元へ公開する型 | 対象インターフェース | 対象クラスのサブクラス |
| 実装クラス型での取得 | 通常できない | 型としては可能 |
| 主な制約 | Proxy で公開したいメソッドはインターフェース経由で呼ぶ | `final` クラスや `final` メソッドに制約がある |

```java
public interface UserService { void save(); }

// JDK Proxy を使う構成では、取得側もインターフェース型にする
UserService service = context.getBean(UserService.class);
```

JDK Proxy は `UserServiceImpl` のサブクラスではないため、`context.getBean(UserServiceImpl.class)` で取得する設計には合わない。一方、**インターフェース型で取得している事実だけでは、JDK Proxy の使用は断定できない**。CGLIB のサブクラスも元クラスが実装するインターフェースを持つ。会話の後半でこの点を訂正した。

Spring Framework の一般的な説明ではインターフェースがあれば JDK Proxy が選ばれ得るが、Spring Boot の自動設定は CGLIB を標準で利用し、`spring.aop.proxy-target-class=false` で JDK Proxy を選ぶ。[Spring Boot の AOP 資料](https://docs.spring.io/spring-boot/3.5/reference/features/aop.html)を参照。ほかの Proxy 設定が強制される場合もあるため、インターフェースを追加するだけで方式が必ず変わるわけではない。

## 実務のエラーから考えた仮説

会話には、CGLIB のコンストラクタに関する問題があり、インターフェース追加と取得側の型変更で解決した、という記憶がある。ただし、**スタックトレース・Spring のバージョン・設定・生成された Bean の型は未確認**。ゆえに根本原因も Proxy 方式の変更も推定にとどめる。現在の Spring は CGLIB Proxy のインスタンス化に通常 Objenesis を使うため、「引数なしコンストラクタがないと必ず失敗する」という説明は誤り。[Spring の公式説明](https://docs.spring.io/spring-framework/reference/core/aop/proxying.html)を参照。

再調査できる場合は、生成された Bean の型と設定を確認する。

```java
Object bean = context.getBean("userServiceImpl");
System.out.println(bean.getClass().getName());
System.out.println(AopUtils.isJdkDynamicProxy(bean));
System.out.println(AopUtils.isCglibProxy(bean));
```

`@Transactional`、`@Async`、`@Cacheable`、独自の `@Aspect` は、対応する機能が有効なとき Proxy を用いる対象になり得る。**これらは CGLIB を必ず選ぶトリガーではない。** `@Configuration(proxyBeanMethods=true)` のクラス拡張も CGLIB を使うが、通常の AOP Proxy とは別の用途である。内部呼び出しによる Advice の迂回は[self-invocation](self-invocation.md)に記録した。

出典: [12月第3週の共有会話](https://chatgpt.com/share/6b25623b-2a84-83ec-a618-4c97b8ff243e)。
