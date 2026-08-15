# Order digest → Telegram

Educational demo: CSV → summary text and `digest.html`. Not a client case study.

```powershell
python notify.py sample.csv
```

**OK if:** console shows 7 orders and total **15 640 UAH**; `digest.html` opens in a browser.

Send to Telegram (optional):

```powershell
$env:BOT_TOKEN="token"
$env:CHAT_ID="your_id"
python notify.py sample.csv
```
