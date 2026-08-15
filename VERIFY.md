# Как проверить портфолио локально

GitHub Pages **не запускает** Python. Кнопки «Перевірити» — только здесь:

```powershell
cd d:\vm_fr_bot\portfolio-lab
python serve.py
```

Браузер: http://127.0.0.1:8844

Если открыть только `site/index.html` (двойной клик или Pages) — кнопок не будет. Это нормально.

Ниже — ручной запуск тех же скриптов.

```powershell
cd d:\vm_fr_bot\portfolio
```

---

### 01 CSV → Telegram

```powershell
cd 01_telegram_notify
python notify.py sample.csv
```

**Ок, если:** в консоли превью отчёта с «Заказ-101».  
С реальной отправкой: `$env:BOT_TOKEN="..."` и `$env:CHAT_ID="..."`, затем та же команда.

---

### 02 Монитор страницы

```powershell
cd 02_site_monitor
python monitor.py https://example.com
python monitor.py https://example.com
```

**Ок, если:** первый раз снимок, второй — без змін.

---

### 03 Отчёт CSV

```powershell
cd 03_excel_report
python report.py sales.csv
```

**Ок, если:** появились `report.html` и `report.csv` (их не коммить). Кава ≈ 200.50.

---

### 04 Echo-бот

Нужен токен BotFather и `pip install -r requirements.txt` из корня портфолио.

```powershell
cd 04_simple_bot
$env:BOT_TOKEN="123:ABC"
python bot.py
```

**Ок, если:** бот отвечает на `/start` и повторяет текст.

---

### 05 Трекер цен (лучший скрин)

```powershell
cd 05_price_tracker
python tracker.py
python tracker.py
```

Открой `dashboard.html` в браузере (файл в `.gitignore`).

**Ок, если:** три карточки, кава 420. Поменяй в `fixtures/coffee.html` `420` на `390`, запусти ещё раз — бейдж «дешевше».

---

### 06 Счета

```powershell
cd 06_invoices
python make_invoices.py
```

Открой `out/invoice-2026-014.html`.

**Ок, если:** два HTML в `out/`, в 014 сумма **5 700,00 UAH**. HTML из `out/` не коммить.

---

### 07 Бот заявок (без Telegram)

```powershell
cd 07_leads_bot
python bot.py --demo
```

**Ок, если:** в консоли Марина и Олег, файл `leads.csv` (не коммить).

Живой бот: `$env:BOT_TOKEN="..."` → `python bot.py`.

---

### 08 Парсер витрины

```powershell
cd 08_shop_parser
python parse.py
```

Открой `catalog.html` (не коммить).

**Ок, если:** 4 товара, клавиатура `SKU-102` нет в наличии.

---

### 09 Mini CRM

```powershell
cd 09_mini_crm
python server.py
```

Браузер: [http://127.0.0.1:8765](http://127.0.0.1:8765)

**Ок, если:** три заявки в таблице. Добавь четвёртую формой — она остаётся после обновления. Стоп: `Ctrl+C`.

---

Скрины для Freelancehunt: **05 dashboard**, **06 счёт**, **08 каталог**, **09 CRM**.
