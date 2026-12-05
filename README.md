# 1151205 科技央團 Padlet 網站複製

本專案旨在將科技央團指定的 7 個 Padlet 看板內容進行完整擷取與典藏，並建置為整合式純前端靜態網站（包含總覽導覽入口頁與各看板獨立展示頁），支援本機瀏覽與 GitHub Pages 部署。

## 目標看板清單
1. https://padlet.com/kanner/padlet-ryhcutriq0m97ixw
2. https://padlet.com/kanner/0822-1xde7im6h15ajpr6
3. https://padlet.com/kanner/check-out-ai-fsjub004vd3cx4wq
4. https://padlet.com/kanner/ai-chatgptxcanva-1a41wh75i53rg7zf
5. https://padlet.com/kanner/padlet-eiid08acr0x70qyq
6. https://padlet.com/kanner/gai-scratch-bdwnafv27k1iwnn5
7. https://padlet.com/kanner/padlet-ecypfsr0ig7foo1q

## 預計目錄結構
- `index.html`：總覽入口與 7 個看板導覽頁
- `boards/`：各看板獨立靜態頁面或資料檢視頁
- `data/`：擷取自 Padlet 的結構化 JSON 資料
- `assets/`：在地化備份之圖片、附件與靜態資源
- `scripts/`：資料擷取與靜態網站建置腳本
