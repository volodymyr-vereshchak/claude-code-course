# orders-service — учебный проект

Небольшой API заказов на FastAPI + SQLite. На нём выполняются все практические задания курса.

**Важно:** проект намеренно содержит несколько багов, которые не ловят текущие тесты. CI зелёный — и это часть урока. Не ищите их заранее вручную: в модуле 2 вы будете находить их вместе с агентом и *доказывать* тестами.

## Подготовка

Сделайте из этой папки отдельный репозиторий — так будут работать CI, worktrees и GitHub Actions:

```bash
cp -r practice ~/orders-service && cd ~/orders-service
git init && git add . && git commit -m "start: orders-service 0.3.0"
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
./scripts/check.sh          # должно закончиться строкой «OK: все проверки пройдены»
```

Опубликуйте репозиторий на GitHub (приватный подойдёт) — он понадобится в модуле 3.

## Структура

| Путь | Что это |
|---|---|
| `app/` | код сервиса: `main.py` (роуты), `pricing.py`, `repository.py`, `db.py` (пул соединений), `observability.py` |
| `tests/` | тесты pytest |
| `SPEC.md` | спецификация — источник правды о поведении |
| `legacy/billing.py` | старый модуль без тестов (модуль 4) |
| `incidents/412/` | алерт, трейс и логи инцидента (уроки 14–15) |
| `scripts/check.sh` | все проверки одной командой: формат → линтер → типы → тесты |

## Запуск

```bash
uvicorn app.asgi:app --reload
curl -s localhost:8000/health
```
