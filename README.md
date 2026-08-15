# Python automation demos

Educational examples: Telegram bots, CSV reports, page monitors, parsers, invoices, and a local mini-CRM.

[Website](https://limitless899.github.io/python-automation-demos/) · language switch: **UA | EN**

These are **open-source training demos**, not commercial client work.

Навчальні приклади: Telegram-боти, звіти з CSV, моніторинг сторінок, парсери, рахунки та локальна mini-CRM.

[Сайт](https://limitless899.github.io/python-automation-demos/) · перемикач мови: **UA | EN**

Це **відкриті навчальні демо**, а не комерційні кейси клієнтів.

## Demos / Демо

| Folder / Папка | English | Українська |
|---|---|---|
| [01_telegram_notify](01_telegram_notify) | Order digest from CSV, optional Telegram send | Дайджест замовлень з CSV, за бажанням — у Telegram |
| [02_site_monitor](02_site_monitor) | Watch pages and show what changed | Сторож сторінок: змінилось чи ні |
| [03_excel_report](03_excel_report) | Sales report with totals and bars | Звіт продажів із підсумками та стовпчиками |
| [04_simple_bot](04_simple_bot) | Shop bot: catalog, FAQ, order form | Бот магазину: каталог, FAQ, заявка |
| [05_price_tracker](05_price_tracker) | Price history dashboard | Трекер цін і дашборд |
| [06_invoices](06_invoices) | JSON → printable A4 invoice | JSON → друкований рахунок A4 |
| [07_leads_bot](07_leads_bot) | Lead intake bot + SQLite | Бот заявок + SQLite |
| [08_shop_parser](08_shop_parser) | Parse a shop page into a catalog | Парсер вітрини → каталог |
| [09_mini_crm](09_mini_crm) | Local leads table in the browser | Таблиця заявок у браузері |

## English

Needs [Python 3.11+](https://www.python.org/downloads/). Most scripts use the standard library only.

```powershell
git clone https://github.com/limitless899/python-automation-demos.git
cd python-automation-demos
python 03_excel_report/report.py
python 04_simple_bot/bot.py --demo
python 08_shop_parser/parse.py
```

Each folder has its own README. Live Telegram bots (04 and 07, without `--demo`) need:

```powershell
pip install -r requirements.txt
```

Set `BOT_TOKEN` (and `CHAT_ID` for demo 01) in the environment. Do not put tokens in the repository.

## Українська

Потрібен [Python 3.11+](https://www.python.org/downloads/). Більшість скриптів працює лише зі стандартною бібліотекою.

```powershell
git clone https://github.com/limitless899/python-automation-demos.git
cd python-automation-demos
python 03_excel_report/report.py
python 04_simple_bot/bot.py --demo
python 08_shop_parser/parse.py
```

У кожній папці є свій README. Живі Telegram-боти (04 і 07, без `--demo`) потребують:

```powershell
pip install -r requirements.txt
```

Токен задайте в змінних середовища: `BOT_TOKEN` (для демо 01 ще `CHAT_ID`). Токени в репозиторій не кладіть.
