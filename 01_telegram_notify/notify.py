"""CSV заказов → дайджест в Telegram или HTML-превью. Учебное демо."""

from __future__ import annotations

import csv
import os
import sys
import urllib.parse
import urllib.request
from collections import defaultdict
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SAMPLE = ROOT / "sample.csv"
DIGEST = ROOT / "digest.html"


def send_telegram(token: str, chat_id: str, text: str) -> None:
    qs = urllib.parse.urlencode({"chat_id": chat_id, "text": text})
    url = f"https://api.telegram.org/bot{token}/sendMessage?{qs}"
    with urllib.request.urlopen(url, timeout=20) as response:
        if response.status >= 300:
            raise RuntimeError(f"Telegram HTTP {response.status}")


def load_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def money(value: float) -> str:
    return f"{value:,.0f}".replace(",", " ")


def stats(rows: list[dict[str, str]]) -> dict:
    by_status: dict[str, int] = defaultdict(int)
    by_city: dict[str, float] = defaultdict(float)
    total = 0.0
    paid = 0.0
    for row in rows:
        by_status[row.get("status") or "—"] += 1
        try:
            amount = float(str(row.get("amount") or "0").replace(",", "."))
        except ValueError:
            amount = 0.0
        total += amount
        by_city[row.get("city") or "—"] += amount
        if (row.get("status") or "") == "оплачено":
            paid += amount
    return {"by_status": dict(by_status), "by_city": dict(by_city), "total": total, "paid": paid}


def format_report(rows: list[dict[str, str]]) -> str:
    s = stats(rows)
    lines = [
        f"Замовлення: {len(rows)}",
        f"Сума: {money(s['total'])} UAH · оплачено {money(s['paid'])} UAH",
        "Статуси: " + ", ".join(f"{k} {v}" for k, v in s["by_status"].items()),
        "",
    ]
    for row in rows:
        lines.append(
            f"{row.get('order_id')} · {row.get('client')} · {row.get('city')} · "
            f"{row.get('amount')} · {row.get('status')}"
        )
    return "\n".join(lines)


def write_digest(rows: list[dict[str, str]]) -> None:
    s = stats(rows)
    body = "".join(
        f"<tr><td>{escape(r.get('order_id',''))}</td><td>{escape(r.get('client',''))}</td>"
        f"<td>{escape(r.get('city',''))}</td><td>{escape(r.get('qty',''))}</td>"
        f"<td>{escape(r.get('amount',''))}</td><td>{escape(r.get('status',''))}</td></tr>"
        for r in rows
    )
    cities = "".join(
        f"<li>{escape(city)} — {money(val)} UAH</li>" for city, val in sorted(s["by_city"].items())
    )
    DIGEST.write_text(
        f"""<!doctype html><html lang="uk"><meta charset="utf-8"><title>Дайджест замовлень</title>
<style>
body{{font-family:Segoe UI,sans-serif;background:#070b14;color:#e8eefc;margin:0;padding:2rem}}
.kpis{{display:flex;gap:1rem;flex-wrap:wrap}}
.kpi{{background:#121a2e;border:1px solid #243152;border-radius:14px;padding:1rem 1.2rem;min-width:140px}}
.kpi b{{display:block;font-size:1.4rem}}
table{{width:100%;border-collapse:collapse;margin-top:1.2rem;background:#121a2e;border-radius:12px;overflow:hidden}}
th,td{{padding:.65rem .8rem;border-bottom:1px solid #243152;text-align:left}}
.muted{{color:#93a0c2}}
</style>
<h1>Дайджест замовлень</h1>
<p class="muted">Навчальне демо. Джерело: sample.csv</p>
<div class="kpis">
  <div class="kpi"><span>Замовлень</span><b>{len(rows)}</b></div>
  <div class="kpi"><span>Сума</span><b>{money(s['total'])}</b></div>
  <div class="kpi"><span>Оплачено</span><b>{money(s['paid'])}</b></div>
</div>
<ul>{cities}</ul>
<table><tr><th>ID</th><th>Клієнт</th><th>Місто</th><th>К-сть</th><th>Сума</th><th>Статус</th></tr>{body}</table>
""",
        encoding="utf-8",
    )


def main() -> None:
    token = os.environ.get("BOT_TOKEN", "").strip()
    chat_id = os.environ.get("CHAT_ID", "").strip()
    csv_path = Path(sys.argv[1]) if len(sys.argv) > 1 else SAMPLE
    rows = load_rows(csv_path)
    text = format_report(rows)
    write_digest(rows)
    print(text)
    print(f"\nHTML: {DIGEST.name}")
    if token and chat_id:
        send_telegram(token, chat_id, text)
        print("Надіслано в Telegram.")
    else:
        print("Без BOT_TOKEN/CHAT_ID — лише прев'ю.")


if __name__ == "__main__":
    main()
