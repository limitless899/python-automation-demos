"""Трекер цен: локальні вітрини → історія + дашборд."""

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
    drops = sum(1 for row in rows if (row["delta"] or 0) < 0)
    cards = []
    for row in rows:
        delta = row["delta"]
        if delta is None:
            badge, klass = "перший знімок", "flat"
        elif delta > 0:
            badge, klass = f"+{delta} UAH подорожчало", "up"
        elif delta < 0:
            badge, klass = f"{delta} UAH дешевше", "down"
        else:
            badge, klass = "без змін", "flat"
        peak = max((p["price"] or 0) for p in row["series"]) or 1
        bars = "".join(
            f'<i style="height:{max(10, int((p["price"] or 0) / peak * 72))}px" title="{p["price"]}"></i>'
            for p in row["series"][-14:]
        )
        cards.append(
            f"<article class='{klass}'><h2>{escape(row['name'])}</h2>"
            f"<p class='price'>{row['price']} <small>UAH</small></p>"
            f"<p class='badge'>{escape(badge)}</p>"
            f"<div class='chart'>{bars}</div></article>"
        )
    DASHBOARD.write_text(
        f"""<!doctype html><html lang="uk"><meta charset="utf-8"><title>Трекер цін</title>
<style>
body{{font-family:Segoe UI,sans-serif;background:#070b14;color:#e8eefc;margin:0;padding:2rem}}
.kpis{{display:flex;gap:1rem;flex-wrap:wrap;margin-bottom:1.2rem}}
.kpi{{background:#121a2e;border:1px solid #243152;border-radius:14px;padding:.8rem 1rem}}
.grid{{display:grid;gap:1rem;grid-template-columns:repeat(auto-fit,minmax(240px,1fr))}}
article{{background:#121a2e;border:1px solid #243152;border-radius:16px;padding:1.2rem}}
.price{{font-size:2rem;margin:.2rem 0}} .badge{{opacity:.8}}
.up .badge{{color:#fca5a5}} .down .badge{{color:#86efac}}
.chart{{display:flex;gap:4px;align-items:flex-end;height:80px;margin-top:1rem}}
.chart i{{flex:1;background:#7c83ff;border-radius:4px 4px 0 0}}
.muted{{color:#93a0c2}}
</style>
<h1>Трекер цін</h1>
<p class="muted">Навчальний дашборд · {now()}</p>
<div class="kpis">
  <div class="kpi">Товарів <b>{len(rows)}</b></div>
  <div class="kpi">Подешевшало <b>{drops}</b></div>
</div>
<div class="grid">{''.join(cards)}</div>
""",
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
