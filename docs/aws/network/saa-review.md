---
date: 2026-12-30
---

# AWS SAA：ネットワーク総復習

2026年12月30日の学習ノート。サービスの役割、使い分け、SAAの試験対策を整理する。図は**概念図**で、実際のデプロイ構成や測定結果ではない。

各サービスの詳細と図は [AWS ネットワークのサービス別一覧](index.md) から参照する。このページは横断比較と復習問題を残す。

## 1. VPCとCIDR {#vpc-cidr}
VPCはリージョン内の論理的に分離されたネットワーク。サブネットは単一AZに属する。CIDRはIPアドレス範囲を表す。

| CIDR | IPv4総数 | 通常のAWSサブネットで利用可能 |
|---|---:|---:|
| /16 | 65,536 | 65,531 |
| /24 | 256 | 251 |
| /28 | 16 | 11 |

IPv4総数は `2^(32−プレフィックス長)`。AWSは通常サブネットごとに5個を予約する。Public SubnetはInternet Gatewayへの直接ルートを持つ。Private Subnetは持たない。

## 2. ネットワーク間接続 {#network-connectivity}
| サービス | 用途 | 注意点 |
|---|---|---|
| VPC Peering | VPC同士を直接接続 | 非推移的、CIDR重複不可 |
| Transit Gateway | 多数のVPC・拠点を集約 | ハブ型、ルート管理が必要 |
| Client VPN | 個人端末から接続 | 認証・認可・経路設定が必要 |
| Site-to-Site VPN | 拠点ネットワークとAWS | 通常インターネット上のIPsec |
| Direct Connect | 専用ネットワーク接続 | 安定した帯域、標準では暗号化なし |

VPCはネットワークそのもの、VPNは暗号化された接続経路。AWS内の通信で必要なルートが設定されていれば、一般にVPNは必須ではない。Direct ConnectとVPNは併用可能。

## 3. ゲートウェイと経路制御 {#routing}
- Internet Gateway：VPCとインターネットの接続。
- Public NAT Gateway：プライベートサブネットからの外向き通信。外部からの未要求接続は受けない。
- Virtual Private Gateway：VPC側のSite-to-Site VPN等の接続口。
- Transit Gateway：複数ネットワークの中央ルーター。

ルートテーブルは転送先を決定し、Security Groupは通信の許可を決定する。Security Groupはステートフル、Network ACLはステートレス。

| 宛先例 | ターゲット | 意味 |
|---|---|---|
| 10.0.0.0/16 | local | VPC内部 |
| 0.0.0.0/0 | igw-xxx | インターネット |
| 0.0.0.0/0 | nat-xxx | NAT経由 |
| pl-xxx | vpce-xxx | S3等への経路 |
| 10.1.0.0/16 | pcx-xxx | Peering |
| 10.2.0.0/16 | tgw-xxx | Transit Gateway |

上記は別々の設定例。原則として最長プレフィックス一致で経路を選ぶ。コンソール：VPC → ルートテーブル → ルート／サブネットの関連付け。

## 4. ELBとOSI参照モデル {#load-balancing}
| 層 | 役割 | ELB |
|---|---|---|
| L7 | HTTP・URL・ヘッダー | ALB |
| L6 | データ表現・暗号化 | — |
| L5 | セッション管理 | — |
| L4 | TCP・UDP・ポート | NLB |
| L3 | IP・経路制御 | GWLB |
| L2 | MAC・Ethernet | — |
| L1 | 物理信号 | — |

ALBはURL等でWeb/APIへ振り分け。NLBは通信フロー単位で振り分け、固定IPやTCP/UDPに適する。GWLBは仮想ファイアウォール等への分散（GENEVEを使用）。CLBは旧世代のL4/L7。

仮想アプライアンスは専用機器の機能をVM上で実現するもの。Firewallは許可・拒否、IDSは検知、IPSは検知・遮断。GWLB自身は検査しない。

## 5. Elastic IPとGlobal Accelerator {#static-ip}
```mermaid
flowchart TD
 U[福岡の利用者] --> I[インターネット]
 I --> E[Elastic IP] --> EC[東京 EC2]
 I --> G[Global Accelerator 固定Anycast IP] --> B[AWSバックボーン]
 B --> T[東京 ALB/NLB/EC2]
 B --> A[米国 ALB/NLB/EC2]
```
Elastic IPはリージョン単位の固定パブリックIPv4。Global Acceleratorは世界共通の固定入口（IPv4の場合2個）から適切なリージョン・正常なエンドポイントへ転送する。リージョン内の分散はALB/NLBが担当できるが必須ではない。インターネットから公開エンドポイントにアクセスする例ではどちらもVPN不要。Elastic IPだけで外部から接続できるわけではなく、Internet Gatewayへの経路やSecurity Group等の許可も必要。

## 6. VPCエンドポイントとPrivateLink {#vpc-endpoints}
```mermaid
flowchart LR
 E[Private EC2] --> N[ENI: private IP] --> P[PrivateLink] --> S[Secrets Manager等]
 E --> R[ルートテーブル] --> G[Gateway Endpoint] --> D[S3 / DynamoDB]
```
| 比較 | Interface型 | Gateway型 |
|---|---|---|
| 接続 | ENI・Private DNS | ルートテーブル・プレフィックスリスト |
| PrivateLink | 使用 | 不使用 |
| 対応 | SQS、KMS、Secrets Manager等 | S3、DynamoDB |
| 料金 | 時間・データ処理課金 | エンドポイント追加料金なし |
| SG関連付け | 可能 | 不可 |
| オンプレミスから | 構成次第で可能 | 不可 |

どちらも利用者が明示的に作成・設定する。VPC内からS3/DynamoDBなら原則Gateway型。対応する他サービスや別VPCの特定サービスへのプライベート接続にはInterface型を検討する。S3/DynamoDBにもInterface型の選択肢がある。IAMやエンドポイントポリシー等による認可は別途必要。

## 7. Route 53のルーティング {#route53}
| ポリシー | 判断基準 |
|---|---|
| Simple | 基本的なDNS応答 |
| Weighted | 重みの比率（90:10等） |
| Latency | AWSの測定情報に基づく低遅延リージョン |
| Geolocation | DNS問い合わせ元の地理的位置 |
| Geoproximity | 地理的近接性とバイアス |
| Failover | 正常性に応じた主系・待機系 |
| Multivalue Answer | 複数の正常なレコード |
| IP-based | 問い合わせ元のIP範囲 |

WeightedはDNS応答の割合であり、HTTPリクエストの厳密な割合ではない（DNSキャッシュ等の影響）。GeolocationはEC2のリージョンそのものではなく問い合わせ元の位置に基づく。Route 53はDNS、Global Acceleratorは通信経路の最適化。

## 8. SAA復習問題
1. 10個のVPCを集中管理するには？ → Transit Gateway
2. 自宅PCから非公開管理画面にアクセスするには？ → Client VPN（認証等も必要）
3. UDP・固定IPが必要な負荷分散は？ → NLB
4. 仮想ファイアウォールを水平拡張するには？ → GWLB
5. NATなしで同一VPCからS3へ接続するには？ → Gateway Endpoint
6. Secrets Managerにプライベート接続するには？ → Interface Endpoint
7. 世界共通の固定IPで複数リージョンへ接続するには？ → Global Accelerator
8. 新バージョンへDNS応答の約10%を割り当てるには？ → Weighted Routing

## 参考資料
- [Amazon VPC](https://docs.aws.amazon.com/vpc/latest/userguide/what-is-amazon-vpc.html)
- [AWS: Gateway Endpoint の経路制御](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html)
- [Elastic Load Balancing](https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/what-is-load-balancing.html)
- [AWS PrivateLink](https://docs.aws.amazon.com/vpc/latest/privatelink/what-is-privatelink.html)
- [Global Accelerator](https://docs.aws.amazon.com/global-accelerator/latest/dg/what-is-global-accelerator.html)
- [Global Accelerator: エンドポイント](https://docs.aws.amazon.com/global-accelerator/latest/dg/about-endpoints.html)
- [Global Accelerator とリージョン単位の固定 IP の比較](https://docs.aws.amazon.com/global-accelerator/latest/dg/about-accelerators.eip-accelerator.html)
- [Route 53](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy.html)

元資料：2026年12月29日の学習ノート `aws_network_review.md` と添付のネットワーク総復習図。指定の[共有会話](https://chatgpt.com/share/6b335f74-ffe8-83ec-aa66-606aa604b47a)は本文を取得できなかったため、学習ノートの内容を正本として整理した。CloudFrontは [Edge / CloudFront](../edge/cloudfront.md) を参照。
