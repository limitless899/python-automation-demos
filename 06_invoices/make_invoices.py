"""Рахунки з JSON: друкований HTML A4."""

from __future__ import annotations

import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out"


def money(value: float) -> str:
    return f"{value:,.2f}".replace(",", " ").replace(".", ",")


def render_invoice(order: dict) -> str:
    lines = order["items"]
    total = sum(float(i["qty"]) * float(i["price"]) for i in lines)
    rows = "".join(
        f"<tr><td>{escape(i['name'])}</td><td>{i['qty']}</td>"
        f"<td>{money(float(i['price']))}</td>"
        f"<td>{money(float(i['qty']) * float(i['price']))}</td></tr>"
        for i in lines
    )
    return f"""<!doctype html><meta charset="utf-8"><title>Рахунок {escape(order['number'])}</title>
<style>
@page {{ size: A4; margin: 18mm; }}
body {{ font-family: Georgia, serif; color: #111; max-width: 800px; margin: 0 auto; padding: 24px; }}
h1 {{ margin: 0; font-size: 28px; }}
.muted {{ color: #555; }}
table {{ width: 100%; border-collapse: collapse; margin-top: 24px; }}
th, td {{ border-bottom: 1px solid #ddd; padding: 8px 6px; text-align: left; }}
td:nth-child(2), td:nth-child(3), td:nth-child(4), th:nth-child(2), th:nth-child(3), th:nth-child(4) {{ text-align: right; }}
.total {{ font-size: 20px; text-align: right; margin-top: 16px; }}
.stamp {{ margin-top: 40px; font-size: 13px; color: #444; }}
</style>
<p class="muted">Демо-рахунок · не податковий документ</p>
<h1>Рахунок {escape(order['number'])}</h1>
<p>Дата: {escape(order['date'])}<br>Замовник: {escape(order['client'])}<br>ІПН/ЄДРПОУ: {escape(order.get('tax_id', '—'))}</p>
<table>
<tr><th>Послуга</th><th>К-сть</th><th>Ціна</th><th>Сума</th></tr>
{rows}
</table>
<p class="total">Разом: <b>{money(total)} {escape(order.get('currency', 'UAH'))}</b></p>
<p class="stamp">Оплата на ФОП. Реквізити підставляються під замовника.</p>
"""


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for path in (ROOT / "orders").glob("*.json"):
        order = json.loads(path.read_text(encoding="utf-8"))
        html = render_invoice(order)
        target = OUT / f"invoice-{order['number']}.html"
        target.write_text(html, encoding="utf-8")
        print("OK", target.name)


if __name__ == "__main__":
    main()
