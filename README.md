# Python automation demos

Учебные скрипты на Python: Telegram-боты, CSV/Excel, мониторинг страниц, парсер витрины, счета, mini-CRM.

Это **не кейсы клиентов**. Так и написано в каждом README. На фрилансе можно показать код и сказать: «вот как я решаю такие задачи; живой черновик под ваш ТЗ сделаю сегодня».

**Сайт (GitHub Pages):** после публикации будет  
`https://limitless899.github.io/python-automation-demos/`

Замени `limitless899` в [`site/config.js`](site/config.js) и в этом README.

## Что внутри

| Папка | Задача |
|---|---|
| [`01_telegram_notify`](01_telegram_notify) | CSV → отчёт в Telegram (или превью в консоль) |
| [`02_site_monitor`](02_site_monitor) | Изменилась ли страница (хеш HTML) |
| [`03_excel_report`](03_excel_report) | CSV → HTML/CSV отчёт для Excel |
| [`04_simple_bot`](04_simple_bot) | Echo-бот на aiogram |
| [`05_price_tracker`](05_price_tracker) | Трекер цен + дашборд |
| [`06_invoices`](06_invoices) | JSON → печатный счёт A4 |
| [`07_leads_bot`](07_leads_bot) | Бот заявок + SQLite (`--demo` без Telegram) |
| [`08_shop_parser`](08_shop_parser) | HTML витрины → JSON + каталог |
| [`09_mini_crm`](09_mini_crm) | Локальная таблица заявок в браузере |
| [`site/`](site) | Эта лендинг-страница для GitHub Pages |

Как запустить каждый скрипт вручную: [`VERIFY.md`](VERIFY.md).

## Запуск у себя

Нужен [Python 3.11+](https://www.python.org/downloads/). Большинство демо — стандартная библиотека, `pip` не нужен.

```powershell
git clone https://github.com/limitless899/python-automation-demos.git
cd python-automation-demos
python 03_excel_report/report.py 03_excel_report/sales.csv
python 08_shop_parser/parse.py
python 09_mini_crm/server.py
```

Живые боты 04 и 07:

```powershell
pip install -r requirements.txt
```

Кнопки «Перевірити» на сайте **на GitHub Pages не работают** (браузер не запускает Python). Это нормально: Pages отдаёт только HTML.

## Для заказчика

- Стек: Python 3, иногда aiogram 3.
- Без секретов в репозитории. Токены — только у себя в переменных среды.
- Готов взять узкую задачу на часы: парсер, выгрузка, уведомление, простой бот.

На фрилансе в «О себе» достаточно той же формулировки, что в начале этого README, плюс ссылка на репозиторий.
