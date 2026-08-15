# Как проверить портфолио локально

GitHub Pages не запускает Python. Кнопки «Перевірити» — только здесь:

```powershell
cd d:\vm_fr_bot\portfolio-lab
python serve.py
```

Браузер: http://127.0.0.1:8844

Или вручную из `d:\vm_fr_bot\portfolio`:

```powershell
python 01_telegram_notify/notify.py
python 02_site_monitor/monitor.py
python 03_excel_report/report.py
python 04_simple_bot/bot.py --demo
python 05_price_tracker/tracker.py
python 06_invoices/make_invoices.py
python 07_leads_bot/bot.py --demo
python 08_shop_parser/parse.py
python 09_mini_crm/server.py
```

Открой сгенерированные HTML: `digest.html`, `status.html`, `report.html`, `preview.html`, `dashboard.html`, `out/invoice-*.html`, `leads.html`, `catalog.html`.

Скрины для Hunt: дашборд цен, счёт, каталог, CRM, превью бота магазина.
