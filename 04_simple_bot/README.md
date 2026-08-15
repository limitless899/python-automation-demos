# Shop bot / Бот магазину

Educational demo (aiogram): catalog, FAQ, order form. Not a client case study.  
Навчальне демо (aiogram): каталог, FAQ, оформлення заявки. Це не кейс клієнта.

## English

Without Telegram:

```powershell
python bot.py --demo
```

**OK if:** the catalog lists three services; `preview.html` shows FAQ and sample orders.

Live bot:

```powershell
$env:BOT_TOKEN="token_from_BotFather"
python bot.py
```

In chat: `/start` → Catalog / FAQ / Order. `/cancel` resets the form.

## Українська

Без Telegram:

```powershell
python bot.py --demo
```

**Добре, якщо:** у каталозі три послуги; у `preview.html` є FAQ і зразки заявок.

Живий бот:

```powershell
$env:BOT_TOKEN="токен_від_BotFather"
python bot.py
```

У чаті: `/start` → Каталог / FAQ / Замовити. `/cancel` скидає анкету.
