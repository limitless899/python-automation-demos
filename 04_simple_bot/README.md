# Shop bot

Educational demo (aiogram): catalog, FAQ, order form. Not a client case study.

Without Telegram:

```powershell
python bot.py --demo
```

**OK if:** catalog lists three services; `preview.html` opens with FAQ and sample orders.

Live bot:

```powershell
$env:BOT_TOKEN="token_from_BotFather"
python bot.py
```

In chat: `/start` → Catalog / FAQ / Order. `/cancel` resets the form.
