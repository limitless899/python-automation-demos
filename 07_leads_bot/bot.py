"""Бот збору заявок + SQLite + HTML-дошка. --demo без токена."""

from __future__ import annotations

import argparse
import asyncio
import csv
import re
import sqlite3
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB = ROOT / "leads.db"
EXPORT = ROOT / "leads.csv"
BOARD = ROOT / "leads.html"
PHONE_RE = re.compile(r"^\+?\d[\d\s\-]{8,}$")


def connect() -> sqlite3.Connection:
    db = sqlite3.connect(DB)
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT, phone TEXT, task TEXT, source TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    cols = {row[1] for row in db.execute("PRAGMA table_info(leads)")}
    if "source" not in cols:
        db.execute("ALTER TABLE leads ADD COLUMN source TEXT")
    db.commit()
    return db


def add_lead(name: str, phone: str, task: str, source: str = "demo") -> None:
    db = connect()
    db.execute(
        "INSERT INTO leads(name, phone, task, source) VALUES (?, ?, ?, ?)",
        (name, phone, task, source),
    )
    db.commit()
    db.close()


def list_leads() -> list[tuple]:
    db = connect()
    rows = list(db.execute("SELECT id, name, phone, task, source, created_at FROM leads ORDER BY id"))
    db.close()
    return rows


def export_csv() -> int:
    rows = list_leads()
    with EXPORT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["id", "name", "phone", "task", "source", "created_at"])
        writer.writerows(rows)
    return len(rows)


def write_board() -> None:
    rows = list_leads()
    body = "".join(
        f"<tr><td>{r[0]}</td><td>{escape(str(r[1]))}</td><td>{escape(str(r[2]))}</td>"
        f"<td>{escape(str(r[3]))}</td><td>{escape(str(r[4] or ''))}</td></tr>"
        for r in rows
    )
    BOARD.write_text(
        f"""<!doctype html><html lang="uk"><meta charset="utf-8"><title>Ліди</title>
<style>
body{{font-family:Segoe UI,sans-serif;background:#070b14;color:#e8eefc;margin:0;padding:2rem}}
.kpi{{display:inline-block;background:#121a2e;border:1px solid #243152;border-radius:12px;padding:.7rem 1rem;margin-bottom:1rem}}
table{{width:100%;border-collapse:collapse;background:#121a2e}}
th,td{{padding:.6rem .75rem;border-bottom:1px solid #243152;text-align:left}}
.muted{{color:#93a0c2}}
</style>
<h1>Дошка заявок</h1>
<p class="muted">Навчальне демо бота лідів</p>
<div class="kpi">Заявок: <b>{len(rows)}</b></div>
<table><tr><th>#</th><th>Ім'я</th><th>Телефон</th><th>Задача</th><th>Джерело</th></tr>{body}</table>
""",
        encoding="utf-8",
    )


def demo() -> None:
    if DB.exists():
        DB.unlink()
    add_lead("Марина", "+380671112233", "Бот нагадувань про оплату", "telegram")
    add_lead("Олег", "+380501234567", "Вигрузка замовлень з сайту в Excel", "site")
    add_lead("Ірина", "+380931110000", "Парсер цін конкурента раз на день", "telegram")
    n = export_csv()
    write_board()
    print(f"Demo: {n} leads -> {EXPORT.name}, {BOARD.name}")
    print(EXPORT.read_text(encoding="utf-8"))


async def run_bot(token: str) -> None:
    from aiogram import Bot, Dispatcher
    from aiogram.filters import Command, CommandStart
    from aiogram.fsm.context import FSMContext
    from aiogram.fsm.state import State, StatesGroup
    from aiogram.types import FSInputFile, Message

    class Form(StatesGroup):
        name = State()
        phone = State()
        task = State()

    bot = Bot(token)
    dp = Dispatcher()

    @dp.message(CommandStart())
    async def start(message: Message, state: FSMContext) -> None:
        await state.set_state(Form.name)
        await message.answer("Заявка. Як до вас звертатись?")

    @dp.message(Command("cancel"))
    async def cancel(message: Message, state: FSMContext) -> None:
        await state.clear()
        await message.answer("Скасовано. /start — нова заявка.")

    @dp.message(Form.name)
    async def got_name(message: Message, state: FSMContext) -> None:
        name = (message.text or "").strip()
        if len(name) < 2:
            await message.answer("Ім'я занадто коротке.")
            return
        await state.update_data(name=name)
        await state.set_state(Form.phone)
        await message.answer("Телефон у форматі +380…")

    @dp.message(Form.phone)
    async def got_phone(message: Message, state: FSMContext) -> None:
        phone = (message.text or "").strip()
        if not PHONE_RE.match(phone):
            await message.answer("Не схоже на телефон. Приклад: +380671112233")
            return
        await state.update_data(phone=phone)
        await state.set_state(Form.task)
        await message.answer("Коротко: що зробити і який дедлайн?")

    @dp.message(Form.task)
    async def got_task(message: Message, state: FSMContext) -> None:
        data = await state.get_data()
        add_lead(data.get("name") or "", data.get("phone") or "", message.text or "", "telegram")
        export_csv()
        write_board()
        await state.clear()
        await message.answer("Заявку збережено. /export — CSV, /list — останні.")

    @dp.message(Command("list"))
    async def cmd_list(message: Message) -> None:
        rows = list_leads()[-5:]
        if not rows:
            await message.answer("Порожньо.")
            return
        text = "\n".join(f"{r[0]}. {r[1]} · {r[3]}" for r in rows)
        await message.answer(text)

    @dp.message(Command("export"))
    async def cmd_export(message: Message) -> None:
        n = export_csv()
        write_board()
        await message.answer_document(FSInputFile(EXPORT), caption=f"Заявок: {n}")

    await dp.start_polling(bot)


def main() -> None:
    import os

    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()
    if args.demo:
        demo()
        return
    token = os.environ.get("BOT_TOKEN", "").strip()
    if not token:
        raise SystemExit("Немає BOT_TOKEN. Для перевірки: python bot.py --demo")
    asyncio.run(run_bot(token))


if __name__ == "__main__":
    main()
