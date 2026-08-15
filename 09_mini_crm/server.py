"""Міні-CRM у браузері: заявки з CSV, без фреймворків."""

from __future__ import annotations

import csv
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent
CSV_PATH = ROOT / "leads.csv"
HOST, PORT = "127.0.0.1", 8765


def load_rows() -> list[dict[str, str]]:
    with CSV_PATH.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def save_rows(rows: list[dict[str, str]]) -> None:
    with CSV_PATH.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["name", "phone", "status", "task"])
        writer.writeheader()
        writer.writerows(rows)


def page(rows: list[dict[str, str]]) -> bytes:
    body_rows = "".join(
        f"<tr><td>{r['name']}</td><td>{r['phone']}</td>"
        f"<td><span class='s {r['status']}'>{r['status']}</span></td>"
        f"<td>{r['task']}</td></tr>"
        for r in rows
    )
    html = f"""<!doctype html><meta charset="utf-8"><title>Mini CRM</title>
<style>
body{{font-family:Segoe UI,sans-serif;background:#0b1020;color:#e8eefc;margin:0}}
header{{padding:1.5rem 2rem;background:#121a33}}
table{{width:100%;border-collapse:collapse}}
th,td{{padding:.7rem 1rem;border-bottom:1px solid #2a355c;text-align:left}}
.s{{padding:.15rem .5rem;border-radius:999px;font-size:.8rem}}
.new{{background:#3b82f6}} .done{{background:#10b981}} .wait{{background:#f59e0b;color:#111}}
form{{display:flex;gap:.5rem;flex-wrap:wrap;padding:1rem 2rem}}
input,button{{padding:.5rem .7rem;border-radius:8px;border:0}}
button{{background:#6366f1;color:#fff;cursor:pointer}}
</style>
<header><h1>Mini CRM · демо</h1><p>Локальний інструмент для заявок. Не SaaS.</p></header>
<form method="GET" action="/add">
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

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        rows = load_rows()
        if parsed.path == "/add":
            q = parse_qs(parsed.query)
            name = (q.get("name") or [""])[0].strip()
            phone = (q.get("phone") or [""])[0].strip()
            task = (q.get("task") or [""])[0].strip()
            if name and phone and task:
                rows.append({"name": name, "phone": phone, "status": "new", "task": task})
                save_rows(rows)
            self.send_response(302)
            self.send_header("Location", "/")
            self.end_headers()
            return
        if parsed.path == "/api":
            payload = json.dumps(rows, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return
        body = page(rows)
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
