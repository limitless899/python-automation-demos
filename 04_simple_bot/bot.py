"""Бот магазину послуг: каталог, FAQ, заявка. --demo працює без Telegram."""

from __future__ import annotations

import argparse
import json
import os
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CATALOG = ROOT / "catalog.json"
ORDERS = ROOT / "orders.json"
PREVIEW = ROOT / "preview.html"

FAQ = [
    ("Скільки триває чернетка?", "Зазвичай кілька годин після зрозумілого ТЗ."),
    ("Чи потрібен дизайн?", "Ні. Роблю робочий скрипт і короткий звіт, як запустити."),
    ("Як оплата?", "50% після демо, решта після здачі. Рахунок ФОП."),
]


def load_catalog() -> list[dict]:
    return json.loads(CATALOG.read_text(encoding="utf-8"))


def load_orders() -> list[dict]:
    if not ORDERS.exists():
        return []
    return json.loads(ORDERS.read_text(encoding="utf-8"))


def save_orders(rows: list[dict]) -> None:
    ORDERS.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")


def money(value: float) -> str:
    return f"{value:,.0f}".replace(",", " ")


def catalog_text() -> str:
    lines = ["Послуги:"]
    for item in load_catalog():
        lines.append(f"• {item['title']} — {money(item['price'])} UAH\n  {item['blurb']}")
    return "\n".join(lines)


def faq_text() -> str:
    return "\n\n".join(f"{q}\n{a}" for q, a in FAQ)


def add_order(name: str, phone: str, service: str) -> int:
    rows = load_orders()
    rows.append({"name": name, "phone": phone, "service": service})
    save_orders(rows)
    return len(rows)


def write_preview() -> None:
    cards = "".join(
        f"<article><b>{escape(i['title'])}</b><p>{money(i['price'])} UAH</p>"
        f"<p class='muted'>{escape(i['blurb'])}</p></article>"
        for i in load_catalog()
    )
    faq = "".join(f"<dt>{escape(q)}</dt><dd>{escape(a)}</dd>" for q, a in FAQ)
    orders = load_orders()
    order_rows = "".join(
        f"<tr><td>{escape(o['name'])}</td><td>{escape(o['phone'])}</td>"
        f"<td>{escape(o['service'])}</td></tr>"
        for o in orders
    ) or "<tr><td colspan='3'>Поки порожньо</td></tr>"
    PREVIEW.write_text(
        f"""<!doctype html><html lang="uk"><meta charset="utf-8"><title>Бот магазину</title>
<style>
body{{font-family:Segoe UI,sans-serif;background:#070b14;color:#e8eefc;margin:0;padding:2rem}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:1rem}}
article{{background:#121a2e;border:1px solid #243152;border-radius:14px;padding:1rem}}
.muted{{color:#93a0c2}} dt{{margin-top:1rem;font-weight:650}} dd{{margin:.2rem 0 0;color:#93a0c2}}
table{{width:100%;border-collapse:collapse;margin-top:1rem}} th,td{{padding:.5rem;border-bottom:1px solid #243152;text-align:left}}
.phone{{background:#1a2444;border-radius:16px;padding:1rem 1.1rem;max-width:360px;margin:1rem 0}}
</style>
<h1>Бот магазину послуг</h1>
<p class="muted">Навчальне демо. У Telegram: /start → Каталог / FAQ / Замовити.</p>
<div class="phone">
  <b>Діалог</b>
  <p>Бот: Вітаю. Оберіть дію на клавіатурі.</p>
  <p>Клієнт: Замовити → Парсер вітрини → Марина → +380671112233</p>
  <p>Бот: Заявку збережено. Номер #{max(1, len(orders))}.</p>
</div>
<h2>Каталог</h2>
<div class="grid">{cards}</div>
<h2>FAQ</h2>
<dl>{faq}</dl>
<h2>Заявки</h2>
<table><tr><th>Ім'я</th><th>Телефон</th><th>Послуга</th></tr>{order_rows}</table>
""",
        encoding="utf-8",
    )


def demo() -> None:
    if not load_orders():
        add_order("Марина", "+380671112233", "Парсер вітрини")
        add_order("Олег", "+380501234567", "Бот сповіщень")
    write_preview()
    print(catalog_text())
    print("\n" + faq_text())
    print(f"\nЗаявок: {len(load_orders())} -> {PREVIEW.name}")


async def run_bot(token: str) -> None:
    from aiogram import Bot, Dispatcher, F
    from aiogram.filters import Command, CommandStart
    from aiogram.fsm.context import FSMContext
    from aiogram.fsm.state import State, StatesGroup
    from aiogram.types import KeyboardButton, Message, ReplyKeyboardMarkup, ReplyKeyboardRemove

    class Form(StatesGroup):
        service = State()
        name = State()
        phone = State()

    kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Каталог"), KeyboardButton(text="FAQ")],
            [KeyboardButton(text="Замовити"), KeyboardButton(text="Мої заявки")],
        ],
        resize_keyboard=True,
    )

    bot = Bot(token)
    dp = Dispatcher()

    @dp.message(CommandStart())
    async def start(message: Message, state: FSMContext) -> None:
        await state.clear()
        await message.answer(
            "Вітаю. Це демо-бот магазину послуг: каталог, FAQ і заявка.\nОберіть дію.",
            reply_markup=kb,
        )

    @dp.message(Command("cancel"))
    async def cancel(message: Message, state: FSMContext) -> None:
        await state.clear()
        await message.answer("Скасовано.", reply_markup=kb)

    @dp.message(F.text == "Каталог")
    async def show_catalog(message: Message) -> None:
        await message.answer(catalog_text(), reply_markup=kb)

    @dp.message(F.text == "FAQ")
    async def show_faq(message: Message) -> None:
        await message.answer(faq_text(), reply_markup=kb)

    @dp.message(F.text == "Мої заявки")
    async def my_orders(message: Message) -> None:
        mine = [o for o in load_orders() if str(o.get("user_id")) == str(message.from_user.id)]
        if not mine:
            await message.answer("Заявок ще немає. Натисніть «Замовити».", reply_markup=kb)
            return
        text = "\n".join(f"• {o['service']} — {o['name']}, {o['phone']}" for o in mine)
        await message.answer(text, reply_markup=kb)

    @dp.message(F.text == "Замовити")
    async def begin_order(message: Message, state: FSMContext) -> None:
        titles = [i["title"] for i in load_catalog()]
        await state.set_state(Form.service)
        await message.answer(
            "Яку послугу?\n" + "\n".join(f"• {t}" for t in titles),
            reply_markup=ReplyKeyboardMarkup(
                keyboard=[[KeyboardButton(text=t)] for t in titles] + [[KeyboardButton(text="Скасувати")]],
                resize_keyboard=True,
            ),
        )

    @dp.message(Form.service)
    async def got_service(message: Message, state: FSMContext) -> None:
        if message.text == "Скасувати":
            await state.clear()
            await message.answer("Скасовано.", reply_markup=kb)
            return
        titles = {i["title"] for i in load_catalog()}
        if message.text not in titles:
            await message.answer("Оберіть послугу з кнопок.")
            return
        await state.update_data(service=message.text)
        await state.set_state(Form.name)
        await message.answer("Ваше ім'я?", reply_markup=ReplyKeyboardRemove())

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
        phone = (message.text or "").replace(" ", "")
        digits = "".join(ch for ch in phone if ch.isdigit())
        if len(digits) < 10:
            await message.answer("Схоже, це не телефон. Спробуйте ще раз або /cancel.")
            return
        data = await state.get_data()
        rows = load_orders()
        rows.append(
            {
                "name": data.get("name") or "",
                "phone": phone,
                "service": data.get("service") or "",
                "user_id": message.from_user.id if message.from_user else None,
            }
        )
        save_orders(rows)
        write_preview()
        await state.clear()
        await message.answer(f"Заявку збережено. Номер #{len(rows)}. Дякую.", reply_markup=kb)

    await dp.start_polling(bot)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()
    if args.demo:
        demo()
        return
    token = os.environ.get("BOT_TOKEN", "").strip()
    if not token:
        raise SystemExit("Немає BOT_TOKEN. Без Telegram: python bot.py --demo")
    import asyncio

    asyncio.run(run_bot(token))


if __name__ == "__main__":
    main()
