# MoiProfil — начальная сборка для Render

Это стартовый проект, который размещает извлечённый веб-интерфейс и проверяет Telegram Mini App `initData` на сервере.

## Важно о возможностях

Текущий интерфейс ожидает действия `save`, `removePhoto`, `story`, `channel`, `dialogs`, `messages` и `send`. В этой стартовой сборке они намеренно возвращают понятное сообщение `501`: обычный Telegram Bot API не позволяет боту менять личные имя, username, bio или аватар пользователя. Функции бизнес-переписки требуют отдельного Telegram Business connection и соответствующих разрешений. Не вводите в приложение пароль или код входа от Telegram и не используйте сторонние user-session файлы.

## Render

- Runtime: Python 3
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
- Environment variable: `BOT_TOKEN` — токен бота из BotFather (добавить только в Render Environment, не в GitHub).

Health check: `/health`
