---
date: 2026-12-29
---

# Amazon Timestream：時系列データと IoT 構成例

[演習会話](https://chatgpt.com/share/6b335f74-ffe8-83ec-aa66-606aa604b47a)の四択10、Q20 と、その後の IoT Core / Greengrass の質問。Q20 は未回答で、以下の構成は学習用の**概念案**。工場のセンサー値を時刻とともに保存し、温度変化や異常を分析するデータベースとして **Amazon Timestream for Live Analytics** が挙がった。新しい測定値を扱うメモリストアと、長期保存を担うマグネティックストアがある。[AWS: Timestream のストレージ](https://docs.aws.amazon.com/timestream/latest/developerguide/storage.html)

## Q20 の役割分担

| サービス | この設問での役割 |
| --- | --- |
| AWS IoT Core | デバイスからの接続・メッセージ受信 |
| Kinesis Data Streams または Amazon MSK | ストリームを受け渡す基盤の選択肢 |
| Amazon Managed Service for Apache Flink | ストリームの加工・集計・異常判定 |
| Amazon Timestream | 時系列の測定値や集計値を保存・照会 |
| Amazon QuickSight | 保存データを可視化する候補 |
| Amazon SageMaker AI | 故障予測モデルの学習・推論を担う候補 |

```mermaid
flowchart LR
  Sensor[工場センサー] --> Core[AWS IoT Core]
  Core --> Stream[Kinesis Data Streams<br/>または Amazon MSK]
  Stream --> Flink[Managed Service for Apache Flink<br/>加工・集計]
  Flink --> TS[(Amazon Timestream)]
  TS --> QS[QuickSight<br/>ダッシュボード]
  TS -. 学習・推論データの連携を設計 .-> SM[SageMaker AI<br/>故障予測]
```

これはサービスの役割を並べた案で、IoT Core からストリームへの接続方法、Flink から Timestream への書き込み方法、QuickSight のデータセット、SageMaker AI へのデータ供給は設問内で未指定。実装時に各統合経路と権限を確認する必要がある。

## AWS IoT Core と AWS IoT Greengrass

追加の質問では「データ取得元」より**処理する場所と役割**で区別した。IoT Core は AWS クラウド側のデバイス接続・通信管理、Greengrass は利用者が管理するエッジ端末上で動作するソフトウェア。ローカルでデータ加工、異常検知、機器制御を続けたい場合に Greengrass を検討する。デバイスが IoT Core に直接接続する構成もある。[AWS: Greengrass の仕組み](https://docs.aws.amazon.com/greengrass/v2/developerguide/how-it-works.html)

```mermaid
flowchart LR
  S[温度センサー 100台] --> G[Greengrass Core 端末<br/>ローカル集計・異常検知]
  G -->|接続中に集計データを送信| I[AWS IoT Core]
  G -->|異常時はローカル制御| M[工場の機器]
  I --> A[クラウド側の保存・分析]
```

会話では、100台が毎秒送る100件を、エッジで集計して毎秒1件にする例を用いた。これは**そのように実装した場合の例**で、Greengrass が自動的に100件を1件へ変換するわけではない。オフライン時も続ける処理と、再接続後に送るデータの保管方法は別途設計する。[AWS IoT Lens: 切断時の処理](https://docs.aws.amazon.com/wellarchitected/latest/iot-lens/failure-management.html)

SAA の問題では、接続が不安定でも低遅延でローカル制御を続けたいという条件が Greengrass の判断材料。会話内の記述式 Q20 は、SAA のサービス選定より深いデータフロー設計を問う発展問題だった。[AWS SAA-C03 試験ガイド](https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/)
