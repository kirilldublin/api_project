# llm-p — FastAPI · JWT · SQLite · OpenRouter

Серверное приложение на **FastAPI**, предоставляющее защищённый API для общения с
большой языковой моделью (LLM) через сервис **OpenRouter**. Реализованы аутентификация
и авторизация на **JWT**, хранение данных в **SQLite** (через async SQLAlchemy) и чёткое
разделение слоёв приложения.

## Архитектура

Поток ответственности: **API → UseCases → Repositories → DB / Services**

```
app/
├── main.py                    # Точка входа FastAPI, сборка приложения, /health, create_all
├── core/
│   ├── config.py              # Settings из .env (pydantic-settings)
│   ├── security.py            # JWT + хеширование паролей (passlib/bcrypt)
│   └── errors.py              # Доменные исключения
├── db/
│   ├── base.py                # DeclarativeBase
│   ├── session.py             # Async engine + sessionmaker
│   └── models.py              # ORM-модели User, ChatMessage
├── schemas/                   # Pydantic-схемы (auth, user, chat)
├── repositories/              # Доступ к данным (ТОЛЬКО SQL/ORM)
│   ├── users.py
│   └── chat_messages.py
├── services/
│   └── openrouter_client.py   # Клиент OpenRouter (HTTP)
├── usecases/                  # Бизнес-логика
│   ├── auth.py
│   └── chat.py
└── api/                       # Тонкий HTTP-слой
    ├── deps.py                # Dependency Injection + текущий пользователь по JWT
    ├── routes_auth.py         # /auth/*
    └── routes_chat.py         # /chat/*
```

Принципы:
- **Эндпоинты тонкие**: без SQL, без commit/refresh, без прямых вызовов OpenRouter.
- **Repositories** делают только операции с БД.
- **UseCases** содержат бизнес-логику и выбрасывают доменные ошибки (не `HTTPException`).
- **DI через `Depends`** для передачи репозиториев и usecase-объектов.

## Эндпоинты

| Метод  | Путь             | Защита | Описание                              |
|--------|------------------|--------|---------------------------------------|
| GET    | `/health`        | —      | Статус сервера и окружение            |
| POST   | `/auth/register` | —      | Регистрация (email + пароль)          |
| POST   | `/auth/login`    | —      | Логин (OAuth2), выдаёт JWT            |
| GET    | `/auth/me`       | JWT    | Профиль текущего пользователя         |
| POST   | `/chat`          | JWT    | Запрос к LLM, ответ сохраняется в БД  |
| GET    | `/chat/history`  | JWT    | История диалога текущего пользователя |
| DELETE | `/chat/history`  | JWT    | Очистка истории                       |

## Установка и запуск через uv

В проекте используется [uv](https://docs.astral.sh/uv/) — быстрый менеджер
Python-проектов, заменяющий связку `python -m venv` + `pip install`.

```bash
# 1. Установить uv
pip install uv

# 2. Создать виртуальное окружение
uv venv

# 3. Активировать окружение
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate.bat     # Windows

# 4. Установить зависимости
uv pip install -r <(uv pip compile pyproject.toml)
```

### Настройка окружения

Скопируйте `.env.example` в `.env` и вставьте ваш ключ OpenRouter:

```bash
cp .env.example .env
```

Зарегистрируйтесь на [OpenRouter](https://openrouter.ai/), получите API-ключ и
впишите его в `.env` после `OPENROUTER_API_KEY=` (без кавычек):

```dotenv
APP_NAME=llm-p
ENV=local

JWT_SECRET=change_me_super_secret
JWT_ALG=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

SQLITE_PATH=./app.db

OPENROUTER_API_KEY=sk-or-...           # ← ваш ключ
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
OPENROUTER_MODEL=stepfun/step-3.5-flash:free
OPENROUTER_SITE_URL=https://example.com
OPENROUTER_APP_NAME=llm-fastapi-openrouter
```

### Проверка стиля кода

```bash
ruff check
```

Ожидаемый вывод:

```
All checks passed!
```

### Запуск

```bash
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Swagger UI: <http://0.0.0.0:8000/docs>

## Демонстрация работы

> При регистрации используется email формата `student_surname@email.com`
> (в примерах ниже — `student_dublin@email.com`).

### 1. Swagger UI со всеми эндпоинтами

![Swagger UI](docs/screenshots/01_swagger.jpg)

### 2. Регистрация пользователя — `POST /auth/register`

Email формата `student_dublin@email.com`, в ответе `201` с `UserPublic`.

![Регистрация](docs/screenshots/02_register.jpg)

### 3. Логин и получение JWT — `POST /auth/login`

В ответе `access_token` и `token_type: bearer`.

![Логин](docs/screenshots/03_login.jpg)

### 4. Авторизация через кнопку Authorize в Swagger

Вставляем полученный токен (или вводим username/password в OAuth2-форму).

![Authorize](docs/screenshots/04_auth.jpg)

### 5. Запрос к LLM — `POST /chat`

Запрос передаётся в OpenRouter, ответ возвращается клиенту и сохраняется в истории.

![POST /chat](docs/screenshots/05_chat.jpg)

### 6. История диалога — `GET /chat/history`

В ответе присутствуют сообщения пользователя (`user`) и модели (`assistant`).

![GET /chat/history](docs/screenshots/06_history.jpg)

### 7. Очистка истории — `DELETE /chat/history`

![DELETE /chat/history](docs/screenshots/07_clean.jpg)

## Безопасность

- Пароли хранятся только в виде bcrypt-хеша (`passlib`).
- JWT подписывается секретом из `.env`, payload содержит `sub`, `role`, `iat`, `exp`.
- Защищённые эндпоинты требуют заголовок `Authorization: Bearer <token>`.
- История строго привязана к `user_id` из токена — данные разных пользователей
  не смешиваются.
