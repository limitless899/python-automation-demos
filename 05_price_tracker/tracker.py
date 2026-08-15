"""Трекер цен: читает витрины (локальные HTML), пишет историю и дашборд."""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HISTORY = ROOT / "history.json"
DASHBOARD = ROOT / "dashboard.html"
PRODUCTS = ROOT / "products.json"
PRICE_RE = re.compile(r'data-price="([\d.]+)"|price["\s:]*([\d.]+)', re.I)


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")


def read_price(html: str) -> float | None:
    match = PRICE_RE.search(html)
    if not match:
        return None
    raw = match.group(1) or match.group(2)
    return float(raw)


def load_json(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def snapshot() -> list[dict]:
    products = load_json(PRODUCTS, [])
    history = load_json(HISTORY, {})
    rows = []
    for item in products:
        path = ROOT / item["file"]
        price = read_price(path.read_text(encoding="utf-8"))
        key = item["id"]
        series = history.setdefault(key, [])
        series.append({"at": now(), "price": price})
        history[key] = series[-30:]
        prev = series[-2]["price"] if len(series) > 1 else None
        delta = None if prev is None or price is None else round(price - prev, 2)
        rows.append({**item, "price": price, "delta": delta, "series": history[key]})
    HISTORY.write_text(json.dumps(history, ensure_ascii=False, indent=2), encoding="utf-8")
    return rows


def render(rows: list[dict]) -> None:
    cards = []
    for row in rows:
        delta = row["delta"]
        if delta is None:
            badge = "перший знімок"
        elif delta > 0:
            badge = f"+{delta} ₴ подорожчало"
        elif delta < 0:
            badge = f"{delta} ₴ дешевше"
        else:
            badge = "без змін"
        bars = "".join(
            f'<i style="height:{max(8, int((p["price"] or 0) / 8))}px" title="{p["price"]}"></i>'
            for p in row["series"][-12:]
        )
        cards.append(
            f"<article><h2>{escape(row['name'])}</h2>"
            f"<p class='price'>{row['price']} ₴</p>"
            f"<p class='badge'>{escape(badge)}</p>"
            f"<div class='chart'>{bars}</div></article>"
        )
    DASHBOARD.write_text(
        """<!doctype html><meta charset="utf-8"><title>Трекер цін</title>
<style>
body{font-family:Segoe UI,sans-serif;background:#0f1419;color:#eee;margin:0;padding:2rem}
h1{font-weight:600} .grid{display:grid;gap:1rem;grid-template-columns:repeat(auto-fit,minmax(240px,1fr))}
article{background:#1b232c;border-radius:16px;padding:1.2rem}
.price{font-size:2rem;margin:.2rem 0} .badge{opacity:.7}
.chart{display:flex;gap:4px;align-items:flex-end;height:80px;margin-top:1rem}
.chart i{flex:1;background:#3dd68c;border-radius:4px 4px 0 0}
</style>
<h1>Трекер цін · демо</h1>
<p>Навчальний дашборд. Знімок: """
        + now()
        + "</p><div class='grid'>"
        + "".join(cards)
        + "</div>",
        encoding="utf-8",
    )


def main() -> None:
    rows = snapshot()
    render(rows)
    print("Updated history.json and dashboard.html")
    for row in rows:
        print(f"  {row['name']}: {row['price']} UAH  delta={row['delta']}")


if __name__ == "__main__":
    main()
