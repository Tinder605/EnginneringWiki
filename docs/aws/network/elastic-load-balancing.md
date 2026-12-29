---
date: 2026-12-30
---

# Elastic Load Balancing：ALB・NLB・GWLB・CLB

ELB は受信トラフィックをターゲットへ分散するサービス。選ぶ単位は通信プロトコルと振り分け条件。[AWS: ELB の種類](https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/what-is-load-balancing.html)

| 種類 | 主な扱い | 設問での判断材料 |
| --- | --- | --- |
| Application Load Balancer（ALB） | HTTP/HTTPS、URL パスやヘッダーなど | Web / API を条件別に振り分ける |
| Network Load Balancer（NLB） | TCP/UDP など、接続単位 | UDP や固定 IP が必要 |
| Gateway Load Balancer（GWLB） | 仮想ネットワークアプライアンスへの分散 | Firewall / IDS / IPS の水平拡張 |
| Classic Load Balancer（CLB） | 旧世代の L4 / L7 | 既存構成の把握 |

OSI 参照モデルで大まかに見ると ALB は L7、NLB は L4、GWLB はネットワーク経路上のアプライアンスを扱う。レイヤーの呼称だけで機能を決めず、リスナーとターゲットの対応を公式資料で確認する。[AWS: ALB](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html)、[NLB](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/introduction.html)、[GWLB](https://docs.aws.amazon.com/elasticloadbalancing/latest/gateway/introduction.html)

```mermaid
flowchart LR
  Web[HTTP / HTTPS] --> ALB[ALB] --> API[Web / API]
  Flow[TCP / UDP] --> NLB[NLB] --> Service[サービス]
  Traffic[検査対象の通信] --> GWLB[GWLB] --> FW[仮想アプライアンス]
```

**SAA 復習問題:** UDP・固定 IP の負荷分散は NLB、仮想ファイアウォール群への分散は GWLB。GWLB 自身が検査を実装するのではなく、登録した仮想アプライアンスへ通信を渡す。Firewall は許可・拒否、IDS は検知、IPS は検知・遮断という役割の違いを押さえる。GWLB とアプライアンス間には GENEVE が使われる。[AWS: GWLB](https://docs.aws.amazon.com/elasticloadbalancing/latest/gateway/introduction.html) 図は概念図。
