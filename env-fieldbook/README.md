# 環工現場簿｜Environmental Fieldnotes

給環工初學者的短篇學習筆記。從一個量測或計算情境出發，搭配教學數值、自我檢查與原始資料來源，練習分辨數字能回答什麼、不能回答什麼。

- [公開網站](https://hungcs9326.github.io/airscope-webapp/env-fieldbook/)
- [AGENTS.md：AI 開發指引](AGENTS.md)
- [實際新增第三篇的過程](EXTENSION_LOG.md)

| 筆記 | 可以練習的事 |
|---|---|
| [高濕度下的 PM2.5 讀值](https://hungcs9326.github.io/airscope-webapp/env-fieldbook/notes/pm-humidity/) | 用濕度與對照資料判讀光學感測讀值 |
| [一場雨能接住多少水？](https://hungcs9326.github.io/airscope-webapp/env-fieldbook/notes/roof-rainfall/) | 換算單位，試算屋頂收水量 |
| [用濁度讀懂杯瓶試驗](https://hungcs9326.github.io/airscope-webapp/env-fieldbook/notes/jar-test-turbidity/) | 說明為何要對齊條件再比較用量 |

## 持續新增筆記

先讀 `AGENTS.md`，參考一篇 `content/notes/*.json`，填寫新主題的內容與來源。只需 Python 3.10 以上，不必安裝額外套件。在 `env-fieldbook/` 內執行：

```text
python scripts/build.py
python scripts/build.py --check
```

第一行會更新首頁、生成新文章；第二行會核對資料、相對路徑、頁內錨點與輸出是否可重現。直接開啟 `index.html` 可閱讀全部筆記，亦可使用 `python -m http.server 8000` 後開啟 `http://localhost:8000/`。GitHub Pages 上傳時一併提交生成的 HTML。此專案位於原儲存庫的獨立子目錄。

## 來源與協作

課程參考：[第 9 週直播「換你當老闆」](https://www.youtube.com/watch?v=P5-mW2uAH4A)、[對應投影片](https://drive.google.com/file/d/1AbrgG4TOrNCFhvKWFABzjfwV1KXXR0yB/view)、[呆一布講義專案指引](https://github.com/diveai-lab/diveai-lessons/blob/main/CLAUDE.md)。本專案採用課堂的「先給 AI 長期規則，再交辦可驗收的工作」做法，自行設計環工題材、資料格式、排版與示意圖。影片頁面未提供可取得的字幕，實作依投影片與課堂範例核對。

ChatGPT 協助撰寫規則、網站、範例與擴充測試。各篇提供 EPA 或 USGS 的原始來源；表格數字均為教學示例。
