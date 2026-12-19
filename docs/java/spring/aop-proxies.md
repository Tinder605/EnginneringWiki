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

まず、開発者が書くコードを次のように置く。以降の生成クラス名とメソッド本体は**型の関係を説明するための概念コード**であり、Spring が実際に出力したソースではない。

```java
public interface UserService {
    void save();
}

@Service
public class UserServiceImpl implements UserService {
    @Override
    @Transactional
    public void save() {
        // DB 更新
    }
}
```

### JDK Dynamic Proxy の形

```java
// 概念コード: 対象クラスは継承しない
final class $Proxy123 extends java.lang.reflect.Proxy
        implements UserService {
    $Proxy123(java.lang.reflect.InvocationHandler handler) {
        super(handler);
    }

    @Override
    public void save() {
        // InvocationHandler を呼び、トランザクションの処理を経て
        // UserServiceImpl の save() に委譲する
    }
}

Object bean = context.getBean(UserService.class);
boolean asInterface = bean instanceof UserService;     // true
boolean asImplementation = bean instanceof UserServiceImpl; // false
```

`$Proxy123` の親クラスは `java.lang.reflect.Proxy`。`UserService` を**実装**するが、`UserServiceImpl` の子クラスではない。したがって、公開された Bean がこの Proxy なら `context.getBean(UserServiceImpl.class)` や実装クラス型への注入は成立しない。取得側を `UserService` 型にする必要がある。これは `getBean()` の規則が変わったためではなく、公開されるオブジェクトの Java の型が異なるため。[JDK の Proxy API](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/reflect/Proxy.html)も生成クラスの継承とインターフェース実装を説明している。

### CGLIB Proxy の形

```java
// 概念コード: 対象クラスを継承する
class UserServiceImpl$$SpringCGLIB$$0 extends UserServiceImpl {
    @Override
    public void save() {
        // Interceptor を呼び、トランザクションの処理を経て
        // 対象の save() に委譲する
    }
}

Object bean = context.getBean(UserServiceImpl.class);
boolean asImplementation = bean instanceof UserServiceImpl; // true
boolean asInterface = bean instanceof UserService;          // true
```

こちらの親クラスは `UserServiceImpl`。そのため実装クラス型でもインターフェース型でも取得できる。サブクラスでメソッドを上書きする方式なので、`final` クラスは Proxy 化できず、`final` メソッドには Advice を適用できない。[Spring の Proxy 解説](https://docs.spring.io/spring-framework/reference/core/aop/proxying.html)を参照。

```mermaid
classDiagram
  class UserService {
    <<interface>>
    +save()
  }
  class UserServiceImpl {
    +save()
  }
  class Proxy {
    <<JDK class>>
  }
  class JdkGeneratedProxy {
    +save()
  }
  class CglibGeneratedProxy {
    +save()
  }
  UserService <|.. UserServiceImpl
  Proxy <|-- JdkGeneratedProxy
  UserService <|.. JdkGeneratedProxy
  UserServiceImpl <|-- CglibGeneratedProxy
```

**インターフェース型で取得している事実だけでは、JDK Proxy の使用は断定できない。** CGLIB のサブクラスも元クラスが実装するインターフェースを持つ。会話の後半でこの点を訂正した。

Spring Framework の一般的な説明ではインターフェースがあれば JDK Proxy が選ばれ得るが、Spring Boot の自動設定は CGLIB を標準で利用し、`spring.aop.proxy-target-class=false` で JDK Proxy を選ぶ。[Spring Boot の AOP 資料](https://docs.spring.io/spring-boot/3.5/reference/features/aop.html)を参照。ほかの Proxy 設定が強制される場合もあるため、インターフェースを追加するだけで方式が必ず変わるわけではない。

## 実務のエラーから考えた仮説

会話で共有された経緯は、**コンストラクタに関係するエラーを受けてインターフェースを追加し、呼び出し側もインターフェース型へ変更した**というもの。上の型関係から、次の流れは説明可能だが、実際に起きたこととして確定はできない。

1. CGLIB が `UserServiceImpl` のサブクラスを生成する過程で問題が起きた。
2. JDK Proxy に切り替わったなら、対象クラスを継承しないため、その種類の問題を回避し得る。
3. 公開 Bean が JDK Proxy になったなら、呼び出し側を `UserServiceImpl` 型から `UserService` 型へ変更する必要がある。

通常の Java の継承では、親に引数付きコンストラクタしかない場合、子のコンストラクタは適切な `super(...)` を呼ぶ必要がある。しかし、これをそのまま Spring の CGLIB エラーの原因とはできない。現在の Spring は Proxy インスタンス化に通常 Objenesis を用い、コンストラクタの再実行を回避する。[Spring の公式説明](https://docs.spring.io/spring-framework/reference/core/aop/proxying.html)を参照。**引数なしコンストラクタがないことだけで CGLIB が必ず失敗する、とは言えない。**

**未確認**: スタックトレース、Spring / Spring Boot のバージョン、Proxy 設定、実際に生成された Bean の型、エラーが出た正確な段階と例外名。特に Spring Boot ではインターフェースを追加しただけで JDK Proxy に切り替わるとは限らないため、上の3段階は検証が必要な仮説である。

再調査できる場合は、生成された Bean の型と設定を確認する。

```java
Object bean = context.getBean("userServiceImpl");
System.out.println(bean.getClass().getName());
System.out.println(AopUtils.isJdkDynamicProxy(bean));
System.out.println(AopUtils.isCglibProxy(bean));
```

`@Transactional`、`@Async`、`@Cacheable`、独自の `@Aspect` は、対応する機能が有効なとき Proxy を用いる対象になり得る。**これらは CGLIB を必ず選ぶトリガーではない。** `@Configuration(proxyBeanMethods=true)` のクラス拡張も CGLIB を使うが、通常の AOP Proxy とは別の用途である。内部呼び出しによる Advice の迂回は[self-invocation](self-invocation.md)に記録した。

出典: [12月第3週の共有会話](https://chatgpt.com/share/6b25623b-2a84-83ec-a618-4c97b8ff243e)。
