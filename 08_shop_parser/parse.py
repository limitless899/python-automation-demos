"""Парсер вітрини: HTML → JSON + каталог."""

from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIXTURE = ROOT / "shop.html"
OUT_JSON = ROOT / "items.json"
OUT_HTML = ROOT / "catalog.html"
CARD_RE = re.compile(
    r'data-sku="(?P<sku>[^"]+)".*?data-title="(?P<title>[^"]+)".*?data-price="(?P<price>[\d.]+)".*?data-stock="(?P<stock>[^"]+)"',
    re.S,
)


def parse(html: str) -> list[dict]:
    items = []
    for match in CARD_RE.finditer(html):
        items.append(
            {
                "sku": match.group("sku"),
                "title": match.group("title"),
                "price": float(match.group("price")),
                "stock": match.group("stock"),
            }
        )
    return items


def render(items: list[dict]) -> None:
    cards = "".join(
        f"<article><b>{escape(i['title'])}</b><p>{i['price']} ₴</p>"
        f"<p class='{'ok' if i['stock']=='in' else 'no'}'>"
        f"{'в наявності' if i['stock']=='in' else 'немає'}</p>"
        f"<code>{escape(i['sku'])}</code></article>"
        for i in items
    )
    OUT_HTML.write_text(
        """<!doctype html><meta charset="utf-8"><title>Каталог</title>
<style>
body{font-family:Segoe UI,sans-serif;background:#111;color:#f3f3f3;padding:2rem}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:1rem}
article{background:#1e1e1e;padding:1rem;border-radius:12px}
.ok{color:#3dd68c}.no{color:#ff6b6b}
</style>
<h1>Розібрана вітрина</h1>
<p>Демо парсера. Джерело: shop.html</p>
<div class="grid">"""
        + cards
        + "</div>",
        encoding="utf-8",
    )


def main() -> None:
    items = parse(FIXTURE.read_text(encoding="utf-8"))
    OUT_JSON.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    render(items)
    print(f"Found {len(items)} items -> items.json, catalog.html")
    for item in items:
        print(f"  {item['sku']}: {item['title']} {item['price']} UAH ({item['stock']})")


if __name__ == "__main__":
    main()
