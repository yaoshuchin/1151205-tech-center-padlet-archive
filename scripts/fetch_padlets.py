import html as html_mod
import json
import os
import re
import urllib.request

URLS = [
    "https://padlet.com/kanner/padlet-ryhcutriq0m97ixw",
    "https://padlet.com/kanner/0822-1xde7im6h15ajpr6",
    "https://padlet.com/kanner/check-out-ai-fsjub004vd3cx4wq",
    "https://padlet.com/kanner/ai-chatgptxcanva-1a41wh75i53rg7zf",
    "https://padlet.com/kanner/padlet-eiid08acr0x70qyq",
    "https://padlet.com/kanner/gai-scratch-bdwnafv27k1iwnn5",
    "https://padlet.com/kanner/padlet-ecypfsr0ig7foo1q",
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept-Language": "zh-TW,zh;q=0.9,en;q=0.8",
}


def fetch_json(url: str, referer: str) -> dict:
    req = urllib.request.Request(
        url,
        headers={**HEADERS, "Accept": "application/json", "Referer": referer},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_board(url: str) -> dict:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        page = resp.read().decode("utf-8", errors="ignore")

    m_state = re.search(r'id="starting-state-preload"[^>]+href="([^"]+)"', page)
    if not m_state:
        m_state = re.search(r'href="(/api/[^"]*padlet_starting_state[^"]+)"', page)
    if not m_state:
        raise RuntimeError(f"Could not find starting-state-preload in {url}")

    state_url = "https://padlet.com" + html_mod.unescape(m_state.group(1))
    state = fetch_json(state_url, url)

    wishes_data = None
    m_wishes = re.search(r'id="wishes-preload"[^>]+href="([^"]+)"', page)
    if not m_wishes:
        m_wishes = re.search(r'href="(/api/[^"]*wishes[^"]+)"', page)
    if m_wishes:
        wishes_url = "https://padlet.com" + html_mod.unescape(m_wishes.group(1))
        wishes_data = fetch_json(wishes_url, url)

    # Also check wall_sections API
    wall_id = (state.get("wall") or {}).get("id")
    sections_data = None
    if wall_id:
        try:
            sections_url = f"https://padlet.com/api/10/wall_sections?wall_id={wall_id}"
            sections_data = fetch_json(sections_url, url)
        except Exception as e:
            print(f"    (wall_sections fetch note: {e})")

    return {
        "source_url": url,
        "starting_state": state,
        "wishes_response": wishes_data,
        "sections_response": sections_data,
    }


def main():
    os.makedirs("data/raw", exist_ok=True)
    for idx, url in enumerate(URLS, 1):
        slug = url.rstrip("/").split("/")[-1]
        print(f"[{idx}/{len(URLS)}] Fetching {slug} ...")
        bundle = fetch_board(url)
        out_path = os.path.join("data", "raw", f"{idx:02d}_{slug}.json")
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(bundle, f, ensure_ascii=False, indent=2)

        wall = (bundle["starting_state"].get("wall") or {})
        title = wall.get("headline") or wall.get("title") or slug
        wishes_resp = bundle.get("wishes_response")
        sections_resp = bundle.get("sections_response")
        w_count = len(wishes_resp.get("data", [])) if isinstance(wishes_resp, dict) else (len(wishes_resp) if isinstance(wishes_resp, list) else 0)
        s_count = len(sections_resp.get("data", [])) if isinstance(sections_resp, dict) else (len(sections_resp) if isinstance(sections_resp, list) else 0)
        print(f"    -> Title: {title!r} | Wishes keys/count: {list(wishes_resp.keys()) if isinstance(wishes_resp, dict) else w_count} | Sections keys/count: {list(sections_resp.keys()) if isinstance(sections_resp, dict) else s_count}")


if __name__ == "__main__":
    main()
