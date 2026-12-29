---
date: 2026-12-29
---

# Amazon QLDB：ジャーナルと LSM ツリーの違い

[演習会話](https://chatgpt.com/share/6b335f74-ffe8-83ec-aa66-606aa604b47a)の Q17 は未回答。QLDB の追記型ジャーナルと、LSM ツリーの SSTable は、追記的な書き込みという共通点があっても目的が異なる。

| 対象 | 主な目的 | 過去データの扱い |
| --- | --- | --- |
| QLDB のジャーナル | 変更履歴を追跡・検証する | 履歴を残して検証できるようにする |
| LSM ツリーの SSTable | 書き込みを効率よく永続化し、検索する | compaction でファイルを統合し、古い版や削除印を整理できる |

[AWS: QLDB のジャーナル](https://docs.aws.amazon.com/ja_jp/qldb/latest/developerguide/qldb-dg.pdf#page=17)は変更の履歴を検証するための記録であり、SSTable は検索用ストレージファイルである。

```mermaid
flowchart LR
  subgraph Q[台帳の概念]
    Q1[変更1] --> Q2[変更2] --> Q3[変更3]
  end
  subgraph L[LSM ストレージの概念]
    M[メモリ上の更新] --> S1[SSTable 1]
    M --> S2[SSTable 2]
    S1 --> C[Compaction]
    S2 --> C
    C --> S3[統合後の SSTable]
  end
```

**現在の扱い:** Amazon QLDB は **2025年7月31日にサポート終了**している。この記事は過去のサービスに関する学習記録であり、新規採用候補として扱わない。[AWS: 終了したサービス一覧](https://docs.aws.amazon.com/general/latest/gr/full_shutdown_services.html) LSM ツリー側は Wiki の [SSTable と LSM ツリー](../../database/ddia/3-1-2-sstable-lsm.md)も参照。
