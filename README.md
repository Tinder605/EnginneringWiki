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

表示先は `http://127.0.0.1:8000/` です。公開用ビルドを確認するには `python scripts/update_calendar.py --check`、`python scripts/update_weekly.py --check`、`mkdocs build --strict` を実行します。

## GitHub Pages に公開

1. GitHub のリポジトリで **Settings > Pages > Build and deployment > Source** を **GitHub Actions** に設定します。
2. `main` に push します。`.github/workflows/pages.yml` がカレンダーの更新確認、`mkdocs build --strict`、Pages への公開を実行します。
3. **Actions** で成功を確認し、**Settings > Pages** に表示される URL を開きます。

GitHub Pages のサイトは、リポジトリが Private でも公開される場合があります。個人専用の閲覧制限が必要なら、公開前に Pages の可視性を確認してください。URL が決まるまで `site_url` は設定していません。

## アクセス解析

全ページの `<head>` で Google Tag Manager コンテナ `GTM-5KW8ZV5V` を読み込みます。Google Analytics 4 でアクセス数や流入元を確認するには、Tag Manager 側で GA4 の Google タグを設定・公開してください。コードの設置だけでは GA4 への計測送信は始まりません。

## 記事を追加

- `docs/` の分野・プロジェクト別フォルダに Markdown を追加し、`mkdocs.yml` の `nav` に追加します。日付別フォルダは作りません。
- 記事の先頭に学んだ日を記載します。例: `---`、`date: 2026-12-04`、`---` をそれぞれ別の行に置きます。後から記事にした場合は `created: 2026-12-19` を加え、作成日を区別します。
- 追加後に `python scripts/update_calendar.py` を実行します。トップ画面の月間カレンダーと[日付別一覧](docs/calendar.md)が分野別記事の `date` から生成されます。Weekly はカレンダーに重複掲載しません。
- 事実と推測を分け、出典と確認日を記録します。秘密情報、個人情報、社内限定情報を含めないでください。
- 金曜日にその週の学びを話し、Codex に「この週の振り返りを Wiki にまとめて」と依頼します。各技術は分野別の記事に記録します。Weekly は[テンプレート](templates/weekly.md)から `docs/weekly/YYYY-month-week-N.md` に作り、対象週を月曜〜日曜で指定します。`python scripts/update_weekly.py` が分野別記事の `date` を見てリンクを生成します。週の名前は金曜日が属する月で付けます。
- Weekly の画像は `docs/assets/weekly/` に1枚置きます。画像の内容も記事の訂正と一致するか確認します。
- プロジェクト記事には実装コミットまたは設計資料へのリンクを加えると、学びの根拠を追跡できます。

最初のコンテンツは [ランチ店舗アプリ](docs/projects/lunchshop.md) です。具体的な技術構成と実装上の学びは、アプリの資料を確認してから追記します。
