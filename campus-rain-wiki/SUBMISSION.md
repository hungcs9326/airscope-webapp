# 作業繳交稿

**標題：中原［學號］［系級］［姓名］ 校園雨後為何積水？**

**1. LLM Wiki 主題與簡介**：我選擇「校園雨後為何積水」，想讓第一次接觸水文的人看懂雨量、入滲、逕流和積水的差別。規劃時先和 AI 確認教學重心，再整理 USGS、U.S. EPA 六篇資料。Wiki 包含五張概念卡、原文位置、可以互相查找的引用，以及資料適用限制。

**2. LLM Wiki**：https://hungcs9326.github.io/airscope-webapp/campus-rain-wiki/

**3. 教學 HTML 簡報**：https://hungcs9326.github.io/airscope-webapp/campus-rain-wiki/slides.html

**4. Graph 設計**：取得原文 → 確認證據 → 寫入 Wiki → 查詢與檢查大綱 → 逐頁稿與算式檢查 → 渲染與驗收。每篇來源重複做匯入前檢查，每張簡報重複查引用。證據不足退回原文、漏概念退回查 Wiki、數值有誤只重寫該頁；同一問題最多再修兩輪。完整流程：https://hungcs9326.github.io/airscope-webapp/campus-rain-wiki/workflow.html

**5. 實際執行**：六篇來源整理成十三段可核對的摘錄、五張概念卡與八頁 HTML。實際跑檢查確認五個大綱主題皆命中 Wiki、兩個例題換算正確。用複本試跑四種錯誤，四種都被攔截，原稿重新執行通過。檢查紀錄：https://github.com/hungcs9326/airscope-webapp/blob/main/campus-rain-wiki/reports/qa-transcript.txt

**6. 反思**：本次最常回退的是來源取得。兩篇 USGS 原頁的直接請求遇到 403，改讀同一官方網址的網頁文字後才匯入。公制雨量工具的介紹與結果欄單位也不一致。我把原文定位、單位與範圍檢查移到匯入前，再於逐頁稿防止把降雨總量誤標成逕流；這樣既不會讓問題進入 Wiki，也不用因單頁錯誤重做全份簡報。

**AI 協作**：使用者決定題目，ChatGPT 協助整理 Wiki、設計簡報、實作工作流程及執行檢查。校園案例和數值均為教學示例。原始專案：https://github.com/hungcs9326/airscope-webapp/tree/main/campus-rain-wiki
