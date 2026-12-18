# Takashi's Engineering Wiki

Markdown を正本として管理し、MkDocs と Material for MkDocs で閲覧用サイトを生成します。GitLab のデフォルトブランチへの push 後、GitLab CI/CD が Pages に公開します。

## ローカルで確認

Python 3.11 以上を使用します。

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
mkdocs serve
```

表示先は `http://127.0.0.1:8000/` です。公開用ビルドを確認するには `mkdocs build --strict` を実行します。

## GitLab Pages に公開

1. GitLab にこのリポジトリ用のプロジェクトを作成します。
2. GitLab のリモートを追加し、デフォルトブランチを push します。既存の `origin` は GitHub を指しているため、例えば `git remote add gitlab <GitLab のリポジトリ URL>` を使用します。
3. CI/CD の `validate` と `deploy-pages` が成功したら、GitLab の **Deploy > Pages** でサイト URL を確認します。
4. 個人専用にする場合は、プロジェクトを Private にしたうえで **Settings > General > Visibility, project features, permissions > Pages** のアクセス制御を **Only Project Members** に設定し、ログアウト状態でも閲覧できないことを確認します。設定できない場合は GitLab インスタンス管理者に Pages access control の有効化を依頼します。

GitLab Pages のアクセス制御は、リポジトリの公開範囲とは別に確認してください。URL が決まるまで `site_url` は設定していません。

## 記事を追加

- `docs/` に Markdown を追加し、`mkdocs.yml` の `nav` に追加します。
- 事実と推測を分け、出典と確認日を記録します。秘密情報、個人情報、社内限定情報を含めないでください。
- 週次メモは `docs/weekly/` に `YYYY-MM-DD.md` として作成します。
- プロジェクト記事には実装コミットまたは設計資料へのリンクを加えると、学びの根拠を追跡できます。

最初のコンテンツは [ランチ店舗アプリ](docs/projects/lunchshop.md) です。具体的な技術構成と実装上の学びは、アプリの資料を確認してから追記します。
