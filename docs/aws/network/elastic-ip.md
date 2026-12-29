---
date: 2026-12-30
---

# Elastic IP：リージョン内の固定パブリック IPv4

Elastic IP は、EC2 インスタンスやネットワークインターフェイスに関連付けられる固定パブリック IPv4 アドレス。リージョン単位の公開入口を安定させたい場合に使う。[AWS: Elastic IP](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-eips.html)

```mermaid
flowchart LR
  User[利用者] --> Internet[インターネット]
  Internet --> EIP[Elastic IP]
  EIP --> EC2[リージョン内の EC2]
```

Elastic IP の割り当てだけでは外部から接続できない。[VPC](vpc.md) の Internet Gateway へのルート、Security Group や NACL の許可、受信するアプリケーションを確認する。複数リージョンに共通する固定入口が要件なら [Global Accelerator](global-accelerator.md) を比較する。[AWS: リージョン単位とグローバルの固定 IP](https://docs.aws.amazon.com/global-accelerator/latest/dg/about-accelerators.eip-accelerator.html) 図は概念図。
