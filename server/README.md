# Server

Эта папка зарезервирована под серверную часть проекта.

Назначение:

- изолировать MCP-прослойку от `skill/`;
- держать серверный код, конфиги и runtime-файлы отдельно;
- избежать пересечения с QA skill-материалами в корне репозитория.

План:

- создать здесь проект `trackermcp`;
- реализовать `FastMCP`-сервер для работы с Yandex Tracker;
- использовать `tokens.example.yaml` как шаблон доступа;
- реальные `tokens.yaml` и `.env` хранить локально и не коммитить.
- загружать `tokens.yaml` один раз при старте и держать токены в памяти во время работы сервера.
- raw tester token хранить только локально на машине тестера, вне репозитория.

## Структура

- `pyproject.toml` — проект и зависимости
- `.env.example` — пример переменных окружения
- `tokens.example.yaml` — шаблон токенов доступа
- `Dockerfile` — контейнерный runtime
- `docker-compose.yml` — локальный контейнерный запуск
- `scripts/` — утилиты для управления локальными токенами
- `src/trackermcp/` — исходный код MCP-сервера
- `docs/` — документация по запуску и сопровождению

## Запуск

Минимальный локальный запуск:

```bash
cd server
PYTHONPATH=./src python3 -m trackermcp
```

Альтернативно через `uvicorn`:

```bash
cd server
PYTHONPATH=./src uvicorn trackermcp.main:app --host 127.0.0.1 --port 8123
```

Контейнерный запуск:

```bash
cd server
docker compose up --build
```
