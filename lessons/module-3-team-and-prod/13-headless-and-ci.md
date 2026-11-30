# 13. Агент без человека: headless-режим, GitHub Actions, агент как ревьюер PR

**Цель:** запускать агента в скриптах и CI так, чтобы результат был воспроизводимым, ограниченным и пригодным для машинной обработки.
**Время:** ~3 ч

## Теория

### Headless: `claude -p`

```bash
claude -p "Что делает модуль app/db.py?"                          # ответ и выход
cat build.log | claude -p "кратко объясни причину падения сборки" # данные через stdin
claude -p "Исправь lint" --allowedTools "Read,Edit,Bash(ruff *)"  # автоодобрение инструментов
```

Когда рядом нет человека, всё, что потребовало бы подтверждения, **отклоняется** (если не разрешено заранее). Поэтому в headless-запуске вы явно задаёте:

| Что | Как |
|---|---|
| Какие инструменты можно | `--allowedTools "Read,Grep,Bash(pytest *)"` или `--permission-mode` (`acceptEdits`, `dontAsk`, `auto`) |
| Сколько шагов | `--max-turns 10` |
| Формат результата | `--output-format json` (поле `result`) или `stream-json` |
| Структура результата | `--json-schema '<schema>'` → поле `structured_output` |
| Воспроизводимость | `--bare`: не подхватывать хуки, plugins, MCP, CLAUDE.md с машины (нужен `ANTHROPIC_API_KEY`) |
| Продолжение | `--continue` или `--resume <session_id>` |

Код выхода `0` — успех, иначе ошибка; скрипт может ветвиться по нему. Если результат не соответствует схеме (например, агент отказался), поля `structured_output` не будет — проверяйте его наличие.

`--bare` важен для CI: без него `claude -p` в чужом репозитории выполнит хуки из его `.claude/settings.json` и подключит MCP из `.mcp.json` — без вопроса о доверии.

### GitHub Actions

`anthropics/claude-code-action@v1` — два режима:

- **Интерактивный** (нет `prompt`): реагирует на `@claude` в комментариях issue/PR, отвечает там же, может пушить коммиты.
- **Автоматизация** (есть `prompt`): запускается на любое событие — PR открыт, расписание, — результат в логе или комментарии.

Быстрая настройка: `/install-github-app` в сессии Claude Code. Вручную: установить GitHub App, добавить секрет `ANTHROPIC_API_KEY` (или `CLAUDE_CODE_OAUTH_TOKEN` через `claude setup-token` для подписки), скопировать workflow.

```yaml
- uses: anthropics/claude-code-action@v1
  with:
    anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
    prompt: "Ты ревьюер PR #${{ github.event.pull_request.number }}…"
    claude_args: |
      --max-turns 25
      --allowedTools "mcp__github_inline_comment__create_inline_comment,Bash(./scripts/check.sh),Read,Grep,Glob"
```

Правила для CI:

- минимальные `permissions:` у job'а; запись — только где нужна;
- `--max-turns`, `timeout-minutes`, `concurrency` — чтобы не сжечь бюджет циклом;
- `CLAUDE.md` и `.claude/agents/` из репозитория работают и в CI — ревьюер из урока 10 переиспользуется;
- коммиты, сделанные со стандартным `GITHUB_TOKEN`, не запускают другие workflow — учитывайте, если ждёте CI на правки агента.

### Агент-ревьюер в CI: границы

Агент в CI — дополнительный ревьюер, а не замена человеку и не замена тестам. Он хорош в поиске нарушений ваших правил и подозрительных мест; плох как единственный гейт. Его комментарии — такие же утверждения, требующие доказательств (урок 10). Варианты готового ревью без своего workflow — сервис Code Review для GitHub.

## Практика

### Задание 1. Скрипт разбора упавшего CI

Сделайте `scripts/headless_triage.sh <log>`: на вход — лог упавшего `check.sh`, на выход — JSON по схеме `{category, failing[], root_cause, evidence[], safe_to_retry}`. Требования: `--bare`, только чтение, `--max-turns`. Проверьте на трёх логах: упавший тест, ошибка mypy, «инфраструктурная» ошибка (например, `pip install` с несуществующим пакетом).

### Задание 2. `@claude` в репозитории

Подключите `claude.yml` (режим упоминаний). Создайте issue «Пункт L3 SPEC не реализован» и напишите в комментарии `@claude`. Проследите: прочитал ли агент `SPEC.md` и `CLAUDE.md`, запустил ли `check.sh`, какой PR открыл. Проведите ревью этого PR по уроку 10.

### Задание 3. Ревьюер PR

Подключите `claude-review.yml`, который использует вашего `code-reviewer`. Откройте PR с намеренной проблемой (ручной `acquire()` без `finally` в новом эндпоинте). Поймал ли? Сколько стоил запуск (видно в логе Actions)?

## Готово, когда

- [ ] `headless_triage.sh` возвращает валидный JSON на трёх типах логов.
- [ ] `@claude` открыл PR по issue; ревью этого PR в `notes/13.md`.
- [ ] Ревьюер в CI находит подброшенную утечку.

Сверка: [`headless_triage.sh`](../../reference/scripts/headless_triage.sh), [`claude.yml`](../../reference/.github/workflows/claude.yml), [`claude-review.yml`](../../reference/.github/workflows/claude-review.yml).

## Частые ошибки

- **Ключ API в репозитории.** Только GitHub Secrets.
- **Широкие `--allowedTools` в CI** (`Bash` целиком). Агент в CI видит недоверенный контент из PR и issue — урок 08.
- **Нет лимитов** (`--max-turns`, timeout, concurrency).

## Ссылки

- [Headless / Agent SDK CLI](https://code.claude.com/docs/en/headless)
- [GitHub Actions](https://code.claude.com/docs/en/github-actions)
- [claude-code-action](https://github.com/anthropics/claude-code-action)
- [Code Review](https://code.claude.com/docs/en/code-review)
