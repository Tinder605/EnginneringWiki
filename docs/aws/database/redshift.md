---
date: 2026-12-30
---

# Amazon Redshift Spectrum：S3 上の Parquet を分析する

[演習会話](https://chatgpt.com/share/6b335f74-ffe8-83ec-aa66-606aa604b47a)の四択9、Q19。四択では「S3 のデータを Redshift に全量コピーせず、内部テーブルと JOIN する」機能として **Redshift Spectrum** を選べた。一方、1 TB の Parquet から12月・福岡県のアクセス件数を求める内部処理の説明は2/10点で、最優先の復習対象。

## なぜ全量をメモリに載せずに済むのか

SQL の実行計画に従い、外部テーブルが参照する S3 上のファイルを Spectrum 側で分散処理する。**月のパーティションが定義され、SQL の条件に使われている場合**、12月以外を読み飛ばせる。Parquet は列指向なので、件数の集計に不要な列を読み取らずに済む。適用可能なフィルターや集計を Spectrum 側へプッシュダウンし、Redshift 側への転送量を減らす。県がパーティション列でなければ、その条件だけでファイル全体を除外できるとは限らない。[AWS: Spectrum のベストプラクティス](https://docs.aws.amazon.com/prescriptive-guidance/latest/query-best-practices-redshift/best-practices-redshift-spectrum.html)

```mermaid
flowchart LR
  Q[SQL: 12月・福岡県の件数] --> Plan[実行計画]
  Plan --> Prune[12月のパーティションを選ぶ<br/>定義されている場合]
  Prune --> Scan[S3 の Parquet<br/>必要列を読み取る]
  Scan --> Push[可能な条件・集計を<br/>Spectrum 側へプッシュダウン]
  Push --> Parallel[複数の処理単位で並列実行]
  Parallel --> Result[Redshift へ少量の結果を返す]
```

| 観点 | 役割 | 成立条件・注意 |
| --- | --- | --- |
| 実行計画 | 処理の配置と順序を決める | 実際の計画は `EXPLAIN` 等で確認 |
| パーティションプルーニング | 対象外のファイルを避ける | 条件に合うパーティション設計が必要 |
| 列指向 | 必要な列だけ読み取る | Parquet / ORC 等の列指向形式で効果を得る |
| プッシュダウン | 条件・一部の集計をデータ側で処理 | すべての演算が対象ではない |
| 並列処理 | 分担して読み取り・集計 | 1 TB を単一マシンのメモリに載せる前提は不要 |

**回答の修正点:** 「S3 を外部テーブルとして参照できる」は機能の説明として正しいが、読み取り量と転送量を減らせる理由を示していなかった。会話の図は、月別パーティションとプッシュダウン可能な演算がある場合の**概念図**であり、実測性能ではない。
