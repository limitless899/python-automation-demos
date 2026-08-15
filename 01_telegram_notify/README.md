# Order digest / Дайджест замовлень

Educational demo: CSV → summary and `digest.html`. Not a client case study.  
Навчальне демо: CSV → зведення і `digest.html`. Це не кейс клієнта.

## English

```powershell
python notify.py sample.csv
```

**OK if:** the console shows **7** orders and **15 640 UAH**; `digest.html` opens in a browser.

Optional send to Telegram:

```powershell
$env:BOT_TOKEN="token"
$env:CHAT_ID="your_chat_id"
python notify.py sample.csv
```

## Українська

```powershell
python notify.py sample.csv
```

**Добре, якщо:** у консолі **7** замовлень і **15 640 UAH**; файл `digest.html` відкривається в браузері.

Надсилання в Telegram (за бажанням):

```powershell
$env:BOT_TOKEN="токен"
$env:CHAT_ID="id_чату"
python notify.py sample.csv
```
