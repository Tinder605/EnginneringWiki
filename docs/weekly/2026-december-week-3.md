---
date: 2026-12-18
created: 2026-12-19
week_start: 2026-12-14
week_end: 2026-12-20
---

# December Week 3, 2026

対象週: 2026年12月14日〜20日。12月18日の[振り返り会話](https://chatgpt.com/share/6b25623b-2a84-83ec-a618-4c97b8ff243e)から整理した。

![第3週の振り返りをまとめた Weekly Commit の画像](../assets/weekly/2026-december-week-3.jpg)

## 今週の記事

<!-- weekly-links:start -->
### Architecture

- [スクリプト・Skills・MCP の役割分担](../architecture/scripts-skills-mcp.md)

### Database

- [Oracle RAC と Cache Fusion](../database/oracle-rac-cache-fusion.md)

### Database / Ddia

- [DDIA 2.1 リレーショナルモデルとドキュメントモデル](../database/ddia/2-1-relational-document.md)
- [3.1.1　ハッシュインデックス](../database/ddia/3-1-1-hash-indexes.md)
- [3.1.2　SSTableとLSMツリー](../database/ddia/3-1-2-sstable-lsm.md)
- [3.1.3　Bツリー](../database/ddia/3-1-3-btree.md)
- [3.1.4　BツリーとLSMツリーの比較](../database/ddia/3-1-4-btree-lsm-comparison.md)
- [3.1.5　その他のインデックス構造](../database/ddia/3-1-5-other-indexes.md)
- [3.2　トランザクション処理か、分析処理か？](../database/ddia/3-2-oltp-olap.md)
- [3.3　列指向ストレージ](../database/ddia/3-3-column-storage.md)
- [応用編：Cassandra、AWS、Rendezと他章への接続](../database/ddia/3-applications.md)
- [実験編：自分で第3章の仕組みを確かめる](../database/ddia/3-experiments.md)
- [DDIA 第3章 ストレージと抽出](../database/ddia/3-overview.md)
- [まとめ：誤解を一気に復習](../database/ddia/3-review.md)

### Java / Spring

- [Spring AOP と JDK / CGLIB Proxy](../java/spring/aop-proxies.md)
- [Spring Proxy と self-invocation](../java/spring/self-invocation.md)

### Tools

- [7z と ZIP の文字化け](../tools/7zip-encoding.md)
- [patch と rsync: 差分適用と状態同期](../tools/patch-rsync.md)
<!-- weekly-links:end -->

## 振り返り

今週は、普段は抽象化されている処理の内側を追った。Oracle RAC では共有 DB とインスタンスごとのキャッシュを分けて考え、Spring ではアノテーションと Proxy の実際の呼び出し経路を分けて考えた。`patch`・`rsync`・`7z` では、コマンドの結果を左右するパス、階層、文字コードを確認した。

Spring の話は会話の後半で理解が更新された。インターフェース型で取得していた事実だけでは JDK Proxy の採用は証明できない。実際のエラーの原因と Proxy 方式は、ログと設定を調べるまで仮説として扱う。また、Skills と MCP の共通化案に削減効果を見込んだが、トークン数や時間の実測はこれから行う。

DDIA のクオラム、パーティショニング、ホットスポット、Cassandra のキー設計や AWS SAA の学習も話題に上がった。これらは今週の会話では詳細な検証結果まで示されていないため、既存の学びとの接点として記録し、個別記事は内容が確認できたときに追加する。

## 理解度チェック

- RAC で共有 DB を使っていても、インスタンス間のキャッシュ調整が必要なのはなぜか。
- `patch` と `rsync` で、同じ操作を再実行したときの挙動が異なるのはなぜか。
- `rsync` で同期元の末尾に `/` を付けると、コピー対象はどう変わるか。
- ZIP のファイル名の文字化けと、内容の文字化けはどう区別するか。
- JDK Proxy を使う Bean を実装クラス型で取得しにくいのはなぜか。
- `this.save()` に `@Transactional(REQUIRES_NEW)` を付けても新規トランザクションにならないのはどの条件か。
- 共通スクリプトの導入効果を、どの指標で測るか。

## 次に試すこと

- Spring の Bean 型・Proxy 方式・設定・例外ログを確認する小さな再現例を作る。
- 共通スクリプトを数件選び、再生成と再利用のトークン数・作業時間を同じ条件で比較する。
- Cassandra の Partition Key と Clustering Column を変え、クエリの制約を確認する。

画像は共有された Weekly Commit の一枚を使用した。画像中の構成図や生成クラスの表示は学習用の概念図であり、実環境の構成や実測値は表していない。Spring Proxy の詳しい型関係と今回のエラーについては、上記の分野別記事を参照。
