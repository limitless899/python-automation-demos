# Бот збору заявок

Навчальне демо: клієнт пише боту ім’я → телефон → задачу. Все в SQLite, вигрузка в CSV.

Перевірка **без Telegram**:

```powershell
python bot.py --demo
```

Має надрукувати таблицю з 2 заявками і створити `leads.csv`.

Живий бот:

```powershell
set BOT_TOKEN=токен
python bot.py
```

У Telegram: `/start` → відповісти на 3 питання → `/export`.
