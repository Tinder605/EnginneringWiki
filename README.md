# Takashi's Engineering Wiki

Markdown を正本として管理し、MkDocs と Material for MkDocs で閲覧用サイトを生成します。`main` への push 後、GitHub Actions が GitHub Pages に公開します。Pull Request ではビルドだけを検証します。

## ローカルで確認

Python 3.11 以上を使用します。

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
mkdocs serve
```

表示先は `http://127.0.0.1:8000/` です。公開用ビルドを確認するには `mkdocs build --strict` を実行します。

## GitHub Pages に公開

1. GitHub のリポジトリで **Settings > Pages > Build and deployment > Source** を **GitHub Actions** に設定します。
2. `main` に push します。`.github/workflows/pages.yml` が依存関係のインストール、`mkdocs build --strict`、Pages への公開を実行します。
3. **Actions** で成功を確認し、**Settings > Pages** に表示される URL を開きます。

GitHub Pages のサイトは、リポジトリが Private でも公開される場合があります。個人専用の閲覧制限が必要なら、公開前に Pages の可視性を確認してください。URL が決まるまで `site_url` は設定していません。

## 記事を追加

- `docs/` に Markdown を追加し、`mkdocs.yml` の `nav` に追加します。
- 事実と推測を分け、出典と確認日を記録します。秘密情報、個人情報、社内限定情報を含めないでください。
- 週次メモは `docs/weekly/` に `YYYY-MM-DD.md` として作成します。
- プロジェクト記事には実装コミットまたは設計資料へのリンクを加えると、学びの根拠を追跡できます。

最初のコンテンツは [ランチ店舗アプリ](docs/projects/lunchshop.md) です。具体的な技術構成と実装上の学びは、アプリの資料を確認してから追記します。
