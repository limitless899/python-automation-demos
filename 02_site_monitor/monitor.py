"""Проверка, изменилась ли страница. Снимок хеша хранится рядом со скриптом."""

from __future__ import annotations

import hashlib
import json
import sys
import urllib.request
from pathlib import Path

STATE = Path(__file__).resolve().parent / "last_hash.json"


def page_hash(url: str) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": "portfolio-monitor/1.0"})
    with urllib.request.urlopen(request, timeout=25) as response:
        body = response.read()
    return hashlib.sha256(body).hexdigest()


def main() -> None:
    url = sys.argv[1] if len(sys.argv) > 1 else "https://example.com"
    digest = page_hash(url)
    prev = {}
    if STATE.exists():
        prev = json.loads(STATE.read_text(encoding="utf-8"))
    old = prev.get(url)
    STATE.write_text(json.dumps({**prev, url: digest}, indent=2), encoding="utf-8")
    if old is None:
        print(f"Первый снимок {url}\n{digest}")
    elif old == digest:
        print("Без изменений")
    else:
        print("Страница изменилась")
        print(f"было: {old}\nстало: {digest}")


if __name__ == "__main__":
    main()
