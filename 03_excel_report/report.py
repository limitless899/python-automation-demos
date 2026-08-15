"""CSV → сводный HTML-отчёт (открывается в Excel и в браузере)."""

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


def summarize(rows: list[dict[str, str]]) -> dict[str, float]:
    totals: dict[str, float] = defaultdict(float)
    for row in rows:
        product = row.get("product") or "—"
        try:
            amount = float(str(row.get("amount") or "0").replace(",", "."))
        except ValueError:
            amount = 0.0
        totals[product] += amount
    return dict(totals)


def write_html(path: Path, totals: dict[str, float]) -> None:
    rows = "\n".join(
        f"<tr><td>{escape(name)}</td><td>{value:.2f}</td></tr>"
        for name, value in sorted(totals.items())
    )
    path.write_text(
        "<!doctype html><meta charset='utf-8'><title>Отчёт</title>"
        "<h1>Сумма по товарам</h1><table border='1' cellpadding='6'>"
        f"<tr><th>Товар</th><th>Сумма</th></tr>{rows}</table>",
        encoding="utf-8",
    )


def write_csv(path: Path, totals: dict[str, float]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["product", "amount"])
        for name, value in sorted(totals.items()):
            writer.writerow([name, f"{value:.2f}"])


def main() -> None:
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else SAMPLE
    totals = summarize(load(src))
    write_html(ROOT / "report.html", totals)
    write_csv(ROOT / "report.csv", totals)
    print("Готово: report.html и report.csv")
    for name, value in totals.items():
        print(f"  {name}: {value:.2f}")


if __name__ == "__main__":
    main()
