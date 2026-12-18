---
date: 2026-12-04
created: 2026-12-19
week_start: 2026-11-30
week_end: 2026-12-06
---

# December Week 1, 2026

2026年11月30日〜12月6日の学び。内容は12月4日の振り返り会話をもとに整理した。

![December Week 1 の振り返り画像](../assets/weekly/2026-december-week-1.png)

## 今週の記事

<!-- weekly-links:start -->
### Java / Jackson

- [Jackson の変換コンテキストと属性](../java/jackson/context-attributes.md)

### Java / Native

- [JNI とネイティブメモリ](../java/native/jni-memory.md)

### Java / Performance

- [2ビットの状態管理と性能](../java/performance/packed-status.md)
- [少数の固定データに対する探索](../java/performance/primitive-search.md)

### Java / Text

- [Unicode と MS932 の変換](../java/text/unicode-ms932.md)
<!-- weekly-links:end -->

## 振り返り

この週は、Java の性能、ネイティブメモリ、文字表現を実務の中で考えた。状態を `int` に詰めればメモリを節約できる一方、今回の実装では `byte` のほうが速かった。設計の良し悪しは、実際の使用条件で測って判断する必要がある。

タスク量と残業で疲労が重なり、着手が遅くなる日もあった。退勤時刻と優先順位を早めに決め、勉強や運動の時間を確保したい。レビューで得た気づきを、自分でも再現して設計意図を説明できるようにする。

## 次に試すこと

- `byte` とビット詰めの比較条件・計測値を残す。
- Unicode と MS932 の変換例を小さなコードで再現する。
- レビューで学んだ実装を、元のコードを見ずに再現してみる。

具体的な業務コードと計測値は未確認。画像は共有会話の修正版を使用した。
