# Claude Code для разработчиков: делегируй код агенту, отвечай за то, что уходит в прод

Практический курс для разработчиков с опытом от года. Не «как писать код с AI», а как **проверять** код, который пишет агент, ограничивать его права и встраивать его в командный процесс — от тикета до PR и разбора инцидента в проде.

Стек практики — Python (FastAPI, pytest, ruff, mypy). Все задания выполняются на учебном сервисе [`practice/`](practice/README.md), в котором намеренно спрятаны баги, не пойманные тестами, и подготовлен инцидент.

> Независимый курс. Структура тем вдохновлена публичной программой курса Mate Academy «Claude Code для розробників»; все уроки, задания и учебный проект написаны с нуля.

## Для кого

- backend / full-stack разработчики с опытом коммерческой разработки от года;
- уверенно работаете с git и проходите code review;
- желательно: уже пробовали Claude Code, Codex, Cursor или другой coding-агент.

Нужно: Claude Code (подписка Pro/Max/Team/Enterprise или ключ Claude Console), Python 3.11+, git, аккаунт GitHub. Документация инструментов — на английском.

## Как проходить

1. Подготовьте учебный проект по [`practice/README.md`](practice/README.md) — отдельный git-репозиторий.
2. Идите по урокам по порядку: каждый опирается на артефакты предыдущих.
3. Заметки и результаты экспериментов — в `notes/` вашего репозитория (`notes/01.md`, …). Они и есть доказательства выполнения.
4. Эталонные конфигурации — в [`reference/`](reference/README.md). Открывайте **после** своей попытки.

Каждый урок: цель → теория → практика → критерии «готово» → частые ошибки → ссылки на документацию. Общий объём — около 40 часов, ~2 месяца в своём темпе.

## Программа

### Модуль 1. Claude Code: базовый workflow

| # | Урок | Артефакт |
|---|---|---|
| 01 | [Агентный цикл и установка](lessons/module-1-basics/01-agent-loop-and-install.md) | рабочее окружение, наблюдения за циклом |
| 02 | [Ежедневный workflow: от исследования задачи до коммита](lessons/module-1-basics/02-daily-workflow.md) | коммит по пяти фазам |
| 03 | [CLAUDE.md и AGENTS.md: иерархия инструкций](lessons/module-1-basics/03-claude-md-and-agents-md.md) | проверенные инструкции и rules |
| 04 | [Память между сессиями](lessons/module-1-basics/04-memory-between-sessions.md) | файл передачи, хук после сжатия |
| 05 | [Context engineering: контекст, сжатие, субагенты](lessons/module-1-basics/05-context-engineering.md) | замеры `/context`, итог модуля |

### Модуль 2. Контур самопроверки и ответственность за AI-код

| # | Урок | Артефакт |
|---|---|---|
| 06 | [Контур проверки: от типов до мониторинга](lessons/module-2-verification/06-verification-loop.md) | `/verify`, Stop-хук |
| 07 | [Агентный TDD: спецификация, кейсы, мутанты, гарды](lessons/module-2-verification/07-agentic-tdd.md) | test-designer, 4 бага закрыты, mutmut |
| 08 | [Безопасность: доступ, секреты, хуки, недоверенный ввод](lessons/module-2-verification/08-security.md) | permissions, гарды, эксперимент с injection |
| 09 | [SDD-фреймворки: свой процесс, OpenSpec или Superpowers](lessons/module-2-verification/09-sdd-frameworks.md) | фича по спецификации, ADR |
| 10 | [Решение о слиянии: ревью на доказательствах](lessons/module-2-verification/10-merge-decision.md) | code-reviewer, PR модуля |

### Модуль 3. Тулинг команды, агент без человека и прод

| # | Урок | Артефакт |
|---|---|---|
| 11 | [Свой тулинг и plugin](lessons/module-3-team-and-prod/11-team-tooling-and-plugins.md) | plugin команды |
| 12 | [Параллелизм: worktrees](lessons/module-3-team-and-prod/12-parallel-worktrees.md) | 3 агента параллельно, выбор из двух реализаций |
| 13 | [Агент без человека: headless, GitHub Actions, ревьюер PR](lessons/module-3-team-and-prod/13-headless-and-ci.md) | `claude -p` со схемой, `@claude`, ревью в CI |
| 14 | [Агент в проде: алерт → трейс → лог → код](lessons/module-3-team-and-prod/14-agent-in-prod.md) | расследование INC-412 |
| 15 | [Разбор инцидента и «зелёный CI ≠ работает»](lessons/module-3-team-and-prod/15-incident-review.md) | воспроизводящий тест, smoke, постмортем |

### Модуль 4. Legacy-код с агентом

| # | Урок | Артефакт |
|---|---|---|
| 16 | [Исследование кодовой базы с агентом](lessons/module-4-legacy/16-exploring-codebase.md) | проверенная карта модуля |
| 17 | [Characterization-тесты как страховочная сеть](lessons/module-4-legacy/17-characterization-tests.md) | `/characterize`, golden master |
| 18 | [Рефакторинг и миграция малыми шагами](lessons/module-4-legacy/18-refactor-small-steps.md) | рефакторинг, strangler, итог курса |

## Инструменты курса

Claude Code CLI · CLAUDE.md / AGENTS.md / rules · субагенты · skills · hooks · MCP · plugins · git worktrees · headless-режим · GitHub Actions · pytest · hypothesis · mutmut · ruff · mypy

## Результат

Ваш собственный workflow в Claude Code от тикета до PR, где на каждом шаге понятно, **кто и чем проверяет** результат агента: типы, линтер, тесты, мутанты, хуки, субагент-ревьюер, CI, smoke — и вы.

## Если вы ведёте курс для команды

- Уроки 01–05 можно пройти за неделю вводным потоком; 06–10 — основа, на них стоит тратить больше всего времени.
- Хороший формат разбора — раз в две недели: участники показывают `notes/` с самыми неожиданными ошибками агента и как их поймали.
- Модуль 3 удобно делать на одном общем репозитории команды: plugin и CI сразу становятся общими.

## Сайт курса

Уроки опубликованы как сайт: https://volodymyr-vereshchak.github.io/claude-code-course/ — с оглавлением, тёмной темой и отметками прогресса по чек-листам «Готово, когда» (хранятся в браузере).

Сайт лежит в `docs/` и собирается из Markdown: после правки уроков выполните

```bash
pip install markdown
python tools/build_site.py
```

и закоммитьте `docs/`. GitHub Pages: Settings → Pages → Deploy from a branch → `main` / `/docs`.
