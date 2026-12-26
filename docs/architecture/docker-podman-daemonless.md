---
date: 2026-12-25
created: 2026-12-26
---

# Docker と Podman：デーモンレスの意味

業務で Docker と Podman の違いに軽く触れ、「コンテナがホスト上の独立したプロセスなら、中央の常駐デーモンなしでも動くのか」を考えた。

| 観点 | Docker Engine | Podman |
| --- | --- | --- |
| 中央の管理プロセス | `dockerd` を使う | コンテナ操作に中央の常駐デーモンを必要としない |
| コンテナの実体 | Linux の隔離・資源制御を受けるプロセス | 同左 |
| 常駐プロセスが皆無か | いいえ | いいえ。`conmon` などが関与する |

Docker Engine はデーモンを介して OCI ランタイムなどを使う。[Docker の `dockerd` 文書](https://docs.docker.com/reference/cli/dockerd/)。Podman はデーモンレスのコンテナエンジンとして説明されている。[Podman の概要](https://docs.podman.io/en/stable/markdown/podman.1.html)。Podman では起動時に `conmon` が OCI ランタイムを実行し、CLI が終了してもコンテナを監視できる。[Podman の `create` 文書](https://docs.podman.io/en/stable/markdown/podman-create.1.html)

```mermaid
flowchart TB
    subgraph Docker Engine の概念図
      DCLI[Docker CLI] --> DD[dockerd]
      DD --> DR[コンテナ実行機構]
      DR --> DC[コンテナ内のプロセス]
    end
    subgraph Podman の概念図
      PCLI[Podman CLI] --> PM[conmon・OCI ランタイム]
      PM --> PC[コンテナ内のプロセス]
    end
```

図は起動・管理関係を簡略化した概念図で、厳密なプロセスツリーではない。「デーモンレス」は中央の管理デーモンが不要という意味で、常駐プロセスが一切ないという意味ではない。また、Ansible の「エージェントレス」は管理対象への専用常駐エージェントの要否を表す別の概念。

## 未確認・次に試すこと

- 業務環境で使う Docker・Podman の設定とプロセス構成は未確認。
- 両者でコンテナ起動後のプロセスを観察し、CLI 終了後の動作を確認する。
