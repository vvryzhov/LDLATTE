# WB Creator Analytics

Система аналитики для креаторов Wildberries: Telegram-бот для авторов роликов, REST API на FastAPI, фоновые задачи Celery, админка на Next.js и PostgreSQL.

## Быстрый старт (Docker Compose)

Требования: Docker и Docker Compose.

1. Скопируйте переменные окружения:

   ```bash
   cp .env.example .env
   ```

   Задайте `JWT_SECRET`, `BOT_API_TOKEN` и при необходимости `TELEGRAM_BOT_TOKEN`.

2. Сборка и запуск:

   ```bash
   docker compose up --build -d
   ```

3. Дождитесь миграций Alembic (entrypoint сервиса `backend`) и создайте первого администратора:

   ```bash
   docker compose exec backend python -m scripts.create_admin
   ```

   По умолчанию создаётся пользователь `admin@example.com` / `change-me-now`. Переопределите через переменные `ADMIN_EMAIL` и `ADMIN_PASSWORD`.

4. Откройте интерфейс:

   - Через Nginx: **http://localhost:8080** (прокси на фронтенд и `/api/*` на backend).
   - Вход в админку: страница `/login`, затем разделы Dashboard, креаторы, ролики, модерация и т.д.

5. Telegram-бот: задайте `TELEGRAM_BOT_TOKEN` в `.env`, перезапустите сервис `bot`. Бот обращается к backend по внутреннему адресу и заголовку `X-Bot-Token` (значение `BOT_API_TOKEN`).

## Архитектура сервисов

| Сервис    | Назначение                                      |
|-----------|--------------------------------------------------|
| `nginx`   | Прокси: `/` → Next.js, `/api/` → FastAPI        |
| `frontend`| Next.js 14 (админка, JWT в `localStorage`)      |
| `backend` | FastAPI, REST `/api/v1/...`                     |
| `worker`  | Celery worker (WB sync, экспорт, уведомления)   |
| `beat`    | Celery Beat (расписание ночной WB, утренний экспорт) |
| `postgres`| PostgreSQL                                      |
| `redis`   | Брокер Celery и кэш                             |
| `bot`     | aiogram 3, сценарии регистрации и роликов       |

## API (префикс `/api/v1`)

Основные группы:

- `POST /auth/login`, `POST /auth/refresh`, `GET /auth/me`
- CRUD креаторов, роликов, продуктов (артикулов)
- `GET /analytics/summary`, `/analytics/creators`, `/analytics/videos`, `/analytics/products`
- `POST /integrations/wb/check`, `/integrations/wb/sync`, `GET /integrations/wb/status`
- `POST /export/google-sheets`, `GET /export/status`
- Внутренние маршруты бота: `/bot/register`, `/bot/videos`, `/bot/creators/{telegram_id}/videos`, `/bot/creators/{telegram_id}/stats` (требуется `X-Bot-Token`)

Swagger UI: **http://localhost:8000/docs** (порт backend проброшен в `docker-compose.yml`).

## Интеграция WB Seller API

Реализован каркас в `backend/app/services/wb_client.py` и ежедневная задача `sync_wb_stats_daily`. Токен хранится в таблице `settings` (ключ `wb_api_token`), задаётся через `POST /integrations/wb/check` (роль admin). Подставьте реальные endpoint'ы и разбор JSON из [документации Wildberries](https://openapi.wildberries.ru/).

## Google Sheets

Экспорт готовит структуру листов в `google_sheets_export.py`. Укажите JSON сервисного аккаунта и ID таблицы в переменных окружения backend (`GOOGLE_SHEETS_CREDENTIALS_JSON`, `GOOGLE_SHEETS_SPREADSHEET_ID` в `Settings` или расширьте `config.py`).

## Резервное копирование БД

Скрипт `backend/scripts/backup_db.sh` вызывает `pg_dump` (пример для контейнера PostgreSQL).

## Разработка без Docker

Backend:

```bash
cd backend
pip install -r requirements.txt
set DATABASE_URL_SYNC=postgresql+psycopg2://...
alembic upgrade head
uvicorn app.main:app --reload
```

Фронтенд:

```bash
cd frontend
npm install
set NEXT_PUBLIC_API_URL=http://localhost:8000
npm run dev
```

## Лицензия и ответственность

Код предоставляется как каркас под ваше ТЗ. Интеграции с внешними API и политики хранения персональных данных необходимо согласовать с юридической службой и правилами платформ.
