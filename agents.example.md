# AGENTS.md (Example, минимальный)

Этот файл можно положить в корень рабочего репозитория как `AGENTS.md`.

## Source of truth

- `qa/agents/QA_QUICK_INVOKE_PROTOCOL.md`

## Runtime Rule

- Для запросов формата `QA <TASK_ID> | dev pull` использовать протокол из `qa/agents/QA_QUICK_INVOKE_PROTOCOL.md`.
- Строго следовать формату выхода из протокола: `summary + checklist + неясности/INPUT_INCOMPLETE`.

## Примеры invoke

- `QA LT-155 | dev pull`
- `QA LT-155 | dev pull | роли admin/user, проверить мобильный сценарий`
