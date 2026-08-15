"""Telegram-бот збору заявок + SQLite. Режим --demo працює без токена."""

from __future__ import annotations

import argparse
import asyncio
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB = ROOT / "leads.db"
EXPORT = ROOT / "leads.csv"


def connect() -> sqlite3.Connection:
    db = sqlite3.connect(DB)
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT, phone TEXT, task TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    db.commit()
    return db


def add_lead(name: str, phone: str, task: str) -> None:
    db = connect()
    db.execute("INSERT INTO leads(name, phone, task) VALUES (?, ?, ?)", (name, phone, task))
    db.commit()
    db.close()


def export_csv() -> int:
    db = connect()
    rows = list(db.execute("SELECT id, name, phone, task, created_at FROM leads ORDER BY id"))
    db.close()
    with EXPORT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["id", "name", "phone", "task", "created_at"])
        writer.writerows(rows)
    return len(rows)


def demo() -> None:
    add_lead("Марина", "+380671112233", "Бот нагадувань про оплату")
    add_lead("Олег", "+380501234567", "Вигрузка замовлень з сайту в Excel")
    n = export_csv()
    print(f"Demo: {n} leads -> {EXPORT.name}")
    print(EXPORT.read_text(encoding="utf-8"))


async def run_bot(token: str) -> None:
    from aiogram import Bot, Dispatcher, F
    from aiogram.filters import Command, CommandStart
    from aiogram.fsm.context import FSMContext
    from aiogram.fsm.state import State, StatesGroup
    from aiogram.types import Message

    class Form(StatesGroup):
        name = State()
        phone = State()
        task = State()

    bot = Bot(token)
    dp = Dispatcher()

    @dp.message(CommandStart())
    async def start(message: Message, state: FSMContext) -> None:
        await state.set_state(Form.name)
        await message.answer("Ім'я замовника?")

    @dp.message(Form.name)
    async def got_name(message: Message, state: FSMContext) -> None:
        await state.update_data(name=message.text)
        await state.set_state(Form.phone)
        await message.answer("Телефон?")

    @dp.message(Form.phone)
    async def got_phone(message: Message, state: FSMContext) -> None:
        await state.update_data(phone=message.text)
        await state.set_state(Form.task)
        await message.answer("Коротко: що зробити?")

    @dp.message(Form.task)
    async def got_task(message: Message, state: FSMContext) -> None:
        data = await state.get_data()
        add_lead(data.get("name") or "", data.get("phone") or "", message.text or "")
        await state.clear()
        await message.answer("Заявку збережено. /export — CSV.")

    @dp.message(Command("export"))
    async def cmd_export(message: Message) -> None:
        n = export_csv()
        await message.answer(f"Заявок: {n}. Файл {EXPORT}")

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
        raise SystemExit("Немає BOT_TOKEN. Для перевірки без Telegram: python bot.py --demo")
    asyncio.run(run_bot(token))


if __name__ == "__main__":
    main()
