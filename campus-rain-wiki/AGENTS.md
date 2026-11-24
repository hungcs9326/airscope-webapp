# 校園雨水路徑｜LLM Wiki 維護指引

## 讀者與目標

以「校園雨後為何積水」為問題，讓沒有水文背景的人分辨降雨總量、入滲、地表逕流和積水，並理解雨水花園的基本作用。用台灣繁體中文。案例明確標示為教學假設，不推測真實校園有積水的位置、原因或成效。

## 資料分層

- `DESIGN.md`：選題對話、需求和本次驗收標準。
- `raw/sources.json`：公開來源的書目、原文短摘、段落位置及取得方式。保留原文，不把 LLM 的轉述當原文。
- `knowledge/wiki.json`：LLM 整理的來源摘要、五篇概念卡、交叉連結。每個主張需有來源片段編號（如 `S01:B`），類別區分 `source`（原文轉述）與 `derived`（概念推導）。`limits` 寫出適用範圍。
- `wiki/`：產出的 Markdown 知識庫、查詢用 `index.json`；`reports/` 保留查詢、檢查與逐次變更。改知識先改上游，重跑 ingest 更新 Wiki；不要改生成頁。
- `knowledge/lesson.json`：大綱和逐頁稿。每張實質教學頁選擇 Wiki 主張 ID。數量案例以有單位的結構資料編寫，生成時核算。`slides.html`、`workflow.html`、`index.html` 為生成結果。

## Ingest、Query、Lint

1. 加入主題資料前，先讀需求與 Wiki 索引，查重並確認它填補哪個問題。來源只選可核對的官方文章或原始文獻；不要匯入個資或課堂機密。
2. 每筆來源先核對標題、原文短摘、縮寫、單位及適用範圍。讀不到正文改用相同官方網址的可讀版本；仍無依據就暫停該筆。若來源說法不一致，記錄差異並保留限制，不強行合併。資料至少五篇。
3. 摘要寫「能支持什麼、不能支持什麼」，並在有關的概念卡增加可追溯主張；更新索引、來源反向連結與 ingest 日誌。
4. 產簡報前只讀 `wiki/index.json` 和選中的 Wiki 條目。先確定大綱涵蓋必要概念，再以選中主張組合逐頁稿。使用 `P × A`（mm × m²）計算**落下的雨水體積（L）**；不可當成測得的逕流量、積水深度或防洪能力。引用連結要能回到 Wiki 主張與來源。
5. 檢查完稿的介紹、例題、解答、來源和手機畫面。來源或覆蓋不足退回前一關；逐頁稿錯只修該頁；渲染錯先定位排版，每個問題最多重修兩輪，仍不過記錄並停止交付該版本。

`python scripts/workflow.py ingest` 生成 Wiki → `python scripts/workflow.py query` 產出證據包 → `python scripts/workflow.py build` 執行各關並輸出 HTML → `python scripts/workflow.py check` 核對可重現。`python scripts/workflow.py probe` 驗證失敗路線。工具用 Python 標準函式庫，生成後可靜態瀏覽。

本指引只管 `campus-rain-wiki/`。維持 GitHub Pages 既有設定與其他作業；相鄰專案的規則不適用於此目錄。
