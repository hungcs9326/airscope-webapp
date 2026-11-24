# 校園雨水路徑：校園雨後為何積水？

[公開 LLM Wiki](https://hungcs9326.github.io/airscope-webapp/campus-rain-wiki/) · [8 頁教學 HTML 簡報](https://hungcs9326.github.io/airscope-webapp/campus-rain-wiki/slides.html) · [流程與反思](https://hungcs9326.github.io/airscope-webapp/campus-rain-wiki/workflow.html)

這是用來理解校園雨後積水的入門教材。先辨認一場雨落了多少水，再看地面如何分配入滲、逕流和暫時積水，最後認識雨水花園並做一道自我檢查。例題為教學假設，未使用校園實測資料。

- [選題討論與需求](DESIGN.md)
- [LLM Wiki 維護指引](AGENTS.md)
- [原始摘錄](raw/sources.json) → [Markdown Wiki 索引](wiki/index.md) → [簡報逐頁稿](knowledge/lesson.json)
- [Graph、實際執行結果與反思](WORKFLOW.md)
- [可複製的作業繳交文字](SUBMISSION.md)

用 `python scripts/workflow.py build` 建置，再用 `python scripts/workflow.py check` 驗證。生成後用瀏覽器開啟 `index.html` 或 `slides.html`。操作與回歸試跑見 [工作流程](WORKFLOW.md)。

選題由使用者決定，ChatGPT 協助整理 Wiki、撰寫教學內容、實作檢查程式和查核來源。參考課程投影片與 Karpathy 的 LLM Wiki 構想，教學內容另依六篇官方資料整理，未使用流量模型跑出校園淹水結果。
