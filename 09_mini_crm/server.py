"""Міні-CRM у браузері: пошук, статуси, лічильники."""

from __future__ import annotations

import csv
import json
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent
CSV_PATH = ROOT / "leads.csv"
HOST, PORT = "127.0.0.1", 8765
STATUSES = ("new", "wait", "done")


def load_rows() -> list[dict[str, str]]:
    with CSV_PATH.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def save_rows(rows: list[dict[str, str]]) -> None:
    with CSV_PATH.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["name", "phone", "status", "task"])
        writer.writeheader()
        writer.writerows(rows)


def page(rows: list[dict[str, str]], query: str = "") -> bytes:
    q = query.lower().strip()
    shown = [
        (idx, r)
        for idx, r in enumerate(rows)
        if not q
        or q in (r.get("name") or "").lower()
        or q in (r.get("task") or "").lower()
        or q in (r.get("phone") or "")
    ]
    counts = {s: sum(1 for r in rows if r.get("status") == s) for s in STATUSES}
    body_rows = "".join(
        f"<tr><td>{escape(r['name'])}</td><td>{escape(r['phone'])}</td>"
        f"<td><a class='s {escape(r['status'])}' href='/status?i={idx}'>{escape(r['status'])}</a></td>"
        f"<td>{escape(r['task'])}</td></tr>"
        for idx, r in shown
    )
    html = f"""<!doctype html><html lang="uk"><meta charset="utf-8"><title>Mini CRM</title>
<style>
body{{font-family:Segoe UI,sans-serif;background:#070b14;color:#e8eefc;margin:0}}
header{{padding:1.5rem 2rem;background:#121a2e;border-bottom:1px solid #243152}}
.kpis{{display:flex;gap:.7rem;flex-wrap:wrap;margin:.8rem 0 0}}
.kpi{{background:#1a2444;border-radius:10px;padding:.35rem .7rem;font-size:.9rem}}
table{{width:100%;border-collapse:collapse}}
th,td{{padding:.7rem 1rem;border-bottom:1px solid #243152;text-align:left}}
.s{{padding:.15rem .5rem;border-radius:999px;font-size:.8rem;color:#fff;text-decoration:none}}
.new{{background:#3b82f6}} .done{{background:#10b981}} .wait{{background:#f59e0b;color:#111}}
form{{display:flex;gap:.5rem;flex-wrap:wrap;padding:1rem 2rem}}
input,button{{padding:.5rem .7rem;border-radius:8px;border:0}}
button{{background:#7c83ff;color:#fff;cursor:pointer}}
.muted{{color:#93a0c2}}
</style>
<header>
  <h1>Mini CRM</h1>
  <p class="muted">Локальний інструмент заявок. Клік по статусу — наступний крок. Навчальне демо.</p>
  <div class="kpis">
    <div class="kpi">усі {len(rows)}</div>
    <div class="kpi">new {counts['new']}</div>
    <div class="kpi">wait {counts['wait']}</div>
    <div class="kpi">done {counts['done']}</div>
  </div>
</header>
<form method="GET" action="/">
  <input name="q" value="{escape(query)}" placeholder="Пошук">
  <button>Знайти</button>
</form>
<form method="POST" action="/add">
  <input name="name" placeholder="Ім'я" required>
  <input name="phone" placeholder="Телефон" required>
  <input name="task" placeholder="Задача" required style="min-width:240px">
  <button>Додати</button>
</form>
<table><tr><th>Ім'я</th><th>Телефон</th><th>Статус</th><th>Задача</th></tr>{body_rows}</table>
"""
    return html.encode("utf-8")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt: str, *args) -> None:
        print(fmt % args)

    def _redirect(self, to: str = "/") -> None:
        self.send_response(302)
        self.send_header("Location", to)
        self.end_headers()

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length).decode("utf-8")
        q = parse_qs(raw)
        if parsed.path == "/add":
            name = (q.get("name") or [""])[0].strip()
            phone = (q.get("phone") or [""])[0].strip()
            task = (q.get("task") or [""])[0].strip()
            if name and phone and task:
                rows = load_rows()
                rows.append({"name": name, "phone": phone, "status": "new", "task": task})
                save_rows(rows)
        self._redirect()

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        rows = load_rows()
        q = parse_qs(parsed.query)
        if parsed.path == "/status":
            try:
                idx = int((q.get("i") or ["-1"])[0])
                if 0 <= idx < len(rows):
                    current = rows[idx].get("status") or "new"
                    pos = STATUSES.index(current) if current in STATUSES else 0
                    rows[idx]["status"] = STATUSES[(pos + 1) % len(STATUSES)]
                    save_rows(rows)
            except ValueError:
                pass
            self._redirect()
            return
        if parsed.path == "/api":
            payload = json.dumps(rows, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return
        query = (q.get("q") or [""])[0]
        body = page(rows, query)
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"Відкрий http://{HOST}:{PORT}")
    print("Зупинка: Ctrl+C")
    server.serve_forever()


if __name__ == "__main__":
    main()
