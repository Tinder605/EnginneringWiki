---
date: 2026-12-20
---

> [第3章の共有ノート](https://chatgpt.com/share/6b274c60-81d4-83ee-b28a-31fd5b09fb6c)を分割した学習メモ。過去の実験や設計に関する記述は共有ノートの記録であり、この Wiki への掲載時に再実行した結果ではない。

# まとめ：誤解を一気に復習

| よくある理解 | より正確な理解 |
|---|---|
| 追記型のログは不変だからクラッシュしない | active末尾が壊れる可能性はある。旧ファイルを変更しないため回復が単純になりやすい |
| 壊れた新レコードはcompactionで削除する | 回復時に長さ・チェックサム等で検出し、安全な範囲へ回復する。compactionとは別 |
| ハッシュ索引は値全部を保持する | Bitcask型ではRAMにキー→ファイル位置、値本体はログ |
| SSTableはインデックスだけのファイル | 多くの実装では主データの整列済みファイルで、内部索引を持つ |
| LSMで索引を作る＝SSTableを別列で並び替える | 元のキー順と別のアクセス経路は別データ構造 |
| Bloom filterはcompaction専用 | 読取り時の不存在候補の除外に重要。偽陽性あり、通常は偽陰性なし |
| L1から古いL2に追記する | 一般にMemtable→L0へflushし、マージして新しいSSTableを作る |
| level容量とSSTable一個のサイズは同じ | レベル全体と個々のファイルの目標は別 |
| B-treeならページの特定は一回の物理I/O | ルート・内部・葉・場合により本体を論理参照。キャッシュで実I/Oは変わる |
| WALは差分をRAMに持つ仕組み | 永続化順序とクラッシュ回復の仕組み。ログはディスク等に永続化 |
| SSDでは各UPDATEで直ちに物理ブロック消去 | FTLがアドレス対応を変え、GCで後からまとめて消去することが一般的 |
| LSMは常にWAFが低い | flushとcompactionの再書込を含めて比較。書込速度とWAFも別 |
| B-treeは常にメモリ効率が高い | キャッシュ、キー・データ量、Memtable、Bloom、圧縮等で変わる |
| カバーリングはエンジンの固有種類 | クエリが必要とする列を索引がカバーする性質 |
| 正規化した外部キーは常に検索を速くする | 整合性とアクセス効率は別。JOIN処理と配置等で決まる |
| スノーフレークは常に大規模向けで高速 | データ量だけでなく、クエリ、階層更新、物理配置等で判断 |
| Wide-columnは分析用の列指向 | それぞれ論理モデルと物理配置の別分類 |
| 列指向は任意の列順を同時にソートできる | 複数物理コピーや別索引等が必要になる場合がある |
| MVはクエリ定義だけ保存 | 通常のVIEWと違い、計算済み結果を実体化する |
| data cubeは必ず全ての組合せを保存 | 次元・粒度で集計するモデル。計算済みの範囲は設計次第 |
| RocksDBと分散SQLを比較すれば構造の差が分かる | ネットワーク・SQL・複製等も違う。エンジン単体と製品比較を分ける |

## 元の学習ノートとの統合で明確にしたポイント

| 以前のメモ（要点） | 今回の扱い |
|---|---|
| Hash indexは一度のディスクシークで取得 | 位置は直接特定できるが、キャッシュやブロック跨ぎで物理I/O数は変わる |
| LuceneのsegmentはSSTable | 不変セグメント・mergeの考え方は似るが、内部形式・検索構造は同じではない |
| leveledとsize-tieredを階層図で説明 | 元の階層図は残し、重なり・マージの選択基準、サイズ目標が別である点を補足 |
| LSMは範囲検索に弱い、B-treeは常に安定 | LSMもソート済み範囲を走査できる。背景処理やラン重複・キャッシュ・本体参照で判断する |
| クラスタ化索引のUPDATE/DELETEは常に高コスト、MVCCに不向き | 読み書きのコストやMVCCの実装はキー変更、版管理、物理構造、エンジン次第 |
| 複数ソート、列指向でのランダム更新 | 物理ソート軸を追加するには独立した配置等が必要。差分ストア、merge、ブロックスキップを区別 |
| OLTP=スター、OLAP=スノーフレーク | スターとスノーフレークはいずれもOLAPの分析スキーマ。OLTP/OLAPは処理用途の分類 |
| スターにはJOINがない、大規模ならスノーフレークが必ず速い | ファクトとディメンションのJOINはある。非正規化・圧縮・分散・JOIN戦略などで評価 |

# 確認問題（先に自分で回答）

## 基礎・ストレージ

1. Bitcaskで同じキーk1を5回更新したとき、RAMとディスクに何が残るか。何が最新値を指すか。
2. 追記ログの末尾が電源断で壊れたとき、どうして古い値が残りやすいのか。最新の壊れたレコードを採用してよいか。
3. SSTableの実データがキー順で並ぶと、ハッシュインデックスと比べて範囲検索やマージになぜ有利か。
4. Bloom filterの2つのハッシュ位置がいずれも1の場合、何が保証されるか。一つが0ならどうか。
5. Memtable、WAL、SSTableの3つの役割をそれぞれ説明し、flush前にクラッシュした場合の回復方法を述べよ。
6. Leveled compactionでL1の目標総容量が640KiB、一ファイル目標16KiB。640KiBを超えたデータは同じファイルに追記するのか。
7. L0の重複ランが多数あり、データ不存在検索が頻繁に起きる。主にどの補助構造、背景処理、メトリクスを調べるか。
8. B+Treeでrootが80,160という境界を持つとき、id=100はどの子ページへ行くか。rootと内部ページがcache hit、葉がmiss、rowは葉にあるとしたら物理I/Oの数は何回と断定できるか。
9. B-treeで満杯の葉へ新キーを挿入すると、どの範囲のページが更新される可能性があるか。
10. DBの16KiBページ更新、OSのブロックI/O、SSD内のNAND消去を区別して説明せよ。
11. 論理書込み100GB、エンジンのWAL 100GB、flush 90GB、compaction 260GBを同じ区間で観測した。これらが別々の書込みであればWAFはいくつか。
12. B-treeのRange ReadとLSMのRange Readはどちらが速いと一律に判断できるか。2個ずつ要因を挙げよ。
13. PostgreSQLの非クラスタ化索引とInnoDBのセカンダリ索引は、行の本体までどうたどるか。
14. (user_id, created_at) INCLUDE (amount) で、user_id条件を使ってcreated_at, amountのみを返すとき、なぜ常にヒープ参照がゼロとは限らないか。
15. Luceneの転置索引とBloom filterは、何を得るための構造か。全文検索を全文章の線形走査と考えてよいか。

## 分析・データモデル

16. OLTPとOLAPをRendezの操作から一つずつ挙げ、重視する性能を答えよ。
17. スタースキーマとスノーフレークの違いを、店舗・地域・県で説明せよ。階層属性を変更する時どちらが自然か。
18. 100万行、10列、各8Bのモデルでcountryとamount相当の2列だけを集計する。理想化した行指向全走査と列指向全走査の読込バイトを算出せよ。
19. Japanビット列=11010、Cafeビット列=10011のANDの結果は？何行が該当するか。
20. country→amount順とamount→country順のうちcountryのみの絞り込みに適しやすいものは？その理由は？
21. 行指向と列指向のPoint Read性能差を、取得列数の観点から説明せよ。
22. materialized viewを更新し忘れた時、元のfactに新しいデータが入っていれば結果は常に最新になるか。
23. A地域（2件、平均2000円）、B地域（8件、平均1000円）の全体平均を計算せよ。
24. CQLのPRIMARY KEY ((event_id), joined_at, user_id)で、event_idを指定せずjoined_atだけを絞りたい。なぜSQLと同じようには効率的と限らないか。

## 検証・AWS

25. 70% READ / 30% WRITEの計測で、各DBの比較結果を公平にする設定を5つ挙げよ。
26. RocksDB JNIがPostgreSQL JDBCより高速だった場合、すぐLSMの方が優れていると結論できるか。
27. p95とp99を比較する意味は？throughputだけで評価する問題は？
28. LSMのInsertテスト直後に非常に小さいWAFが出た。追加でどんな計測が必要か。
29. SAA：S3に数年分のイベントを保管し、月に数回、必要な列を集計する。どんな形式とサービスが候補か。
30. SAA：条件付き更新や複数行の制約を活用し、既存のSQLアプリを動かしたい。データモデルと物理構造の観点でどの候補から考えるか。
31. データパーティションとB+Treeのページ、SSTableはどの層にあるか。第5章の複製はこの区別とどう関係するか。
32. 参加者募集を高速にするために索引を追加した。定員を超えないことまで保証できるか。

# 解答・解説

1. ディスクには複数の更新レコードが残り、RAMのkeydirは最新位置を指す。compaction後は不要な旧版を除ける。
2. 過去のレコードは直接上書きしていない。不完全な末尾は回復時に検出・除外する。fsyncやチェックサム等を含む設計が必要。
3. キー順で境界から連続範囲を読め、複数のソート済みランを順方向にマージできる。ハッシュ索引単体にはキー順序がない。
4. 両方1は存在する可能性のみ。いずれかが0なら正しく構築されたそのフィルタには未登録と判断できる。
5. MemtableはRAM上の更新データ、WALは永続回復ログ、SSTableは永続検索用ファイル。WALと確実に公開されたファイルから復元。
6. 通常、既存の不変ファイルへの追記ではなく、対象ファイルと下位の重なる範囲をマージし、新しいファイルに必要に応じ分割する。サイズは目標。
7. 範囲メタデータ、Bloom filter、疎な索引、block cache、L0 file count、compaction pending、not-found latency、読取りブロック数。
8. 80以上160未満の子へ。論理的にroot、内部、葉を参照する。前二者がキャッシュなら必要な葉を読めばよいが、OSキャッシュやブロック分割等もあるので物理I/Oを必ず1回とは断定しない。
9. 葉の分割、親への境界キー追加、親が満杯なら分割が伝播しルートが増えることもある。
10. DBページは論理データ管理単位、OSはファイルをブロックに対応させ、SSDはFTLで物理配置を変えて後から消去単位を回収する。
11. (100+90+260)/100 = 4.5倍。メタデータや他レイヤを含むか等の定義に注意。
12. 一律には不可。B-treeは葉の連続性、heapアクセス、キャッシュ等。LSMは対象run数、重複、圧縮、compaction状態等。
13. PostgreSQLでは索引→TID等→heap。InnoDBではセカンダリ→主キー→クラスタ化索引の行本体（索引だけでカバーする場合は別）。
14. MVCC上の可視性を確認するため、PostgreSQLは必要に応じheap fetchを行う。クエリ経路はオプティマイザが選ぶ。
15. 転置索引は単語→文書の集合。Bloomは存在候補を判定するもの。全文検索は用語辞書やポスティング等を活用する。
16. OLTPは参加申請1件、短いレイテンシ・整合性。OLAPは月別参加数集計、大量走査・並列性・帯域。
17. スターは店舗に地域・県属性を持たせ、スノーフレークは店舗→地域→県の関連表に分ける。共通階層の変更は正規化された表で一度更新しやすい。履歴の意味を確認。
18. 行全走査80,000,000B、列2本16,000,000B。実際の圧縮・ブロック・索引は別。
19. 10010。1行目と4行目の2件。
20. country→amount。countryの同一値が連続して範囲を絞りやすく、圧縮やブロックスキップにも寄与する。
21. 全属性の一行読取は行指向の局所性が有利な場合が多い。列指向は複数列の取得・再構成が必要。少数列・ソート・索引等で逆転し得る。
22. 通常のPostgreSQLのMVは別途REFRESHが必要。元の変更が自動反映されるとは限らない。
23. (2×2000 + 8×1000)/10 = 1200円。
24. event_idがないので対象パーティションを限定できない。複数ノードまたは多数パーティションの探索が必要になることがある。用途別テーブルや対応索引を検討。
25. 例：件数、payload、seed、耐久性、接続数、同時実行数、トランザクション/バッチ、キャッシュ状態、レプリカ数、計測区間。
26. できない。JNIで同一プロセス内の呼出しとJDBCの通信・SQL解析等の差、耐久設定、キャッシュ等を分離する。
27. 遅い5%・1%に近い境界を測る。平均やthroughputだけでは長い待ち時間やstallを見落とす。分位の定義と成功率も確認。
28. 未flush・compaction負債がないか、バックグラウンド処理の完了までの総書込みと継続負荷でのp99・throughputを測る。
29. S3にParquet/ORC等を保管してAthenaで必要列を絞ってクエリする方法が候補。頻度・パーティション・ファイル粒度・費用を検討。
30. RDS/AuroraのようなSQL・トランザクションに対応するDBが候補。エンジンの索引、SQL互換性、必要な整合性を確認。
31. パーティションはデータ配置・ルーティング、ページ/SSTableは担当データのノード内ストレージ構造。レプリケーションはそのデータ範囲を複数ノードで保持する設計。
32. 索引は対象探索の費用を下げる。定員の保証は条件付き更新やtransaction、同時実行制御、エラー処理に依存する。

# 学んだことを実務で説明するなら

**一言まとめ**

- 第3章の問いは「論理的なクエリを、どのI/Oへ変換するか」。
- B-treeはページに区切りと参照を持ち、対象範囲を短経路で探す。
- LSMは更新をまとめて不変の整列済みファイルへ書き、後でマージする。
- 書込み・読込み・容量にはそれぞれ増幅率があり、一つを良くすると別の費用が増えることがある。
- OLTPは頻繁な少数行処理と整合性、OLAPは大量走査と集計に向く設計を選ぶ。
- 列指向は必要な列だけを読み、同型データを圧縮・ベクトル処理する。
- DWHのスキーマは分析対象・粒度・集計軸から決める。
- 性能比較はデータサイズ、ワークロード、物理構造、キャッシュ、耐久性、計測区間、ネットワークをそろえて初めて意味がある。

**次の学習の優先順位（今回の提案）**　1. PostgreSQLでEXPLAINと索引の有無を比較。2. 既存ベンチマークをInsert/Update/Point/Rangeで揃え、WAFとp99の計測区間を改良。3. RocksDBのL0数・compaction・block cacheのメトリクスと時間を対応づける。4. 行/列指向のディスク保存ミニ実験からParquetへ進む。5. 第5章のWALと第6章のパーティションを一つの読み書きフローで説明する。

# 参照資料と検証範囲

- [オライリー・ジャパン：データ指向アプリケーションデザイン](https://www.oreilly.co.jp/books/9784873118703/) — 日本語版第1版の目次と節番号
- [Bitcask設計資料](https://riak.com/assets/bitcask-intro.pdf) — keydir、追記セグメント、マージ
- [RocksDB leveled compaction](https://github.com/facebook/rocksdb/wiki/Leveled-Compaction) ／ [Universal compaction](https://github.com/facebook/rocksdb/wiki/Universal-Compaction) ／ [Tuning guide](https://github.com/meta/rocksdb/wiki/RocksDB-Tuning-Guide)
- [RocksDB statistics](https://github.com/meta/rocksdb/blob/main/include/rocksdb/statistics.h) ／ [Compaction stats](https://github.com/facebook/rocksdb/wiki/Compaction-Stats-and-DB-Status)
- [PostgreSQL 16 page layout](https://www.postgresql.org/docs/16/storage-page-layout.html) ／ [WAL introduction](https://www.postgresql.org/docs/current/wal-intro.html) ／ [Index-only scans](https://www.postgresql.org/docs/current/indexes-index-only-scans.html) ／ [EXPLAIN](https://www.postgresql.org/docs/16/sql-explain.html)
- [InnoDB clustered and secondary indexes](https://dev.mysql.com/doc/refman/8.0/en/innodb-index-types.html) ／ [CockroachDBのPebbleとLSM](https://www.cockroachlabs.com/blog/bulk-ingestion-and-index-backfills/)
- [Cassandra storage engine](https://cassandra.apache.org/doc/latest/cassandra/architecture/storage-engine.html) ／ [compaction](https://cassandra.apache.org/doc/stable/cassandra/managing/operating/compaction/overview.html) ／ [indexing concepts](https://cassandra.apache.org/doc/latest/cassandra/developing/cql/indexing/indexing-concepts.html)
- [Bigtable tables and views](https://docs.cloud.google.com/bigtable/docs/tables-and-views) ／ [Lucene index formats（歴史的概説）](https://lucene.apache.org/core/3_5_0/fileformats.html) ／ [H-Store anti-caching](https://hstore.cs.brown.edu/documentation/deployment/anti-caching/)
- [PostgreSQL materialized views](https://www.postgresql.org/docs/16/rules-materializedviews.html) ／ [Apache Parquet concepts](https://parquet.apache.org/docs/concepts/)
- [DynamoDB core components](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.CoreComponents.html) ／ [Aurora storage](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Overview.StorageReliability.html) ／ [Redshift compression](https://docs.aws.amazon.com/redshift/latest/dg/t_Compressing_data_on_disk.html) ／ [Redshift sort keys](https://docs.aws.amazon.com/redshift/latest/dg/t_Sorting_data.html) ／ [Athena columnar storage](https://docs.aws.amazon.com/us_en/athena/latest/ug/columnar-storage.html)
- 過去の読書・実装相談（2025年11〜12月、2026年5〜7月、共有ノートで確認できた質問・要点）。ベンチマーク構成図2点は公開用 Markdown に含めていない。
- [第2章 2.1 のノート](2-1-relational-document.md) — 論理モデルとの接続。

- 追加の一次資料（ユーザー作成の学習ノート）：`section3.md` と `section3.html`。HTMLに埋め込まれた6点のSVGを抽出して対応する節へ掲載した。残る2点は参照先のファイルが得られなかったため再作図した。元のSVGと閲覧用PNGはこの Wiki の `assets/` に配置した。
- [RocksDB Rate Limiter](https://github.com/meta/rocksdb/wiki/Rate-Limiter) ／ [PostgreSQL B-tree](https://www.postgresql.org/docs/current/btree.html) ／ [CREATE INDEX](https://www.postgresql.org/docs/current/sql-createindex.html) ／ [Lucene LevenshteinAutomata](https://lucene.apache.org/core/10_5_2/core/org/apache/lucene/util/automaton/LevenshteinAutomata.html) — 学習ノートからの補足を検証する際の参照先。

本ノートは第3章の全節をカバーしつつ、理解のために例・図・考察を独自に再構成したもの。書籍本文の逐語録ではない。過去の実験設計は確認できた構成を使い、測定条件や具体的な値が確認できない箇所は再現計画または検証仮説として区別した。製品の実際の性能、Rendez本番のDDLや計画、過去のスクリーンショットの数値は未確認。実DBを起動するベンチマークは今回未実施。

## 共有ノートで報告された最小検証

Pythonで実験編のMiniLSMを実行し、更新値が優先されること、墓石で削除されたキーが全runのマージ後も復活しないこと、未登録キーが存在しないことをassertで確認した（すべて成功）。RAMのモックであり、クラッシュ耐性・実ディスクのLSM性能を実証するものではない。

固定長の4列×100,000行を実ファイルに書き、行ファイル全体とsalary列だけのファイルを読み、同じ給与合計 30,099,950,000 を得た。明示的なread量は行ファイル 1,600,000 B、列ファイル 400,000 B（4分の1）。これは論理ファイル読込バイト数であり、OSキャッシュを排除した物理I/OやDB製品の速度比較ではない。

[第3章の目次に戻る](3-overview.md)
