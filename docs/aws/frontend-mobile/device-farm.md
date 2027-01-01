---
date: 2027-01-01
created: 2027-01-01
---

# AWS Device Farm

## 役割と利用場面

Device FarmはAWSが提供する端末で、Android、iOS、Webアプリをテストするサービス。実機のリモート操作や、Appiumを使った自動テストに対応する。[AWS: Device Farm概要](https://docs.aws.amazon.com/devicefarm/latest/developerguide/welcome.html)、[Appiumテスト](https://docs.aws.amazon.com/devicefarm/latest/developerguide/appium-endpoint.html)

RENDEZなら、地図表示、位置情報の権限、ログイン、画面幅、参加申請などをiPhone・Androidで確認する用途が考えられる。いずれも**テスト候補**で、実際のテスト実施結果ではない。

## Playwrightとの関係

Playwrightはブラウザを操作して期待結果を検証する。例えばログイン画面を開き、入力し、ボタンを押し、遷移先を検証する。単に操作を自動化するだけでなく、`expect`による結果の確認がE2Eテストの要点。[Playwright: テストの作成](https://playwright.dev/docs/writing-tests)

| 観点 | Playwright | Device Farm |
| --- | --- | --- |
| 主な役割 | Webブラウザ操作とアサーション | モバイル端末のテスト環境 |
| モバイル表示 | 画面サイズ・タッチ等をエミュレート | AWS上の実機で確認可能 |
| ネイティブアプリ | 通常の対象ではない | テスト対象 |
| 自動化 | Playwrightのテストコード | Appiumなどを利用 |

Playwrightのモバイルエミュレーションは、ビューポート、ユーザーエージェント、タッチ操作などのブラウザ条件を再現する。**実際のiPhoneやAndroid端末を使うわけではない**。また、PlaywrightのコードをそのままDevice Farmのモバイル実機テストに投入できるとは限らない。[Playwright: エミュレーション](https://playwright.dev/docs/emulation)、[AWS: Appiumテスト](https://docs.aws.amazon.com/devicefarm/latest/developerguide/appium-endpoint.html)

## 検討した順序

会話では、まずPlaywrightで主要なWeb画面の操作を検証し、リリース前に必要な端末についてDevice Farmで確認する順序を検討した。どの画面をE2Eテストするか、Device Farmを利用するかは未決定。
