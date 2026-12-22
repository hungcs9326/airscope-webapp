# AirScope｜空氣品質巡檢板

一個以環境工程學習情境設計的互動式單頁 Web App。輸入 PM2.5、CO₂、TVOC 與相對濕度後，可取得環境風險分數、主要影響項目與改善建議，並保存歷史紀錄、繪製趨勢圖及匯出 CSV。

## 作品連結

- 公開網站：https://hungcs9326.github.io/airscope-webapp/
- GitHub 原始碼：https://github.com/hungcs9326/airscope-webapp

## 使用方式

直接開啟 `index.html`，或使用本專案的 GitHub Pages 網址。

## 主要功能

- 四組快速測試情境。
- 即時風險判讀與具體改善建議。
- localStorage 保存最多 30 筆巡檢紀錄。
- Canvas 趨勢圖、單筆刪除與清除全部。
- UTF-8 CSV 匯出。
- 響應式介面與深色模式。

詳細設計請見 [`SPECIFICATION.md`](./SPECIFICATION.md)。

> 本工具供學習與初步巡檢，不取代標準儀器、法規判定或專業診斷。

## 儀表板授權範圍 / Dashboard license scope

根目錄的 AirScope 儀表板 [`index.html`](./index.html) 中，維護者有權授權的部分採用 [MIT 授權](./LICENSES/MIT.txt)。儀表板程式由 ChatGPT 生成，並由維護者規劃用途與測試；此授權不對第三方內容主張權利。

MIT 授權不涵蓋儲存庫的其他內容，包括 SensorLab／其他 Colab 筆記本、EPA 原文與抽取內容、向量資料壓縮檔、環工現場簿、校園雨水 Wiki 及其中的資料和素材。請分別查閱各項來源與授權。

The [MIT License](./LICENSES/MIT.txt) applies only to parts of the root dashboard [`index.html`](./index.html) that the maintainer has the right to license. The dashboard code was generated with ChatGPT. This notice does not license the rest of the repository, including the Colab notebooks, the EPA source materials and vector archive, the Fieldbook, the Campus Rain Wiki, or third-party content.
