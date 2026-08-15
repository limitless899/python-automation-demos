"""CSV продажів → HTML-звіт з KPI та стовпчиками + CSV для Excel."""

from __future__ import annotations

import csv
import sys
from collections import defaultdict
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SAMPLE = ROOT / "sales.csv"


def load(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def num(row: dict[str, str], key: str) -> float:
    try:
        return float(str(row.get(key) or "0").replace(",", "."))
    except ValueError:
        return 0.0


def summarize(rows: list[dict[str, str]]) -> tuple[dict[str, float], dict[str, float], float]:
    by_product: dict[str, float] = defaultdict(float)
    by_city: dict[str, float] = defaultdict(float)
    total = 0.0
    for row in rows:
        amount = num(row, "amount")
        total += amount
        by_product[row.get("product") or "—"] += amount
        by_city[row.get("city") or "—"] += amount
    return dict(by_product), dict(by_city), total


def bars(totals: dict[str, float]) -> str:
    peak = max(totals.values()) if totals else 1.0
    chunks = []
    for name, value in sorted(totals.items(), key=lambda kv: -kv[1]):
        width = max(6, int(value / peak * 100))
        chunks.append(
            f"<div class='bar'><span>{escape(name)}</span>"
            f"<i style='width:{width}%'></i><b>{value:.2f}</b></div>"
        )
    return "".join(chunks)


def write_html(path: Path, rows: list[dict[str, str]], products: dict[str, float], cities: dict[str, float], total: float) -> None:
    table = "".join(
        f"<tr><td>{escape(r.get('date',''))}</td><td>{escape(r.get('city',''))}</td>"
        f"<td>{escape(r.get('product',''))}</td><td>{escape(r.get('qty',''))}</td>"
        f"<td>{escape(r.get('amount',''))}</td></tr>"
        for r in rows
    )
    path.write_text(
        f"""<!doctype html><html lang="uk"><meta charset="utf-8"><title>Звіт продажів</title>
<style>
body{{font-family:Segoe UI,sans-serif;background:#070b14;color:#e8eefc;margin:0;padding:2rem}}
.kpis{{display:flex;gap:1rem;flex-wrap:wrap}}
.kpi{{background:#121a2e;border:1px solid #243152;border-radius:14px;padding:1rem 1.2rem;min-width:140px}}
.kpi b{{display:block;font-size:1.35rem}}
.bar{{display:grid;grid-template-columns:110px 1fr 80px;gap:.6rem;align-items:center;margin:.45rem 0}}
.bar i{{display:block;height:10px;background:#7c83ff;border-radius:99px}}
table{{width:100%;border-collapse:collapse;margin-top:1.2rem}}
th,td{{padding:.55rem .7rem;border-bottom:1px solid #243152;text-align:left}}
.muted{{color:#93a0c2}}
</style>
<h1>Звіт продажів</h1>
<p class="muted">Навчальне демо · {len(rows)} рядків</p>
<div class="kpis">
  <div class="kpi"><span>Виручка</span><b>{total:.2f}</b></div>
  <div class="kpi"><span>Товарів</span><b>{len(products)}</b></div>
  <div class="kpi"><span>Міст</span><b>{len(cities)}</b></div>
</div>
<h2>По товарах</h2>{bars(products)}
<h2>По містах</h2>{bars(cities)}
<table><tr><th>Дата</th><th>Місто</th><th>Товар</th><th>К-сть</th><th>Сума</th></tr>{table}</table>
""",
        encoding="utf-8",
    )


def write_csv(path: Path, products: dict[str, float]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["product", "amount"])
        for name, value in sorted(products.items()):
            writer.writerow([name, f"{value:.2f}"])


def main() -> None:
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else SAMPLE
    rows = load(src)
    products, cities, total = summarize(rows)
    write_html(ROOT / "report.html", rows, products, cities, total)
    write_csv(ROOT / "report.csv", products)
    print("Готово: report.html і report.csv")
    print(f"Виручка: {total:.2f}")
    for name, value in products.items():
        print(f"  {name}: {value:.2f}")


if __name__ == "__main__":
    main()
