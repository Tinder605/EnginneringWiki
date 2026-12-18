---
date: 2026-12-19
learned_on: 2026-12-04
---

# Jackson の変換コンテキストと属性

12月4日の振り返りでは、Jackson の `setAttribute` を使って、Bean 生成時のフィールド定義に関わる情報を渡したことが学びとして挙がった。

具体的にどのオブジェクトへ属性を設定し、どの拡張点で参照したのかは、共有された会話だけでは確認できない。実装を確認したら、属性の設定箇所、参照箇所、Bean の生成・変換への影響をコード例とともに追記する。

## 会話から理解した流れ

```mermaid
flowchart LR
  A[変換前の入力] --> B[Jackson の変換コンテキスト]
  C[setAttribute で渡す情報] --> B
  B --> D[カスタム変換処理]
  D --> E[Bean]
```

`setAttribute` は変換処理に付随する情報を渡すための仕組みであり、**属性を設定しただけで Bean のフィールドが自動的に定義されるわけではない**。フィールド定義とのつながりはカスタム処理側の実装を確認する必要がある。[Jackson の `DeserializationContext` API](https://fasterxml.github.io/jackson-databind/javadoc/2.14/com/fasterxml/jackson/databind/DeserializationContext.html)では、呼び出し単位の属性を扱える。

## 調べるポイント

1. 属性を設定したオブジェクトは `ObjectReader`、`DeserializationContext`、それ以外のどれか。
2. 属性を参照する処理はどこか。
3. Bean のフィールド定義を変える処理と、値を設定する処理はどう分かれているか。
