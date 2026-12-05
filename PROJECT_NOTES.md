# 專案筆記 (PROJECT_NOTES.md)

## 專案進度
- **2026-12-05**：完成專案初始化、Padlet 資料擷取與靜態網站建置
  - 建立 `ANTIGRAVITY.md`、`README.md`、`.gitignore`、`PROJECT_NOTES.md`
  - 初始化本機 Git 與私有 GitHub 儲存庫 (`yaoshuchin/1151205-tech-center-padlet-archive`)
  - 透過 `scripts/fetch_padlets.py` 擷取 7 個看板完整結構與 146 則貼文
  - 透過 `scripts/download_assets.py` 下載並對應 53 項背景與圖片／預覽資源至 `assets/`
  - 透過 `scripts/build_site.py` 產出 `index.html` 與 7 個看板獨立頁面（`boards/*.html`），並驗證所有本機資源路徑無誤

## 待辦與下一步
1. 推送網站至 GitHub 並確認 GitHub Pages 部署狀態（若私有儲存庫受限於方案無法開啟 Pages，需與使用者確認是否改為公開儲存庫或改用其他部署方式）。

## 踩坑與備忘
- Padlet 貼文的 `attachment_link.preview_image` 有時為物件（dict）而非字串，`build_site.py` 已加入型別相容處理。
- GitHub 帳號已啟用 Email 隱私保護，專案層級設定為 `217601902+yaoshuchin@users.noreply.github.com`。
