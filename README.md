# Python automation demos

Small Python examples: Telegram bots, CSV reports, page monitors, shop parsers, invoices, a local mini-CRM.

Site: https://limitless899.github.io/python-automation-demos/

## Demos

| Folder | What it does |
|---|---|
| [01_telegram_notify](01_telegram_notify) | Order digest from CSV, optional Telegram send |
| [02_site_monitor](02_site_monitor) | Watch pages and show what changed |
| [03_excel_report](03_excel_report) | Sales report with totals and HTML bars |
| [04_simple_bot](04_simple_bot) | Shop bot: catalog, FAQ, order form |
| [05_price_tracker](05_price_tracker) | Price history dashboard |
| [06_invoices](06_invoices) | JSON → printable A4 invoice |
| [07_leads_bot](07_leads_bot) | Lead intake bot + SQLite |
| [08_shop_parser](08_shop_parser) | Parse a shop HTML page into a catalog |
| [09_mini_crm](09_mini_crm) | Local leads table in the browser |

## Run

Python 3.11+. Most scripts need no extra packages.

```powershell
git clone https://github.com/limitless899/python-automation-demos.git
cd python-automation-demos
python 03_excel_report/report.py
python 04_simple_bot/bot.py --demo
python 08_shop_parser/parse.py
```

Each folder has a short README. Bots 04 and 07 with a live Telegram token:

```powershell
pip install -r requirements.txt
```
