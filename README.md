# Long Term Rental Bot

Telegram-бот агентства долгосрочной аренды недвижимости (от 6 месяцев).
Каталог объектов, форма заявки, три языка (RU/EN/ES), уведомления владельцу.

## Запуск локально

1. Получите токен: напишите [@BotFather](https://t.me/BotFather) → `/newbot` → задайте имя и username → скопируйте токен.
2. Узнайте свой Telegram ID: напишите [@userinfobot](https://t.me/userinfobot).
3. Скопируйте `.env.example` в `.env` и вставьте `BOT_TOKEN` и `ADMIN_CHAT_ID`.
4. Установите зависимости: `pip install -r requirements.txt`
5. Запустите: `python main.py`

## Бесплатный деплой на Render

1. Запушьте проект в GitHub-репозиторий (`.env` в репозиторий не попадёт — он в `.gitignore`).
2. На [render.com](https://render.com) → New → Web Service → подключите репозиторий.
3. Render сам подхватит настройки из `render.yaml` (план Free). Останется ввести
   переменные `BOT_TOKEN` и `ADMIN_CHAT_ID`.
4. После деплоя скопируйте URL сервиса (вида `https://rental-bot-xxxx.onrender.com`).
5. Чтобы бот не засыпал: на [uptimerobot.com](https://uptimerobot.com) создайте бесплатный
   HTTP-монитор на этот URL с интервалом 5–10 минут.
6. Обновление: просто `git push` — Render передеплоит автоматически.

⚠️ Диск на Free-плане эфемерный: `bot.db` очищается при редеплое. Все заявки
дублируются админу в Telegram, поэтому для MVP это не критично.

Админ-команда: `/leads` — последние 10 заявок (только для `ADMIN_CHAT_ID`).
