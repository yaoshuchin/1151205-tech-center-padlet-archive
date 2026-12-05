# ANTIGRAVITY.md

## 專案基本資訊
- **專案名稱**：1151205 科技央團 Padlet 網站複製
- **專案用途**：將 7 個科技央團相關 Padlet 看板內容完整擷取、備份，並建置為可離線瀏覽與部署於 GitHub Pages 的整合式靜態網站（含總覽入口頁與各板面獨立頁面）。
- **工作目錄**：`c:\antigravity\1151205科技央團padelet網站複製`
- **GitHub 儲存庫**：`yaoshuchin/1151205-tech-center-padlet-archive`（私有）
- **部署目標**：GitHub Pages

## 資安與開發規範
1. **嚴禁洩漏敏感資訊**：所有程式碼、設定檔、文件、註解及 Git 提交訊息中，嚴禁出現任何通行金鑰明文、API Key、Token 或未去識別化的個人資料。
2. **門禁保護標準**（若未來需啟用內部資源門禁保護）：統一使用「通行金鑰」、「存取金鑰」、「內部資源門禁保護」、「通行驗證」等專業術語，並強制採用原生 Web Crypto API（SHA-256 雜湊或 PBKDF2 + AES-256-GCM 密文封裝），原始碼零明文儲存。
3. **靜態資源在地化**：擷取 Padlet 貼文中的圖片、文件、縮圖等媒體資源時，應盡可能下載至本機 `assets/` 目錄並修正引用路徑，避免外部 CDN 連結失效。
4. **Git 操作規範**：每次提交前確認 `git status` 與 `git diff`，僅 stage 相關檔案，不隨意使用 `git add .` 提交暫存檔或敏感資料。

## 目標 Padlet 清單
1. `https://padlet.com/kanner/padlet-ryhcutriq0m97ixw`
2. `https://padlet.com/kanner/0822-1xde7im6h15ajpr6`
3. `https://padlet.com/kanner/check-out-ai-fsjub004vd3cx4wq`
4. `https://padlet.com/kanner/ai-chatgptxcanva-1a41wh75i53rg7zf`
5. `https://padlet.com/kanner/padlet-eiid08acr0x70qyq`
6. `https://padlet.com/kanner/gai-scratch-bdwnafv27k1iwnn5`
7. `https://padlet.com/kanner/padlet-ecypfsr0ig7foo1q`
