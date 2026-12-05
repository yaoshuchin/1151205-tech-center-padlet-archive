# 專案筆記 (PROJECT_NOTES.md)

## 專案進度
- **2026-12-05 ~ 2026-12-06**：完成專案初始化、Padlet 典藏網站建置與 GitHub Pages 公開發布
  - 建立 `ANTIGRAVITY.md`、`README.md`、`.gitignore`、`PROJECT_NOTES.md`
  - 透過 `scripts/fetch_padlets.py` 擷取 7 個看板完整結構與 146 則貼文
  - 透過 `scripts/download_assets.py` 下載並對應 53 項背景與圖片／預覽資源至 `assets/`
  - 透過 `scripts/build_site.py` 產出 `index.html` 與 7 個看板獨立頁面（`boards/*.html`）
  - 新增 `assets/gate.js` 實作 Web Crypto API（加鹽 SHA-256 雜湊）內部資源門禁保護，原始碼零明文儲存
  - 將儲存庫 `yaoshuchin/1151205-tech-center-padlet-archive` 設為公開並啟用 GitHub Pages：
    `https://yaoshuchin.github.io/1151205-tech-center-padlet-archive/`

## 待辦與下一步
- 本階段目標已全部完成；若未來原 Padlet 看板有新增貼文，可重新執行 `fetch_padlets.py`、`download_assets.py` 與 `build_site.py` 後推送更新。

## 踩坑與備忘
- Padlet 貼文的 `attachment_link.preview_image` 有時為物件（dict）而非字串，`build_site.py` 已加入型別相容處理。
- GitHub 免費方案僅支援公開儲存庫啟用 GitHub Pages，因此搭配前端 Web Crypto 門禁保護機制。
- GitHub 帳號已啟用 Email 隱私保護，專案層級設定為 `217601902+yaoshuchin@users.noreply.github.com`。
