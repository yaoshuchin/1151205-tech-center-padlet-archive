import glob
import html as html_mod
import json
import os
import re
from urllib.parse import urlparse

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg"}
VIDEO_EXTS = {".mp4", ".webm", ".mov"}
AUDIO_EXTS = {".mp3", ".wav", ".m4a", ".ogg"}

POST_COLORS = {
    "white": ("#ffffff", "#e2e8f0"),
    "red": ("#fff1f2", "#fda4af"),
    "orange": ("#fff7ed", "#fdba74"),
    "yellow": ("#fefce8", "#fde047"),
    "green": ("#f0fdf4", "#86efac"),
    "blue": ("#eff6ff", "#93c5fd"),
    "purple": ("#faf5ff", "#d8b4fe"),
}


def strip_html(s: str) -> str:
    if not s:
        return ""
    text = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    return html_mod.unescape(re.sub(r"\s+", " ", text)).strip()


def sanitize_body_html(s: str) -> str:
    if not s:
        return ""
    # Remove script/style tags just in case, keep safe formatting
    s = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", s, flags=re.I | re.S)
    # Replace excessive &nbsp; runs
    s = re.sub(r"(&nbsp;\s*){4,}", " ______ ", s)
    return s.strip()


def detect_kind(local_att: str | None, att_url: str | None, al: dict | None) -> str:
    target = local_att or att_url or ""
    ext = os.path.splitext(urlparse(target).path)[1].lower()
    if ext in IMAGE_EXTS:
        return "image"
    if ext in VIDEO_EXTS:
        return "video"
    if ext in AUDIO_EXTS:
        return "audio"
    if ext == ".pdf":
        return "pdf"
    if al and al.get("content_category") in ("image", "video", "audio"):
        return al["content_category"]
    if att_url:
        return "link"
    return "none"


def normalize_boards(asset_map: dict) -> list[dict]:
    boards = []
    for raw_path in sorted(glob.glob("data/raw/*.json")):
        with open(raw_path, encoding="utf-8") as f:
            bundle = json.load(f)

        wall = bundle["starting_state"]["wall"]
        slug = wall["address"].split("/")[-1]
        bg = wall.get("background") or {}
        bg_url = bg.get("url")
        local_bg = asset_map.get(bg_url) if bg_url else None

        raw_sections = (bundle.get("sections_response") or {}).get("data") or []
        sections = []
        for s in raw_sections:
            sa = s.get("attributes") or {}
            sections.append({
                "id": sa.get("id"),
                "hashid": sa.get("hashid"),
                "title": sa.get("title") or "未命名欄位",
                "sort_index": sa.get("sort_index") or 0,
            })
        sections.sort(key=lambda x: x["sort_index"])

        raw_posts = (bundle.get("wishes_response") or {}).get("data") or []
        posts = []
        for p in raw_posts:
            pa = p.get("attributes") or {}
            att_url = pa.get("attachment") if isinstance(pa.get("attachment"), str) else None
            al = pa.get("attachment_link") if isinstance(pa.get("attachment_link"), dict) else None
            prev_val = al.get("preview_image") if al else None
            prev_url = prev_val.get("url") if isinstance(prev_val, dict) else (prev_val if isinstance(prev_val, str) else None)
            prov_val = al.get("provider_image") if al else None
            prov_url = prov_val.get("url") if isinstance(prov_val, dict) else (prov_val if isinstance(prov_val, str) else None)
            local_att = asset_map.get(att_url) if isinstance(att_url, str) else None
            local_prev = asset_map.get(prev_url) if isinstance(prev_url, str) else None
            local_icon = asset_map.get(prov_url) if isinstance(prov_url, str) else None

            kind = detect_kind(local_att, att_url, al)
            body_raw = pa.get("body") or ""
            posts.append({
                "id": pa.get("id"),
                "hashid": pa.get("hashid"),
                "section_id": pa.get("wall_section_id"),
                "sort_index": pa.get("sort_index") or 0,
                "color": pa.get("color") or "white",
                "subject": pa.get("subject") or pa.get("headline") or "",
                "body_html": sanitize_body_html(body_raw),
                "body_text": strip_html(body_raw),
                "created_at": (pa.get("created_at") or "")[:10],
                "permalink": pa.get("permalink") or "",
                "attachment_url": (al.get("canonical_url") if al else None) or att_url,
                "local_attachment": local_att,
                "attachment_kind": kind,
                "attachment_caption": pa.get("attachment_caption") or "",
                "link_title": (al.get("title") if al else None) or "",
                "link_desc": (al.get("description") if al else None) or "",
                "link_provider": (al.get("provider_display_name") or al.get("provider_name") if al else None) or "",
                "local_preview": local_prev,
                "local_icon": local_icon,
            })
        posts.sort(key=lambda x: x["sort_index"])

        boards.append({
            "slug": slug,
            "title": wall.get("headline") or wall.get("title") or slug,
            "description": wall.get("description") or "",
            "source_url": bundle.get("source_url") or wall.get("links", {}).get("show", ""),
            "group_by": (wall.get("wish_arrangement") or {}).get("group_by"),
            "local_bg": local_bg,
            "primary_rgb": bg.get("primary_color_as_rgb") or "rgb(30, 41, 59)",
            "accent_rgb": bg.get("accent_color_as_rgb") or "rgb(59, 130, 246)",
            "luminance": bg.get("luminance_name") or "dark",
            "sections": sections,
            "posts": posts,
        })
    return boards


SITE_CSS = """\
:root {
  --bg-page: #f1f5f9;
  --text-main: #0f172a;
  --text-muted: #475569;
  --card-bg: #ffffff;
  --border-subtle: rgba(15, 23, 42, 0.1);
  --shadow-sm: 0 2px 8px rgba(15, 23, 42, 0.08);
  --shadow-md: 0 8px 24px rgba(15, 23, 42, 0.12);
  --radius-lg: 16px;
  --radius-md: 12px;
  --font-sans: 'Noto Sans TC', 'Microsoft JhengHei', 'PingFang TC', system-ui, -apple-system, sans-serif;
}

* { box-sizing: border-box; }

body {
  margin: 0;
  font-family: var(--font-sans);
  background: var(--bg-page);
  color: var(--text-main);
  line-height: 1.6;
  min-height: 100vh;
}

a { color: inherit; text-decoration: none; }

/* Top Navbar */
.topbar {
  position: sticky;
  top: 0;
  z-index: 40;
  backdrop-filter: blur(14px);
  -webkit-backdrop-filter: blur(14px);
  background: rgba(15, 23, 42, 0.82);
  color: #f8fafc;
  border-bottom: 1px solid rgba(255, 255, 255, 0.12);
  padding: 12px 24px;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.topbar-left {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
}

.back-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.14);
  font-size: 0.875rem;
  font-weight: 600;
  transition: background 0.15s;
  white-space: nowrap;
}
.back-btn:hover { background: rgba(255, 255, 255, 0.25); }

.board-title-wrap { min-width: 0; }
.board-title {
  margin: 0;
  font-size: 1.15rem;
  font-weight: 700;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.board-subtitle {
  margin: 0;
  font-size: 0.8rem;
  color: #cbd5e1;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.topbar-controls {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.search-input {
  padding: 7px 14px;
  border-radius: 999px;
  border: 1px solid rgba(255, 255, 255, 0.22);
  background: rgba(255, 255, 255, 0.12);
  color: #fff;
  font-size: 0.875rem;
  outline: none;
  width: 210px;
  transition: width 0.2s, background 0.2s;
}
.search-input::placeholder { color: #cbd5e1; }
.search-input:focus {
  background: rgba(255, 255, 255, 0.2);
  width: 250px;
}

.pill-btn {
  padding: 7px 13px;
  border-radius: 999px;
  border: 1px solid rgba(255, 255, 255, 0.2);
  background: rgba(255, 255, 255, 0.1);
  color: #f8fafc;
  font-size: 0.82rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.15s;
}
.pill-btn:hover, .pill-btn.active {
  background: #3b82f6;
  border-color: #3b82f6;
}

/* Index Hero */
.hero {
  background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 55%, #312e81 100%);
  color: #f8fafc;
  padding: 48px 24px 40px;
  text-align: center;
}
.hero h1 {
  margin: 0 0 10px;
  font-size: clamp(1.6rem, 3.5vw, 2.4rem);
  font-weight: 800;
  letter-spacing: -0.02em;
}
.hero p {
  margin: 0 auto 24px;
  max-width: 680px;
  color: #cbd5e1;
  font-size: 1rem;
}
.hero-stats {
  display: inline-flex;
  gap: 20px;
  flex-wrap: wrap;
  justify-content: center;
  background: rgba(255, 255, 255, 0.1);
  padding: 10px 22px;
  border-radius: 999px;
  font-size: 0.9rem;
  font-weight: 600;
  margin-bottom: 24px;
}
.hero-search-wrap {
  max-width: 560px;
  margin: 0 auto;
}
.hero-search {
  width: 100%;
  padding: 13px 20px;
  border-radius: 999px;
  border: 1px solid rgba(255, 255, 255, 0.25);
  background: rgba(255, 255, 255, 0.14);
  color: #fff;
  font-size: 1rem;
  outline: none;
}
.hero-search::placeholder { color: #cbd5e1; }
.hero-search:focus { background: rgba(255, 255, 255, 0.22); }

/* Index Grid */
.container {
  max-width: 1320px;
  margin: 0 auto;
  padding: 32px 24px 64px;
}
.boards-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(330px, 1fr));
  gap: 24px;
}
.board-card {
  background: var(--card-bg);
  border-radius: var(--radius-lg);
  overflow: hidden;
  box-shadow: var(--shadow-sm);
  border: 1px solid var(--border-subtle);
  display: flex;
  flex-direction: column;
  transition: transform 0.2s, box-shadow 0.2s;
}
.board-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-md);
}
.board-card-cover {
  height: 165px;
  background-size: cover;
  background-position: center;
  position: relative;
  display: flex;
  align-items: flex-end;
  padding: 16px;
}
.board-card-cover::after {
  content: "";
  position: absolute;
  inset: 0;
  background: linear-gradient(to top, rgba(15, 23, 42, 0.85) 0%, rgba(15, 23, 42, 0.15) 100%);
}
.board-card-badge {
  position: relative;
  z-index: 1;
  display: inline-flex;
  gap: 8px;
  font-size: 0.78rem;
  font-weight: 600;
  color: #f8fafc;
}
.board-card-badge span {
  background: rgba(15, 23, 42, 0.7);
  backdrop-filter: blur(6px);
  padding: 4px 10px;
  border-radius: 999px;
  border: 1px solid rgba(255, 255, 255, 0.2);
}
.board-card-body {
  padding: 18px 20px 20px;
  display: flex;
  flex-direction: column;
  flex: 1;
}
.board-card-title {
  margin: 0 0 6px;
  font-size: 1.15rem;
  font-weight: 700;
  color: var(--text-main);
}
.board-card-desc {
  margin: 0 0 16px;
  font-size: 0.88rem;
  color: var(--text-muted);
  flex: 1;
}
.board-card-actions {
  display: flex;
  gap: 10px;
  align-items: center;
}
.btn-primary {
  flex: 1;
  text-align: center;
  padding: 9px 14px;
  border-radius: 10px;
  background: #2563eb;
  color: #fff;
  font-weight: 600;
  font-size: 0.9rem;
  transition: background 0.15s;
}
.btn-primary:hover { background: #1d4ed8; }
.btn-ghost {
  padding: 9px 12px;
  border-radius: 10px;
  border: 1px solid var(--border-subtle);
  font-size: 0.85rem;
  font-weight: 600;
  color: var(--text-muted);
}
.btn-ghost:hover { background: #f1f5f9; color: var(--text-main); }

/* Global Search Results on Index */
.search-results-box {
  margin-bottom: 32px;
  background: #fff;
  border-radius: var(--radius-lg);
  padding: 20px 24px;
  box-shadow: var(--shadow-sm);
  border: 1px solid var(--border-subtle);
  display: none;
}
.search-results-box.visible { display: block; }
.search-result-item {
  padding: 12px 0;
  border-bottom: 1px solid #e2e8f0;
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: flex-start;
}
.search-result-item:last-child { border-bottom: none; }

/* Board Canvas */
.board-canvas {
  min-height: calc(100vh - 64px);
  background-size: cover;
  background-position: center;
  background-attachment: fixed;
  padding: 20px 24px 48px;
  position: relative;
}
.board-canvas.clean-mode {
  background-image: none !important;
  background-color: #f1f5f9 !important;
}

.section-nav {
  display: flex;
  gap: 8px;
  overflow-x: auto;
  padding-bottom: 14px;
  margin-bottom: 14px;
  scrollbar-width: thin;
}
.section-pill {
  flex: 0 0 auto;
  padding: 6px 14px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.88);
  color: #0f172a;
  font-size: 0.84rem;
  font-weight: 600;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.1);
  cursor: pointer;
  border: 1px solid rgba(15, 23, 42, 0.08);
  transition: transform 0.12s, background 0.12s;
}
.section-pill:hover { transform: translateY(-1px); background: #fff; }

/* Columns Layout (Shelf / Section) */
.columns-wrap {
  display: flex;
  gap: 20px;
  overflow-x: auto;
  align-items: flex-start;
  padding-bottom: 24px;
}
.section-col {
  flex: 0 0 330px;
  max-width: 90vw;
  background: rgba(248, 250, 252, 0.86);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border-radius: var(--radius-lg);
  padding: 14px;
  box-shadow: var(--shadow-md);
  border: 1px solid rgba(255, 255, 255, 0.45);
}
.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 4px 4px 12px;
  border-bottom: 2px solid rgba(15, 23, 42, 0.08);
  margin-bottom: 12px;
}
.section-title {
  margin: 0;
  font-size: 1rem;
  font-weight: 700;
  color: #0f172a;
}
.section-count {
  font-size: 0.78rem;
  font-weight: 700;
  background: rgba(15, 23, 42, 0.08);
  color: #334155;
  padding: 2px 8px;
  border-radius: 999px;
}
.section-posts {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

/* Grid Layout */
.grid-wrap {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 18px;
}
.grid-wrap .section-col {
  flex: none;
  max-width: none;
}

/* Post Card */
.post-card {
  background: #ffffff;
  border-radius: var(--radius-md);
  padding: 14px 16px;
  box-shadow: 0 2px 6px rgba(15, 23, 42, 0.07);
  border: 1px solid #e2e8f0;
  border-top: 4px solid #cbd5e1;
  transition: transform 0.15s, box-shadow 0.15s;
}
.post-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}
.post-card.hidden-by-filter { display: none; }

.post-subject {
  margin: 0 0 8px;
  font-size: 1rem;
  font-weight: 700;
  color: #0f172a;
  word-break: break-word;
}
.post-body {
  font-size: 0.9rem;
  color: #334155;
  word-break: break-word;
  overflow-wrap: anywhere;
}
.post-body a {
  color: #2563eb;
  text-decoration: underline;
}
.post-media {
  margin-top: 10px;
  border-radius: 8px;
  overflow: hidden;
  border: 1px solid rgba(15, 23, 42, 0.08);
  background: #f8fafc;
}
.post-media img {
  width: 100%;
  max-height: 280px;
  object-fit: cover;
  display: block;
  cursor: zoom-in;
}
.post-media video, .post-media audio {
  width: 100%;
  display: block;
}
.link-card {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 10px 12px;
  background: #f8fafc;
  transition: background 0.15s;
}
.link-card:hover { background: #eff6ff; }
.link-card-preview {
  width: 100%;
  max-height: 180px;
  object-fit: cover;
  border-radius: 6px;
}
.link-card-title {
  font-weight: 700;
  font-size: 0.88rem;
  color: #1e40af;
}
.link-card-desc {
  font-size: 0.8rem;
  color: #475569;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.link-card-provider {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 0.75rem;
  color: #64748b;
}
.link-card-provider img {
  width: 14px;
  height: 14px;
  border-radius: 3px;
}
.post-meta {
  margin-top: 10px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 0.74rem;
  color: #64748b;
}

/* Lightbox */
.lightbox {
  position: fixed;
  inset: 0;
  z-index: 100;
  background: rgba(15, 23, 42, 0.9);
  display: none;
  align-items: center;
  justify-content: center;
  padding: 24px;
}
.lightbox.open { display: flex; }
.lightbox img {
  max-width: 92vw;
  max-height: 85vh;
  border-radius: 10px;
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.5);
}
.lightbox-close {
  position: fixed;
  top: 18px;
  right: 22px;
  background: rgba(255, 255, 255, 0.16);
  color: #fff;
  border: none;
  width: 40px;
  height: 40px;
  border-radius: 999px;
  font-size: 1.4rem;
  cursor: pointer;
}
.lightbox-caption {
  position: fixed;
  bottom: 18px;
  left: 50%;
  transform: translateX(-50%);
  color: #f8fafc;
  background: rgba(15, 23, 42, 0.75);
  padding: 6px 16px;
  border-radius: 999px;
  font-size: 0.88rem;
  max-width: 85vw;
  text-align: center;
}

@media (max-width: 640px) {
  .topbar { padding: 10px 14px; }
  .search-input { width: 100%; }
  .search-input:focus { width: 100%; }
  .board-canvas { padding: 14px 12px 40px; }
  .section-col { flex: 0 0 86vw; }
}

/* Access Gate */
body.gate-locked > *:not(#access-gate) {
  display: none !important;
}
.access-gate {
  position: fixed;
  inset: 0;
  z-index: 9999;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 55%, #312e81 100%);
}
.access-gate.unlocked {
  display: none !important;
}
.gate-card {
  width: 100%;
  max-width: 420px;
  background: rgba(255, 255, 255, 0.12);
  backdrop-filter: blur(18px);
  -webkit-backdrop-filter: blur(18px);
  border: 1px solid rgba(255, 255, 255, 0.24);
  border-radius: 20px;
  padding: 32px 28px;
  color: #f8fafc;
  box-shadow: 0 24px 60px rgba(0, 0, 0, 0.45);
  text-align: center;
}
.gate-badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 999px;
  background: rgba(59, 130, 246, 0.28);
  border: 1px solid rgba(147, 197, 253, 0.4);
  font-size: 0.78rem;
  font-weight: 700;
  margin-bottom: 12px;
}
.gate-card h2 {
  margin: 0 0 8px;
  font-size: 1.4rem;
  font-weight: 800;
}
.gate-card p {
  margin: 0 0 22px;
  font-size: 0.9rem;
  color: #cbd5e1;
}
.gate-form {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.gate-input {
  width: 100%;
  padding: 12px 16px;
  border-radius: 12px;
  border: 1px solid rgba(255, 255, 255, 0.28);
  background: rgba(15, 23, 42, 0.45);
  color: #fff;
  font-size: 1rem;
  text-align: center;
  letter-spacing: 0.12em;
  outline: none;
}
.gate-input::placeholder {
  color: #94a3b8;
  letter-spacing: normal;
}
.gate-input:focus {
  border-color: #60a5fa;
  background: rgba(15, 23, 42, 0.65);
}
.gate-btn {
  padding: 12px 16px;
  border-radius: 12px;
  border: none;
  background: #3b82f6;
  color: #fff;
  font-size: 0.96rem;
  font-weight: 700;
  cursor: pointer;
  transition: background 0.15s;
}
.gate-btn:hover { background: #2563eb; }
.gate-error {
  min-height: 20px;
  margin-top: 8px;
  font-size: 0.84rem;
  color: #fca5a5;
}
"""

GATE_JS = """\
(function () {
  const SALT = 'tc-padlet-gate-3d2b9029fd428c85';
  const EXPECTED_HASH = 'b5f034573b441f6c3cd8076f0d8573f8537f4f86c7a0e5167d511527fca7bb4e';
  const STORAGE_KEY = 'tc_padlet_auth_token';

  const gate = document.getElementById('access-gate');
  const form = document.getElementById('gate-form');
  const input = document.getElementById('gate-input');
  const errEl = document.getElementById('gate-error');

  function unlock() {
    document.body.classList.remove('gate-locked');
    if (gate) gate.classList.add('unlocked');
  }

  try {
    if (sessionStorage.getItem(STORAGE_KEY) === EXPECTED_HASH) {
      unlock();
      return;
    }
  } catch (e) {}

  async function sha256Hex(text) {
    const data = new TextEncoder().encode(text);
    const buf = await window.crypto.subtle.digest('SHA-256', data);
    return Array.from(new Uint8Array(buf))
      .map(b => b.toString(16).padStart(2, '0'))
      .join('');
  }

  if (form) {
    form.addEventListener('submit', async function (e) {
      e.preventDefault();
      if (!window.crypto || !window.crypto.subtle) {
        if (errEl) errEl.textContent = '請使用 HTTPS 或本機伺服器環境進行通行驗證。';
        return;
      }
      const val = (input ? input.value : '').trim();
      const digest = await sha256Hex(SALT + ':' + val);
      if (digest === EXPECTED_HASH) {
        try { sessionStorage.setItem(STORAGE_KEY, EXPECTED_HASH); } catch (err) {}
        unlock();
      } else {
        if (errEl) errEl.textContent = '存取金鑰驗證失敗，請重新確認後再試。';
        if (input) { input.value = ''; input.focus(); }
      }
    });
  }
})();
"""

GATE_HTML = """\
  <div id="access-gate" class="access-gate" role="dialog" aria-modal="true" aria-labelledby="gate-title">
    <div class="gate-card">
      <span class="gate-badge">🔒 內部資源門禁保護</span>
      <h2 id="gate-title">通行驗證</h2>
      <p>本網站為科技央團研習典藏資源，請輸入存取金鑰以瀏覽完整內容。</p>
      <form id="gate-form" class="gate-form">
        <input id="gate-input" class="gate-input" type="password" placeholder="請輸入通行金鑰" autocomplete="off" required autofocus>
        <button class="gate-btn" type="submit">驗證並進入</button>
      </form>
      <div id="gate-error" class="gate-error" role="alert"></div>
    </div>
  </div>"""

SITE_JS = """\
(function () {
  // Lightbox for images
  const lb = document.getElementById('lightbox');
  const lbImg = document.getElementById('lightbox-img');
  const lbCap = document.getElementById('lightbox-caption');
  const lbClose = document.getElementById('lightbox-close');

  if (lb && lbImg) {
    document.addEventListener('click', function (e) {
      const img = e.target.closest('.zoomable-img');
      if (img) {
        lbImg.src = img.src;
        if (lbCap) lbCap.textContent = img.getAttribute('data-caption') || img.alt || '';
        lb.classList.add('open');
      }
    });
    const closeLb = () => lb.classList.remove('open');
    if (lbClose) lbClose.addEventListener('click', closeLb);
    lb.addEventListener('click', function (e) {
      if (e.target === lb) closeLb();
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') closeLb();
    });
  }

  // Board page controls
  const boardSearch = document.getElementById('board-search');
  if (boardSearch) {
    boardSearch.addEventListener('input', function () {
      const q = this.value.trim().toLowerCase();
      document.querySelectorAll('.post-card').forEach(function (card) {
        const text = (card.getAttribute('data-search') || card.textContent || '').toLowerCase();
        card.classList.toggle('hidden-by-filter', q !== '' && !text.includes(q));
      });
    });
  }

  const toggleLayoutBtn = document.getElementById('toggle-layout');
  const boardContainer = document.getElementById('board-posts-container');
  if (toggleLayoutBtn && boardContainer) {
    toggleLayoutBtn.addEventListener('click', function () {
      const isCols = boardContainer.classList.contains('columns-wrap');
      boardContainer.classList.toggle('columns-wrap', !isCols);
      boardContainer.classList.toggle('grid-wrap', isCols);
      this.textContent = isCols ? '切換為分欄模式' : '切換為網格模式';
    });
  }

  const toggleBgBtn = document.getElementById('toggle-bg');
  const canvas = document.getElementById('board-canvas');
  if (toggleBgBtn && canvas) {
    toggleBgBtn.addEventListener('click', function () {
      const clean = canvas.classList.toggle('clean-mode');
      this.textContent = clean ? '顯示原始背景' : '純淨淺色背景';
    });
  }
})();
"""


def render_post_card(post: dict, rel_prefix: str) -> str:
    bg_hex, border_hex = POST_COLORS.get(post["color"], ("#ffffff", "#cbd5e1"))
    subject_html = f'<h3 class="post-subject">{html_mod.escape(post["subject"])}</h3>' if post["subject"] else ""
    body_html = f'<div class="post-body">{post["body_html"]}</div>' if post["body_html"] else ""

    media_html = ""
    kind = post["attachment_kind"]
    local_att = f"{rel_prefix}{post['local_attachment']}" if post["local_attachment"] else None
    att_url = post["attachment_url"]

    if kind == "image" and (local_att or att_url):
        src = html_mod.escape(local_att or att_url)
        cap = html_mod.escape(post["subject"] or post["attachment_caption"] or "")
        media_html = f'<div class="post-media"><img class="zoomable-img" src="{src}" alt="{cap}" data-caption="{cap}" loading="lazy"></div>'
    elif kind == "video" and (local_att or att_url):
        src = html_mod.escape(local_att or att_url)
        media_html = f'<div class="post-media"><video controls preload="metadata" src="{src}"></video></div>'
    elif kind == "audio" and (local_att or att_url):
        src = html_mod.escape(local_att or att_url)
        media_html = f'<div class="post-media" style="padding:8px;"><audio controls preload="metadata" src="{src}"></audio></div>'
    elif att_url:
        href = html_mod.escape(local_att or att_url)
        ltitle = html_mod.escape(post["link_title"] or att_url)
        ldesc = html_mod.escape(post["link_desc"])
        lprov = html_mod.escape(post["link_provider"] or urlparse(att_url).netloc)
        prev_img = ""
        if post["local_preview"]:
            prev_img = f'<img class="link-card-preview" src="{html_mod.escape(rel_prefix + post["local_preview"])}" alt="" loading="lazy">'
        icon_img = ""
        if post["local_icon"]:
            icon_img = f'<img src="{html_mod.escape(rel_prefix + post["local_icon"])}" alt="">'
        media_html = (
            f'<div class="post-media">'
            f'<a class="link-card" href="{href}" target="_blank" rel="noopener noreferrer">'
            f'{prev_img}'
            f'<span class="link-card-title">{ltitle}</span>'
            f'{f"<span class=link-card-desc>{ldesc}</span>" if ldesc else ""}'
            f'<span class="link-card-provider">{icon_img}<span>{lprov} ↗</span></span>'
            f'</a></div>'
        )

    search_blob = html_mod.escape(
        f"{post['subject']} {post['body_text']} {post['link_title']} {post['link_provider']}".lower()
    )
    date_html = f'<span>{html_mod.escape(post["created_at"])}</span>' if post["created_at"] else "<span></span>"
    orig_link = f'<a href="{html_mod.escape(post["permalink"])}" target="_blank" rel="noopener noreferrer">原貼文 ↗</a>' if post["permalink"] else ""

    return (
        f'<article class="post-card" style="background:{bg_hex};border-top-color:{border_hex};" data-search="{search_blob}">'
        f'{subject_html}{body_html}{media_html}'
        f'<div class="post-meta">{date_html}{orig_link}</div>'
        f'</article>'
    )


def render_board_page(board: dict) -> str:
    rel = "../"
    title_esc = html_mod.escape(board["title"])
    desc_esc = html_mod.escape(board["description"])

    bg_style = f"background-color: {board['primary_rgb']};"
    if board["local_bg"]:
        bg_style += f" background-image: url('{rel}{board['local_bg']}');"

    # Group posts by section
    sec_map = {s["id"]: {**s, "posts": []} for s in board["sections"]}
    uncategorized = []
    for p in board["posts"]:
        sid = p["section_id"]
        if sid in sec_map:
            sec_map[sid]["posts"].append(p)
        else:
            uncategorized.append(p)

    grouped_sections = [sec_map[s["id"]] for s in board["sections"] if sec_map[s["id"]]["posts"]]
    if uncategorized:
        grouped_sections.append({"id": "uncat", "title": "未分類貼文", "posts": uncategorized})

    use_columns = (board["group_by"] == "section" and len(grouped_sections) > 1)
    container_class = "columns-wrap" if use_columns else "grid-wrap"

    sec_pills = ""
    if len(grouped_sections) > 1:
        pills = "".join(
            f'<a class="section-pill" href="#sec-{s["id"]}">{html_mod.escape(s["title"])} ({len(s["posts"])})</a>'
            for s in grouped_sections
        )
        sec_pills = f'<nav class="section-nav" aria-label="欄位導覽">{pills}</nav>'

    if use_columns or len(grouped_sections) > 1:
        cols_html = ""
        for s in grouped_sections:
            cards = "\n".join(render_post_card(p, rel) for p in s["posts"])
            cols_html += (
                f'<section class="section-col" id="sec-{s["id"]}">'
                f'<div class="section-header">'
                f'<h2 class="section-title">{html_mod.escape(s["title"])}</h2>'
                f'<span class="section-count">{len(s["posts"])}</span>'
                f'</div>'
                f'<div class="section-posts">{cards}</div>'
                f'</section>'
            )
    else:
        # Flat grid
        cols_html = "\n".join(render_post_card(p, rel) for p in board["posts"])

    layout_btn_label = "切換為網格模式" if use_columns else "切換為分欄模式"
    toggle_layout_html = (
        f'<button id="toggle-layout" class="pill-btn" type="button">{layout_btn_label}</button>'
        if len(grouped_sections) > 1
        else ""
    )

    return f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title_esc} — 科技央團 Padlet 典藏</title>
  <link rel="stylesheet" href="../assets/site.css">
</head>
<body class="gate-locked">
{GATE_HTML}
  <header class="topbar">
    <div class="topbar-left">
      <a class="back-btn" href="../index.html">← 返回總覽</a>
      <div class="board-title-wrap">
        <h1 class="board-title">{title_esc}</h1>
        {f'<p class="board-subtitle">{desc_esc}</p>' if desc_esc else ''}
      </div>
    </div>
    <div class="topbar-controls">
      <input id="board-search" class="search-input" type="search" placeholder="搜尋本看板貼文...">
      {toggle_layout_html}
      <button id="toggle-bg" class="pill-btn" type="button">純淨淺色背景</button>
      <a class="pill-btn" href="{html_mod.escape(board['source_url'])}" target="_blank" rel="noopener noreferrer">原始 Padlet ↗</a>
    </div>
  </header>

  <main id="board-canvas" class="board-canvas" style="{bg_style}">
    {sec_pills}
    <div id="board-posts-container" class="{container_class}">
      {cols_html}
    </div>
  </main>

  <div id="lightbox" class="lightbox" role="dialog" aria-modal="true">
    <button id="lightbox-close" class="lightbox-close" aria-label="關閉">×</button>
    <img id="lightbox-img" src="" alt="">
    <div id="lightbox-caption" class="lightbox-caption"></div>
  </div>

  <script src="../assets/gate.js"></script>
  <script src="../assets/site.js"></script>
</body>
</html>
"""


def render_index_page(boards: list[dict]) -> str:
    total_posts = sum(len(b["posts"]) for b in boards)
    total_sections = sum(len(b["sections"]) for b in boards)

    cards_html = ""
    search_index = []
    for b in boards:
        bg_style = f"background-color: {b['primary_rgb']};"
        if b["local_bg"]:
            bg_style += f" background-image: url('{b['local_bg']}');"
        cards_html += f"""
      <article class="board-card">
        <div class="board-card-cover" style="{bg_style}">
          <div class="board-card-badge">
            <span>{len(b['posts'])} 則貼文</span>
            <span>{len(b['sections'])} 個欄位</span>
          </div>
        </div>
        <div class="board-card-body">
          <h2 class="board-card-title">{html_mod.escape(b['title'])}</h2>
          <p class="board-card-desc">{html_mod.escape(b['description'] or '科技央團研習與教學資源共備看板')}</p>
          <div class="board-card-actions">
            <a class="btn-primary" href="boards/{b['slug']}.html">進入看板瀏覽</a>
            <a class="btn-ghost" href="{html_mod.escape(b['source_url'])}" target="_blank" rel="noopener noreferrer">原網址 ↗</a>
          </div>
        </div>
      </article>"""
        for p in b["posts"]:
            search_index.append({
                "board_title": b["title"],
                "board_href": f"boards/{b['slug']}.html",
                "subject": p["subject"] or "(無標題貼文)",
                "snippet": p["body_text"][:100],
                "search": f"{b['title']} {p['subject']} {p['body_text']} {p['link_title']}".lower(),
            })

    search_json = json.dumps(search_index, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>1151205 科技央團 Padlet 網站典藏總覽</title>
  <link rel="stylesheet" href="assets/site.css">
</head>
<body class="gate-locked">
{GATE_HTML}
  <section class="hero">
    <h1>科技央團 Padlet 研習看板典藏</h1>
    <p>完整收錄 7 個科技央團研習與課程共備 Padlet 看板，包含欄位架構、貼文內容、AI 生成作品與教學連結，支援離線瀏覽與跨看板即時搜尋。</p>
    <div class="hero-stats">
      <span>📋 {len(boards)} 個看板</span>
      <span>📝 {total_posts} 則貼文</span>
      <span>🗂️ {total_sections} 個欄位</span>
    </div>
    <div class="hero-search-wrap">
      <input id="global-search" class="hero-search" type="search" placeholder="跨看板搜尋所有貼文標題、內容或連結關鍵字...">
    </div>
  </section>

  <main class="container">
    <section id="search-results-box" class="search-results-box">
      <h3 style="margin-top:0;">搜尋結果（<span id="search-count">0</span>）</h3>
      <div id="search-results-list"></div>
    </section>

    <section class="boards-grid">
      {cards_html}
    </section>
  </main>

  <script src="assets/gate.js"></script>
  <script>
    (function () {{
      const INDEX = {search_json};
      const input = document.getElementById('global-search');
      const box = document.getElementById('search-results-box');
      const list = document.getElementById('search-results-list');
      const countEl = document.getElementById('search-count');

      input.addEventListener('input', function () {{
        const q = this.value.trim().toLowerCase();
        if (!q) {{
          box.classList.remove('visible');
          list.innerHTML = '';
          return;
        }}
        const hits = INDEX.filter(item => item.search.includes(q)).slice(0, 30);
        countEl.textContent = hits.length + (hits.length === 30 ? '+' : '');
        box.classList.add('visible');
        if (!hits.length) {{
          list.innerHTML = '<p style="color:#64748b;margin:0;">找不到符合的貼文。</p>';
          return;
        }}
        list.innerHTML = hits.map(h => `
          <div class="search-result-item">
            <div>
              <div style="font-weight:700;color:#0f172a;">${{escapeHtml(h.subject)}}</div>
              <div style="font-size:0.85rem;color:#475569;">${{escapeHtml(h.snippet)}}</div>
              <div style="font-size:0.78rem;color:#2563eb;margin-top:2px;">看板：${{escapeHtml(h.board_title)}}</div>
            </div>
            <a class="btn-ghost" href="${{h.board_href}}" style="white-space:nowrap;">前往看板 →</a>
          </div>
        `).join('');
      }});

      function escapeHtml(s) {{
        return String(s).replace(/[&<>"']/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]));
      }}
    }})();
  </script>
</body>
</html>
"""


def main():
    with open("data/asset_map.json", encoding="utf-8") as f:
        asset_map = json.load(f)

    boards = normalize_boards(asset_map)
    os.makedirs("boards", exist_ok=True)
    os.makedirs("assets", exist_ok=True)

    with open("data/boards.json", "w", encoding="utf-8") as f:
        json.dump(boards, f, ensure_ascii=False, indent=2)

    with open("assets/site.css", "w", encoding="utf-8") as f:
        f.write(SITE_CSS)

    with open("assets/site.js", "w", encoding="utf-8") as f:
        f.write(SITE_JS)

    with open("assets/gate.js", "w", encoding="utf-8") as f:
        f.write(GATE_JS)

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(render_index_page(boards))

    for b in boards:
        out = os.path.join("boards", f"{b['slug']}.html")
        with open(out, "w", encoding="utf-8") as f:
            f.write(render_board_page(b))
        print(f"Built {out} ({len(b['posts'])} posts, {len(b['sections'])} sections)")

    print("Built index.html, assets/site.css, assets/site.js, data/boards.json")


if __name__ == "__main__":
    main()
