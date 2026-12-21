import hashlib
import hmac
import json
import os
import time
from urllib.parse import parse_qsl

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse

BOT_TOKEN = os.getenv('BOT_TOKEN', '')
app = FastAPI(title='MoiProfil')


def verify_init_data(init_data: str) -> dict:
    if not BOT_TOKEN:
        raise HTTPException(503, 'На сервере не задан BOT_TOKEN в переменных окружения Render.')
    if not init_data:
        raise HTTPException(401, 'Откройте приложение через кнопку Telegram-бота.')
    data = dict(parse_qsl(init_data, keep_blank_values=True))
    received_hash = data.pop('hash', None)
    if not received_hash:
        raise HTTPException(401, 'В Telegram initData отсутствует hash.')
    check_string = '\n'.join(f'{k}={v}' for k, v in sorted(data.items()))
    secret_key = hmac.new(b'WebAppData', BOT_TOKEN.encode(), hashlib.sha256).digest()
    calculated = hmac.new(secret_key, check_string.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(calculated, received_hash):
        raise HTTPException(401, 'Проверка Telegram initData не пройдена.')
    auth_date = int(data.get('auth_date', '0') or 0)
    if not auth_date or abs(time.time() - auth_date) > 86400:
        raise HTTPException(401, 'Данные авторизации устарели. Закройте и снова откройте приложение.')
    try:
        return json.loads(data.get('user', '{}'))
    except json.JSONDecodeError:
        raise HTTPException(400, 'Не удалось прочитать данные пользователя Telegram.')


@app.get('/')
async def home():
    return FileResponse('index.html')


@app.get('/health')
async def health():
    return {'ok': True, 'service': 'MoiProfil'}


@app.post('/api')
async def api(request: Request):
    try:
        body = await request.json()
    except Exception:
        raise HTTPException(400, 'Ожидается JSON-запрос.')
    user = verify_init_data(str(body.get('initData', '')))
    action = body.get('action')

    if action == 'load':
        # Telegram Bot API does not expose a user's personal profile-editing methods.
        # Business features require a separately authorized Business connection.
        profile = {
            'id': user.get('id'),
            'first_name': user.get('first_name', ''),
            'last_name': user.get('last_name', ''),
            'username': user.get('username', ''),
            'photo_url': user.get('photo_url', ''),
        }
        return {
            'profile': profile,
            'connected': False,
            'rights': {
                'can_edit_name': False,
                'can_edit_username': False,
                'can_edit_bio': False,
                'can_edit_profile_photo': False,
            },
        }

    if action in {'save', 'removePhoto', 'story', 'channel', 'dialogs', 'messages', 'send'}:
        raise HTTPException(
            501,
            'Эта функция пока не подключена. Обычный токен Telegram-бота не даёт права менять личный профиль пользователя. Для бизнес-чатов требуется отдельное подключение Telegram Business и поддерживаемые Bot API права.',
        )

    raise HTTPException(400, 'Неизвестная команда приложения.')
