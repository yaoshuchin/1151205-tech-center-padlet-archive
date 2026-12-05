import glob
import hashlib
import json
import mimetypes
import os
import re
import urllib.parse
import urllib.request

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
}

MEDIA_EXTS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".mp4", ".webm", ".mp3", ".wav", ".m4a", ".ogg", ".pdf"}
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg"}


def guess_ext(url: str, content_type: str = "", fallback: str = ".bin") -> str:
    parsed = urllib.parse.urlparse(url)
    path_ext = os.path.splitext(parsed.path)[1].lower()
    if path_ext in MEDIA_EXTS:
        return path_ext
    if content_type:
        ct = content_type.split(";")[0].strip().lower()
        ext = mimetypes.guess_extension(ct)
        if ext == ".jpe":
            ext = ".jpg"
        if ext:
            return ext
    return fallback


def is_direct_media(url: str, al: dict | None) -> bool:
    if not url or not url.startswith("http"):
        return False
    parsed = urllib.parse.urlparse(url)
    ext = os.path.splitext(parsed.path)[1].lower()
    if ext in MEDIA_EXTS:
        return True
    if any(h in parsed.netloc for h in ("padletusercontent.com", "padlet-uploads.storage.googleapis.com", "rf.padletcdn.com")):
        return True
    if al and al.get("content_category") in ("image", "video", "audio"):
        return True
    return False


def download_file(url: str, dest_no_ext: str) -> str | None:
    # Check if already downloaded with any extension
    for existing in glob.glob(dest_no_ext + ".*"):
        if os.path.getsize(existing) > 0:
            return existing.replace("\\", "/")

    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=25) as resp:
            ct = resp.headers.get("Content-Type", "")
            # Do not save HTML error/webpages as media
            if "text/html" in ct.lower():
                return None
            ext = guess_ext(url, ct, ".bin")
            dest = dest_no_ext + ext
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            data = resp.read()
            if not data:
                return None
            with open(dest, "wb") as f:
                f.write(data)
            return dest.replace("\\", "/")
    except Exception as e:
        print(f"    [WARN] Failed {url[:80]}... -> {e}")
        return None


def main():
    os.makedirs("assets", exist_ok=True)
    asset_map = {}

    for raw_path in sorted(glob.glob("data/raw/*.json")):
        with open(raw_path, encoding="utf-8") as f:
            bundle = json.load(f)

        wall = bundle["starting_state"]["wall"]
        slug = wall["address"]
        board_dir = os.path.join("assets", slug)
        os.makedirs(board_dir, exist_ok=True)

        # 1. Background image
        bg_url = (wall.get("background") or {}).get("url")
        if bg_url:
            local_bg = download_file(bg_url, os.path.join(board_dir, "bg"))
            if local_bg:
                asset_map[bg_url] = local_bg

        # 2. Posts attachments & preview images
        posts = (bundle.get("wishes_response") or {}).get("data") or []
        print(f"[{slug}] Processing {len(posts)} posts...")
        for post in posts:
            attr = post.get("attributes") or {}
            phash = attr.get("hashid") or str(attr.get("id"))
            att = attr.get("attachment")
            al = attr.get("attachment_link") if isinstance(attr.get("attachment_link"), dict) else None

            if isinstance(att, str) and is_direct_media(att, al):
                local_att = download_file(att, os.path.join(board_dir, f"{phash}_att"))
                if local_att:
                    asset_map[att] = local_att

            if al:
                prev = al.get("preview_image")
                if isinstance(prev, str) and prev.startswith("http"):
                    local_prev = download_file(prev, os.path.join(board_dir, f"{phash}_preview"))
                    if local_prev:
                        asset_map[prev] = local_prev

                prov_img = al.get("provider_image")
                if isinstance(prov_img, str) and prov_img.startswith("http"):
                    h = hashlib.md5(prov_img.encode()).hexdigest()[:12]
                    local_pi = download_file(prov_img, os.path.join("assets", "_icons", h))
                    if local_pi:
                        asset_map[prov_img] = local_pi

    with open("data/asset_map.json", "w", encoding="utf-8") as f:
        json.dump(asset_map, f, ensure_ascii=False, indent=2)
    print(f"Done! Downloaded/mapped {len(asset_map)} assets -> data/asset_map.json")


if __name__ == "__main__":
    main()
