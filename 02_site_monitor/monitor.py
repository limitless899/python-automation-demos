"""Сторож кількох сторінок: локальні фікстури або URL. Пише status.html."""

from __future__ import annotations

import hashlib
import json
import re
import sys
import urllib.request
from datetime import datetime, timezone
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STATE = ROOT / "last_hash.json"
PAGES = ROOT / "pages.json"
STATUS = ROOT / "status.html"
TITLE_RE = re.compile(r"<h1[^>]*>(.*?)</h1>", re.I | re.S)


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")


def digest(body: bytes) -> str:
    return hashlib.sha256(body).hexdigest()


def title_of(html: str) -> str:
    match = TITLE_RE.search(html)
    if not match:
        return "—"
    return re.sub(r"<[^>]+>", "", match.group(1)).strip()[:80] or "—"


def fetch_url(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "portfolio-monitor/2.0"})
    with urllib.request.urlopen(request, timeout=25) as response:
        return response.read()


def load_state() -> dict:
    if not STATE.exists():
        return {}
    return json.loads(STATE.read_text(encoding="utf-8"))


def check_local() -> list[dict]:
    pages = json.loads(PAGES.read_text(encoding="utf-8"))
    prev = load_state()
    rows = []
    for item in pages:
        path = ROOT / item["file"]
        body = path.read_bytes()
        key = f"file:{item['id']}"
        current = digest(body)
        old = prev.get(key)
        if old is None:
            flag = "перший знімок"
        elif old == current:
            flag = "без змін"
        else:
            flag = "змінилось"
        prev[key] = current
        html = body.decode("utf-8", errors="replace")
        rows.append({**item, "title": title_of(html), "flag": flag, "hash": current[:10]})
    STATE.write_text(json.dumps(prev, indent=2), encoding="utf-8")
    return rows


def check_url(url: str) -> list[dict]:
    prev = load_state()
    body = fetch_url(url)
    current = digest(body)
    old = prev.get(url)
    prev[url] = current
    STATE.write_text(json.dumps(prev, indent=2), encoding="utf-8")
    if old is None:
        flag = "перший знімок"
    elif old == current:
        flag = "без змін"
    else:
        flag = "змінилось"
    return [{"id": "url", "name": url, "title": title_of(body.decode("utf-8", errors="replace")), "flag": flag, "hash": current[:10]}]


def render(rows: list[dict]) -> None:
    cards = "".join(
        f"<article class='{escape(row['flag'].split()[0])}'><h2>{escape(row['name'])}</h2>"
        f"<p>{escape(row['title'])}</p><p class='flag'>{escape(row['flag'])}</p>"
        f"<code>{escape(row['hash'])}</code></article>"
        for row in rows
    )
    STATUS.write_text(
        f"""<!doctype html><html lang="uk"><meta charset="utf-8"><title>Сторож сторінок</title>
<style>
body{{font-family:Segoe UI,sans-serif;background:#070b14;color:#e8eefc;margin:0;padding:2rem}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:1rem}}
article{{background:#121a2e;border:1px solid #243152;border-radius:14px;padding:1rem}}
.flag{{font-weight:650}} .змінилось .flag{{color:#fbbf24}} .без .flag{{color:#86efac}}
.muted{{color:#93a0c2}}
</style>
<h1>Сторож сторінок</h1>
<p class="muted">Знімок {now()} · навчальне демо</p>
<div class="grid">{cards}</div>
""",
        encoding="utf-8",
    )


def main() -> None:
    if len(sys.argv) > 1:
        rows = check_url(sys.argv[1])
    else:
        rows = check_local()
    render(rows)
    print(f"status.html · {now()}")
    for row in rows:
        print(f"  {row['name']}: {row['flag']} ({row['title']})")


if __name__ == "__main__":
    main()
