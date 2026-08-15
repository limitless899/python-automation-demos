"""CSV → сообщение в Telegram. Нужен BOT_TOKEN и CHAT_ID в окружении."""

from __future__ import annotations

import csv
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SAMPLE = ROOT / "sample.csv"


def send_telegram(token: str, chat_id: str, text: str) -> None:
    qs = urllib.parse.urlencode({"chat_id": chat_id, "text": text})
    url = f"https://api.telegram.org/bot{token}/sendMessage?{qs}"
    with urllib.request.urlopen(url, timeout=20) as response:
        if response.status >= 300:
            raise RuntimeError(f"Telegram HTTP {response.status}")


def load_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def format_report(rows: list[dict[str, str]]) -> str:
    lines = [f"Отчёт: {len(rows)} строк"]
    for row in rows[:15]:
        lines.append(" · ".join(f"{k}={v}" for k, v in row.items()))
    if len(rows) > 15:
        lines.append(f"… и ещё {len(rows) - 15}")
    return "\n".join(lines)


def main() -> None:
    token = os.environ.get("BOT_TOKEN", "").strip()
    chat_id = os.environ.get("CHAT_ID", "").strip()
    csv_path = Path(sys.argv[1]) if len(sys.argv) > 1 else SAMPLE
    if not token or not chat_id:
        print("Задай BOT_TOKEN и CHAT_ID. Пример:")
        print("  set BOT_TOKEN=123:ABC")
        print("  set CHAT_ID=512345678")
        print("  python notify.py sample.csv")
        print("\nПревью без отправки:\n")
        print(format_report(load_rows(csv_path)))
        return
    send_telegram(token, chat_id, format_report(load_rows(csv_path)))
    print("Отправлено.")


if __name__ == "__main__":
    main()
