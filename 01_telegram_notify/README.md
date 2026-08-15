# Дайджест заказов → Telegram

Учебное демо: CSV → сводка и `digest.html`. Не клиентский кейс.

```powershell
python notify.py sample.csv
```

С отправкой в чат:

```powershell
$env:BOT_TOKEN="токен"
$env:CHAT_ID="твой_id"
python notify.py sample.csv
```
