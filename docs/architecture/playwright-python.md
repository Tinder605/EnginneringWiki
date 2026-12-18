---
date: 2026-12-19
learned_on: 2026-12-11
---

# Python Playwright でブラウザを操作する

12月11日の会話では、Python から Web ページを操作する Playwright の基本機能を知りたいと話した。Playwright はブラウザを開き、ページ内の要素を探し、クリック・入力・表示確認・スクリーンショット取得などを行える。

```mermaid
flowchart LR
  P[Python スクリプト] --> PW[Playwright]
  PW --> B[ブラウザ]
  B --> W[Web ページ]
  W -->|要素・表示結果| PW
```

## 基本操作

| 操作 | Python API の例 |
| --- | --- |
| ページを開く | `page.goto(url)` |
| 要素を探す | `page.get_by_role(...)`、`page.locator(...)` |
| クリック | `locator.click()` |
| 入力 | `locator.fill(text)` |
| 選択・チェック | `locator.select_option(...)`、`locator.check()` |
| 表示内容の取得 | `locator.inner_text()` |
| 画像保存 | `page.screenshot(path=...)` |

```python
from playwright.sync_api import sync_playwright

with sync_playwright() as playwright:
    browser = playwright.chromium.launch()
    page = browser.new_page()
    page.goto("https://example.com")
    print(page.get_by_role("heading", level=1).inner_text())
    page.screenshot(path="example.png")
    browser.close()
```

Playwright はブラウザ上で JavaScript が動くページも操作できる。要素は CSS セレクタだけでなく、役割やラベルでも指定できる。今後は、個人アプリの E2E テストなどで実際に試す。参考: [Playwright Python の基本操作](https://playwright.dev/python/docs/writing-tests)、[Locator](https://playwright.dev/python/docs/locators)
