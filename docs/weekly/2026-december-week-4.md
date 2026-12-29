---
date: 2026-12-25
created: 2026-12-26
week_start: 2026-12-21
week_end: 2026-12-27
---

# December Week 4, 2026

対象週: 2026年12月21日〜27日（月曜〜日曜）。12月26日の[振り返り会話](https://chatgpt.com/share/6b2fd27b-a314-83ec-b236-ac15c0b50ed7)と、そこから参照された[Aurora の会話](https://chatgpt.com/share/6b2fd1e9-a544-83ec-8223-32f3ffa89a05)を整理した。分野別記事の `date` は振り返りの金曜日に合わせた。

![今週の学びの地図。構成管理、実行基盤、データベース、自動化の4領域](../assets/weekly/2026-december-week-4.svg)

## 今週の記事

<!-- weekly-links:start -->
### AWS

- [Aurora のインスタンスと共有ストレージ](../aws/aurora-architecture.md)

### AWS / Database

- [AWSデータベースサービス × DDIA 技術学習まとめ](../aws/database/saa-ddia-review.md)

### Architecture

- [Ansible で構成とデプロイを管理する](../architecture/ansible-deployment.md)
- [Docker と Podman：デーモンレスの意味](../architecture/docker-podman-daemonless.md)

### Java

- [JBoss EAP / WildFly の役割](../java/jboss-application-platform.md)

### Projects

- [公共施設予約の通知・承認フロー案](../projects/public-facility-reservation.md)
- [Redmine と SharePoint の記載突合案](../projects/redmine-sharepoint-reconciliation.md)

### Tools

- [ripgrep で文字コードを指定して検索する](../tools/ripgrep-encoding.md)
<!-- weekly-links:end -->

## 振り返り

今週は、アプリを支える実行基盤と運用のつながりを考えた。Ansible でデプロイまで扱えるか、Podman が中央の常駐デーモンなしで動く理由、JBoss がデプロイ・モジュール・データソースをどう支えるかを整理した。Aurora では Reader インスタンスと共有ストレージのコピーを別の層として捉え直した。

業務では `rg` の日本語検索と文字コードを調べ、Redmine と SharePoint の記載突合を検討した。個人開発では、LINE の Postback を使う承認フローを考えた。いずれの自動化も、共有会話から実装や本番動作は確認できていない。

振り返り会話では DDIA の学習にも触れているが、後から「DDIA 以外の内容でまとめて」と指定されたため、12月26日の振り返り内容としては含めていない。12月27日に別途学習した AWS × DDIA の総復習ノートは、学習日を基準に上のリンク一覧に掲載した。

## 次に試すこと

- 小さな Ansible Playbook で配置と再実行時の挙動を確かめる。
- Docker と Podman の起動後のプロセス構成を実機で観察する。
- Redmine・SharePoint の突合キーと、LINE 承認フローの入力検証を小さなデータで試す。

画像は今週の話題を整理した概念図で、実際の業務構成や実装済み機能を表していない。
