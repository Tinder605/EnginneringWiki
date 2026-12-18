---
date: 2026-12-18
created: 2026-12-19
---

# Spring Proxy と self-invocation

self-invocation は同じオブジェクト内で `this.save()` のように別メソッドを呼ぶこと。Java の普通の呼び出しだが、Spring の **Proxy ベース AOP** で追加した処理を期待している場合には注意が必要。[Spring Framework の Proxy 解説](https://docs.spring.io/spring-framework/reference/core/aop/proxying.html)は、内部呼び出しが Advice を迂回すると説明している。

```mermaid
flowchart LR
  C[外部の呼び出し] --> P[Spring Proxy]
  P --> R[register]
  R -->|this.save| S[save]
  P -.save 用 Advice を通らない.-> S
```

```java
@Service
public class UserService {
    public void register() {
        this.save();
    }

    @Transactional
    public void save() {
        // DB 更新
    }
}
```

この例で `register()` が Proxy 経由で呼ばれても、`this.save()` は `save()` 用のトランザクション Advice を通らない。`save()` に `REQUIRES_NEW` を指定しても、その内部呼び出しでは新しいトランザクションは開始されない。外側ですでにトランザクションが動いている場合には、そのトランザクション内で DB 更新が行われ得るので、**「内部呼び出しだから常にトランザクションがない」とは言えない**。

| 呼び出し先 | Proxy を迂回したときの影響例 |
| --- | --- |
| 普通のメソッド | 通常の Java 呼び出しとして動く |
| `@Transactional` | そのメソッド固有のトランザクション設定が適用されない |
| `@Async` | その呼び出しでは非同期化されない |
| `@Cacheable` | その呼び出しではキャッシュ Advice が働かない |

**Proxy の生成**は Bean の構築時の話で、**Proxy を経由するか**は呼び出し時の話。self-invocation を使って Proxy の生成を回避することはできない。

対処は必要な境界で選ぶ。`register()` 全体を1つのトランザクションにしたいなら外側へ `@Transactional` を置く。`save()` に独立した境界や `REQUIRES_NEW` が必要なら、別 Bean に分離し、その Proxy を介して呼び出す。方式を決める前に、実際の呼び出し経路を確認する。

**未確認**: 会話で話した実務のコードで self-invocation が発生していたかどうか。上のコードと図は学習用の例。

出典: [12月第3週の共有会話](https://chatgpt.com/share/6b25623b-2a84-83ec-a618-4c97b8ff243e)。
