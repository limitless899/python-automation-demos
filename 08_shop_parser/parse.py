"""Парсер вітрини: HTML → JSON + каталог з категоріями."""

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
    r'data-sku="(?P<sku>[^"]+)".*?data-title="(?P<title>[^"]+)".*?'
    r'data-cat="(?P<cat>[^"]+)".*?data-price="(?P<price>[\d.]+)".*?data-stock="(?P<stock>[^"]+)"',
    re.S,
)


def parse(html: str) -> list[dict]:
    items = []
    for match in CARD_RE.finditer(html):
        items.append(
            {
                "sku": match.group("sku"),
                "title": match.group("title"),
                "category": match.group("cat"),
                "price": float(match.group("price")),
                "stock": match.group("stock"),
            }
        )
    return items


def render(items: list[dict]) -> None:
    in_stock = sum(1 for i in items if i["stock"] == "in")
    cards = "".join(
        f"<article data-cat='{escape(i['category'])}'>"
        f"<span class='cat'>{escape(i['category'])}</span>"
        f"<b>{escape(i['title'])}</b><p class='price'>{i['price']} UAH</p>"
        f"<p class='{'ok' if i['stock']=='in' else 'no'}'>"
        f"{'в наявності' if i['stock']=='in' else 'немає'}</p>"
        f"<code>{escape(i['sku'])}</code></article>"
        for i in items
    )
    cats = sorted({i["category"] for i in items})
    filters = "".join(f"<button type='button' data-cat='{escape(c)}'>{escape(c)}</button>" for c in cats)
    OUT_HTML.write_text(
        f"""<!doctype html><html lang="uk"><meta charset="utf-8"><title>Каталог</title>
<style>
body{{font-family:Segoe UI,sans-serif;background:#070b14;color:#e8eefc;padding:2rem}}
.kpis{{display:flex;gap:1rem;margin-bottom:1rem}}
.kpi{{background:#121a2e;border:1px solid #243152;border-radius:12px;padding:.6rem .9rem}}
.filters button{{margin:.2rem .3rem 1rem 0;background:#1a2444;color:#e8eefc;border:1px solid #243152;border-radius:999px;padding:.3rem .7rem;cursor:pointer}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:1rem}}
article{{background:#121a2e;border:1px solid #243152;padding:1rem;border-radius:12px}}
.cat{{font-size:.75rem;color:#a5b4fc;text-transform:uppercase}}
.price{{font-size:1.2rem;margin:.3rem 0}}
.ok{{color:#86efac}}.no{{color:#fca5a5}}
.muted{{color:#93a0c2}}
</style>
<h1>Розібрана вітрина</h1>
<p class="muted">Демо парсера. Джерело: shop.html</p>
<div class="kpis">
  <div class="kpi">Товарів <b>{len(items)}</b></div>
  <div class="kpi">В наявності <b>{in_stock}</b></div>
</div>
<div class="filters"><button type="button" data-cat="">усі</button>{filters}</div>
<div class="grid" id="grid">{cards}</div>
<script>
document.querySelectorAll('.filters button').forEach((btn) => {{
  btn.onclick = () => {{
    const cat = btn.dataset.cat;
    document.querySelectorAll('#grid article').forEach((card) => {{
      card.style.display = !cat || card.dataset.cat === cat ? '' : 'none';
    }});
  }};
}});
</script>
""",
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
