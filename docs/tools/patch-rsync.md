---
date: 2026-12-18
created: 2026-12-19
---

# patch と rsync: 差分適用と状態同期

同じファイル群を更新する場合でも、`patch` は**差分に記録された変更操作**を適用し、`rsync` は**同期元と同期先の状態**を比較する。12月18日の会話では、再実行時の挙動とパスの起点を重点的に確認した。

```mermaid
flowchart LR
  O[変更前] -->|diff| P[差分ファイル]
  P -->|patch| T[適用先]
  S[同期元] -->|rsync で比較・転送| D[同期先]
```

| 観点 | patch | rsync |
| --- | --- | --- |
| 入力 | ファイル間の差分 | 同期元のファイル群 |
| 主な用途 | 変更の配布・適用 | 配布・バックアップ・同期 |
| 再実行 | 同じ差分を再適用すると失敗・逆適用の確認などが起こり得る | 同じ条件なら転送対象が減り、状態の収束を目指せる |
| パスの注意 | `-pN` で差分中のパスの先頭を除去 | 同期元末尾の `/` でコピー対象が変わる |

## patch の確認手順

```bash
diff -ru old/ new/ > update.patch
# 差分に old/foo と new/foo が含まれる場合、適用先のルートで:
patch --dry-run -p1 < update.patch
patch -p1 < update.patch
```

`-p1` は差分中のパスから先頭の1階層を除く。差分の作り方と適用先の作業ディレクトリによって適切な値は変わる。適用前に差分のヘッダーと `--dry-run` の結果を確認する。[GNU Diffutils の patch 解説](https://www.gnu.org/software/diffutils/manual/diffutils.pdf#page=58)を参照。

## rsync の確認手順

```bash
rsync -av --dry-run --itemize-changes src/ dest/
rsync -av src/ dest/
# 削除を含めたい場合だけ、事前に対象を確認する
rsync -av --delete --dry-run --itemize-changes src/ dest/
```

同期先 `dest/` が存在する場合、`src/` は中身を、`src` はディレクトリ自体をコピーする。`--delete` は同期先にしかないファイルを削除し得るため、対象範囲と dry run を確認する。[rsync の公式 manpage](https://download.samba.org/pub/rsync/rsync.html)に、末尾のスラッシュ、`--delete`、`--itemize-changes` の詳細がある。

`--itemize-changes` の11文字は `YXcstpoguax` という並びで、先頭2文字が操作とファイル種別、残りが属性の変化を表す。例の `>f+++++++++` は新しい通常ファイルの受信、`*deleting` は削除を示す。表示方向の `>` / `<` は送受信側の視点に依存するため、コマンドを実行する場所と合わせて読む。

通常の事前比較ではサイズと更新時刻を使う。`--checksum` を使えば内容のチェックサムで事前比較できるが、全ファイルを読むコストがある。転送後の整合性検証用チェックサムとは役割が違う。リモート転送では差分転送アルゴリズムを利用できる一方、ローカルコピーでは通常 whole-file が選択される。[rsync manpage](https://download.samba.org/pub/rsync/rsync.html)で条件を確認する。

**未確認**: 実務で使用した具体的なディレクトリ、ファイル、実行結果。上のコマンドは学習用の例。

出典: [12月第3週の共有会話](https://chatgpt.com/share/6b25623b-2a84-83ec-a618-4c97b8ff243e)。
