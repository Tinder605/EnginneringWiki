---
date: 2026-12-25
created: 2026-12-26
---

# Aurora のインスタンスと共有ストレージ

[AWS についての会話](https://chatgpt.com/share/6b2fd1e9-a544-83ec-8223-32f3ffa89a05)では、AZ、DB インスタンス、ストレージのコピーを区別して考えた。Reader を増やすことと、ストレージの複製を増やすことは別の操作。

| 層 | 役割 |
| --- | --- |
| Writer DB インスタンス | 書き込みを担当するコンピューティング |
| Reader DB インスタンス | 読み取りを担当し、構成によってフェイルオーバー先になる |
| クラスターボリューム | 複数の DB インスタンスが共有する分散ストレージ |

Aurora のクラスターボリュームは単一リージョンの3つの AZ に分散され、データは6つのコピーとして保持される。ストレージの複製数は DB インスタンス数とは独立している。[Aurora ストレージの公式説明](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Overview.StorageReliability.html)

```mermaid
flowchart TB
    W[Writer インスタンス] --> V[(共有クラスターボリューム)]
    R1[Reader インスタンス] --> V
    R2[Reader インスタンス] --> V
    V --> A[AZ A: ストレージコピー]
    V --> B[AZ B: ストレージコピー]
    V --> C[AZ C: ストレージコピー]
```

これは層を分けるための概念図で、Reader の必須数やコピーの物理配置を示すものではない。Reader は任意に追加でき、Reader を追加するたびにクラスターボリュームのコピーが2つ増えるわけではない。

## フェイルオーバー、PITR、Serverless v2

フェイルオーバーは Writer の障害時に書き込みを引き継ぐ仕組み。PITR は過去の時点へ復元する仕組みで、フェイルオーバーと同義ではない。復元後の別クラスタへ、その時点以降の変更を自動で取り込むと考えない。[Aurora の可用性と耐久性](https://docs.aws.amazon.com/rds/latest/auroraextendedcontent/aurora-faq-availability-and-durability.html)

Aurora Serverless v2 は DB インスタンスの容量を ACU の範囲で自動調整する。Reader の台数を増やす水平スケーリングとは区別する。0 ACU への停止可否はエンジンのバージョンや設定に依存する。[Aurora Serverless v2 の仕組み](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-serverless-v2.how-it-works.html)

## 未確認事項

- 会話中の「読み取り時にどのストレージコピーを使うか」の具体的な選択規則は確認できていない。
- 実際のワークロードでのフェイルオーバー時間、ACU の変化、PITR 後の業務データ再適用方法は未検証。
