"""Маленький бот: /start и повтор текста. Нужен BOT_TOKEN."""

from __future__ import annotations

import asyncio
import os

from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message


async def main() -> None:
    token = os.environ.get("BOT_TOKEN", "").strip()
    if not token:
        raise SystemExit("Задай BOT_TOKEN и запусти снова")
    bot = Bot(token)
    dp = Dispatcher()

    @dp.message(CommandStart())
    async def start(message: Message) -> None:
        await message.answer("Привет. Напиши что угодно — повторю.")

    @dp.message()
    async def echo(message: Message) -> None:
        await message.answer(message.text or "(пусто)")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
