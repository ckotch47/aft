# Документация

## Назначение

`server/` содержит `TrackerMCP` — локальный `FastAPI + FastMCP` сервер для read-only работы с Yandex Tracker.

Он нужен, чтобы агент мог:

- получить задачу по ключу;
- получить комментарии задачи;
- получить связанные задачи;
- выполнить поиск по задачам;
- делать это через локальный MCP endpoint с собственным `Bearer`-доступом тестера.

## Требования к окружению

- Python `3.12+`
- локальный `venv`
- `Client ID` и `Client Secret` Yandex OAuth приложения
- `OAuth access token`
- `refresh token` (желательно)
- `Org ID` Yandex Tracker

## Установка

```bash
cd /Users/blant/qtimProject/qa/aft/server
python3 -m venv .venv
source .venv/bin/activate
pip install -U -e .
```

## Docker Compose

Файлы:

- `server/Dockerfile`
- `server/docker-compose.yml`

Запуск:

```bash
cd /Users/blant/qtimProject/qa/aft/server
docker compose up --build
```

Что важно:

- `.env` читается через `env_file`
- `tokens.yaml` монтируется внутрь контейнера как read-only
- внутри контейнера сервер слушает `0.0.0.0:8123`
- наружу порт напрямую не публикуется
- внешний доступ предполагается через Traefik
- для контейнерных логов включена ротация `json-file`:
  - `max-size: 10m`
  - `max-file: 3`

Текущая compose-конфигурация уже содержит базовые `Traefik labels`:

- router: `trackermcp`
- service: `trackermcp`
- internal port: `8123`
- path: `/v1/mcp`

Для работы нужен внешний `DOMAIN_EXT` и внешняя Docker-сеть `proxy`.

## Переменные окружения

Файл: `server/.env`

Пример:

```env
YANDEX_TRACKER_CLIENT_ID=
YANDEX_TRACKER_CLIENT_SECRET=
YANDEX_TRACKER_ACCESS_TOKEN=
YANDEX_TRACKER_REFRESH_TOKEN=
YANDEX_TRACKER_ORG_ID=
YANDEX_TRACKER_ORG_HEADER=X-Cloud-Org-ID

TRACKERMCP_TOKENS_FILE=./tokens.yaml
TRACKERMCP_TIMEOUT_SECONDS=20
TRACKERMCP_RETRY_ATTEMPTS=2
TRACKERMCP_RETRY_DELAY_SECONDS=0.5

TRACKERMCP_HOST=127.0.0.1
TRACKERMCP_PORT=8123
TRACKERMCP_PATH=/v1
TRACKERMCP_LOG_LEVEL=info
DOMAIN_EXT=
```

Примечания:

- `TRACKERMCP_PATH` сейчас используется как внешний префикс `/v1`, итоговый MCP endpoint получается `/v1/mcp`
- `YANDEX_TRACKER_ORG_HEADER` обычно `X-Cloud-Org-ID`
- `DOMAIN_EXT` нужен для Traefik router rule
- `.env` не коммитится

## Формат tokens.yaml

Файл: `server/tokens.yaml`

Пример:

```yaml
tokens:
  - id: tester-main
    name: Основной QA токен
    owner: blant
    token_hash: sha256:...
    scopes:
      - tracker:issue:read
      - tracker:comments:read
      - tracker:links:read
      - tracker:search:read
    enabled: true
    expires_at: null
```

Принципы:

- в `tokens.yaml` хранится только `token_hash`
- raw token показывается только в момент генерации
- `tokens.yaml` не коммитится
- `tokens.example.yaml` можно использовать как шаблон

Важно:

- `tokens.yaml` читается один раз при старте сервера и хранится в памяти
- после изменения `tokens.yaml` через CLI-скрипты сервер нужно перезапустить

## Управление тестерами

### Добавить тестера

```bash
cd /Users/blant/qtimProject/qa/aft/server
source .venv/bin/activate
python3 scripts/add_tester.py \
  --id=tester-1 \
  --name="QA token" \
  --owner="blant" \
  --tokens-file=tokens.yaml
```

Что делает скрипт:

- генерирует raw token
- считает `sha256`
- пишет в `tokens.yaml` только hash
- печатает raw token один раз в консоль

### Удалить тестера

```bash
cd /Users/blant/qtimProject/qa/aft/server
source .venv/bin/activate
python3 scripts/remove_tester.py --id=tester-1 --tokens-file=tokens.yaml
```

После любого изменения `tokens.yaml` перезапустить сервер.

## Запуск

### Вариант 1. Через модуль

```bash
cd /Users/blant/qtimProject/qa/aft/server
source .venv/bin/activate
PYTHONPATH=./src python3 -m trackermcp
```

### Вариант 2. Через uvicorn

```bash
cd /Users/blant/qtimProject/qa/aft/server
source .venv/bin/activate
PYTHONPATH=./src uvicorn trackermcp.main:app --host 127.0.0.1 --port 8123
```

### Вариант 3. Через Docker Compose

```bash
cd /Users/blant/qtimProject/qa/aft/server
docker compose up --build
```

## Health check

```bash
curl http://127.0.0.1:8123/health
```

Ожидаемый ответ:

```json
{"status":"ok","service":"TrackerMCP"}
```

## Smoke check авторизации

### Без токена

```bash
curl -i -X POST 'http://127.0.0.1:8123/v1/mcp' \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  --data '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"curl","version":"1.0"}}}'
```

Ожидается `401 Unauthorized`.

### С неверным токеном

Ожидается `401 Unauthorized`.

### С валидным токеном

Ожидается успешный `initialize` и доступ к MCP tools.

## Проверка Tracker credentials

```bash
cd /Users/blant/qtimProject/qa/aft/server
set -a && source .env && set +a

curl -X GET 'https://api.tracker.yandex.net/v3/myself' \
  -H "Authorization: OAuth $YANDEX_TRACKER_ACCESS_TOKEN" \
  -H "$YANDEX_TRACKER_ORG_HEADER: $YANDEX_TRACKER_ORG_ID"
```

Если ответ `200`, значит Tracker credentials валидны.

## Доступные MCP tools

- `ping`
- `get_issue`
- `get_issue_comments`
- `get_issue_links`
- `search_issues`

## Подключение MCP в локальную среду

Подключать локальный endpoint:

- base URL: `http://127.0.0.1:8123`
- MCP path: `/v1/mcp`
- auth: `Authorization: Bearer <raw_token>`

Для QA skill внешний контекст задачи ожидается именно из `TrackerMCP`.

Это зафиксировано явно, а не через авто-поиск "подходящего MCP", по двум причинам:

- чтобы skill не угадывал источник контекста по похожим именам или инструментам;
- чтобы поведение было стабильным: либо доступен `TrackerMCP`, либо внешний контекст помечается как не полученный.

Если `TrackerMCP` в локальной среде отсутствует, skill не должен переключаться на случайный другой MCP-источник.

## Где хранить tester token локально

Принцип:

- tester token не хранится в репозитории;
- tester token не хранится в `server/.env`;
- в серверной части хранится только `token_hash` в `tokens.yaml`;
- raw token хранится локально на машине тестера.

Текущий рекомендуемый вариант для локальной работы с Codex:

1. Добавить token в `~/.zshrc`:

```bash
export TRACKERMCP_BEARER_TOKEN='...'
```

2. Применить изменения:

```bash
source ~/.zshrc
```

3. Проверить, что переменная доступна:

```bash
echo $TRACKERMCP_BEARER_TOKEN
```

Дальше локальная конфигурация MCP-клиента должна использовать эту переменную для заголовка:

```text
Authorization: Bearer $TRACKERMCP_BEARER_TOKEN
```

### Схема для `~/.codex/config.json`

Смысл такой:

- endpoint хранится в конфиге Codex;
- путь до MCP фиксируется как `/v1/mcp`;
- tester token берется из локальной env-переменной `TRACKERMCP_BEARER_TOKEN`;
- сам секрет не дублируется в репозитории.

Ожидаемая схема конфигурации:

```text
server url: http://127.0.0.1:8123/v1/mcp
authorization header: Bearer $TRACKERMCP_BEARER_TOKEN
```

Если в локальной конфигурации Codex используется JSON-описание MCP-сервера, то в нем нужно сохранить именно ссылку на env-переменную, а не raw token в открытом виде.

Важно:

- в `~/.zshrc` хранится только tester token для доступа к `TrackerMCP`;
- backend credentials Yandex Tracker (`YANDEX_TRACKER_ACCESS_TOKEN`, `CLIENT_SECRET`) там хранить не нужно;
- при ротации tester token нужно обновить значение переменной и перезапустить клиентскую среду.

## Типовые проблемы

### `401 Missing or invalid Authorization header`

Не передан `Bearer` токен в запросе к MCP.

### `401 Invalid or expired API token`

- неверный raw token;
- токен отключен;
- токен истек;
- сервер не был перезапущен после изменения `tokens.yaml`.

### `Task group is not initialized`

Нужно запускать через текущий `FastAPI` shell, где `mcp_app.lifespan` подключен к родительскому приложению.

### `Tracker API error ... HTTP 422`

Обычно это:

- неверный issue key;
- не та организация Tracker;
- некорректно заполнен `.env`.

### `.env` заполнен, но Tracker не работает

Проверить отдельно запрос к `/v3/myself`.
