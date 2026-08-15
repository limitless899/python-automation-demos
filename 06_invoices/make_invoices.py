"""Рахунки з JSON: друкований HTML A4 з реквізитами."""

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
    subtotal = sum(float(i["qty"]) * float(i["price"]) for i in lines)
    vat_pct = float(order.get("vat_pct") or 0)
    vat = subtotal * vat_pct / 100
    total = subtotal + vat
    rows = "".join(
        f"<tr><td>{escape(i['name'])}</td><td>{i['qty']}</td>"
        f"<td>{money(float(i['price']))}</td>"
        f"<td>{money(float(i['qty']) * float(i['price']))}</td></tr>"
        for i in lines
    )
    return f"""<!doctype html><html lang="uk"><meta charset="utf-8"><title>Рахунок {escape(order['number'])}</title>
<style>
@page {{ size: A4; margin: 16mm; }}
body {{ font-family: Georgia, serif; color: #111; max-width: 820px; margin: 0 auto; padding: 28px; }}
.top {{ display: flex; justify-content: space-between; gap: 2rem; }}
h1 {{ margin: 0; font-size: 28px; }}
.muted {{ color: #555; font-size: 13px; }}
.box {{ background: #f4f6fb; padding: 12px 14px; border-radius: 8px; }}
table {{ width: 100%; border-collapse: collapse; margin-top: 24px; }}
th, td {{ border-bottom: 1px solid #ddd; padding: 9px 6px; text-align: left; }}
td:nth-child(2), td:nth-child(3), td:nth-child(4),
th:nth-child(2), th:nth-child(3), th:nth-child(4) {{ text-align: right; }}
.totals {{ margin-top: 16px; text-align: right; }}
.totals b {{ font-size: 20px; }}
.stamp {{ margin-top: 36px; font-size: 13px; color: #444; }}
</style>
<p class="muted">Демо-рахунок · не податковий документ</p>
<div class="top">
  <div>
    <h1>Рахунок {escape(order['number'])}</h1>
    <p>Дата: {escape(order['date'])}<br>Оплата до: {escape(order.get('due', '—'))}</p>
  </div>
  <div class="box">
    <b>{escape(order.get('seller', 'ФОП'))}</b><br>
    IBAN: {escape(order.get('iban', '—'))}
  </div>
</div>
<p>Замовник: <b>{escape(order['client'])}</b><br>
ІПН/ЄДРПОУ: {escape(order.get('tax_id', '—'))}<br>
Email: {escape(order.get('client_email', '—'))}</p>
<table>
<tr><th>Послуга</th><th>К-сть</th><th>Ціна</th><th>Сума</th></tr>
{rows}
</table>
<div class="totals">
  <div>Підсумок: {money(subtotal)} {escape(order.get('currency', 'UAH'))}</div>
  <div>ПДВ {vat_pct:.0f}%: {money(vat)}</div>
  <div>Разом: <b>{money(total)} {escape(order.get('currency', 'UAH'))}</b></div>
</div>
<p class="stamp">{escape(order.get('note', ''))}</p>
"""


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for path in (ROOT / "orders").glob("*.json"):
        order = json.loads(path.read_text(encoding="utf-8"))
        target = OUT / f"invoice-{order['number']}.html"
        target.write_text(render_invoice(order), encoding="utf-8")
        print("OK", target.name)


if __name__ == "__main__":
    main()
