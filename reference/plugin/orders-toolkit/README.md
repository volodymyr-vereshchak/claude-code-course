# orders-toolkit — пример plugin (урок 11)

Упаковка эталонной конфигурации из `reference/.claude/` в один plugin.

```bash
claude plugin validate ./orders-toolkit
claude --plugin-dir ./orders-toolkit     # в репозитории orders-service
```

Внутри сессии: `/orders-toolkit:verify`, `/orders-toolkit:spec-check S3 P1`, `/orders-toolkit:characterize legacy/billing.py`.

Ограничения, которые важно понимать:
- Субагенты из plugin **не поддерживают** поля `hooks`, `mcpServers`, `permissionMode` во frontmatter — они игнорируются. Поэтому `test-designer` здесь не защищён хуком `only_tests.py`; если это критично, держите этого агента в `.claude/agents/` проекта.
- Хуки plugin'а не имеют префикса: если те же хуки остались в `.claude/settings.json`, они сработают дважды.
- `stop_checks.sh` ожидает `./scripts/check.sh` в корне проекта — это контракт plugin'а с репозиторием, опишите его в README команды.
