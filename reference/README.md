# Эталонная конфигурация

Здесь лежат «ответы»: готовые `CLAUDE.md`, настройки, хуки, субагенты, skills и workflow'ы, которые вы строите по ходу курса.

**Открывайте только после собственной попытки.** Ценность заданий в том, чтобы вы сами столкнулись с тем, где агент ошибается, и сами придумали, как это ловить. Эталон — для сверки.

Раскладка повторяет корень репозитория `orders-service`:

```
reference/
├── AGENTS.md                      # урок 03 — правила, общие для любых агентов
├── CLAUDE.md                      # урок 03 — то, что специфично для Claude Code
├── .claude/
│   ├── settings.json              # уроки 06, 08 — разрешения и хуки
│   ├── rules/db.md                # урок 03 — правила только для слоя БД
│   ├── hooks/
│   │   ├── protect_files.py       # урок 08 — запрет правок .env, SPEC.md, incidents/
│   │   ├── guard_bash.py          # урок 08 — опасные shell-команды
│   │   ├── only_tests.py          # урок 07 — test-designer пишет только в tests/
│   │   └── stop_checks.sh         # урок 06 — агент не «заканчивает» при красных проверках
│   ├── agents/
│   │   ├── code-reviewer.md       # урок 10
│   │   ├── test-designer.md       # урок 07
│   │   └── incident-investigator.md  # урок 14
│   └── skills/
│       ├── verify/SKILL.md        # урок 06
│       ├── spec-check/SKILL.md    # урок 09
│       └── characterize/SKILL.md  # урок 17
├── .github/workflows/
│   ├── claude.yml                 # урок 13 — @claude в issue/PR
│   └── claude-review.yml          # урок 13 — агент как ревьюер PR
├── scripts/headless_triage.sh     # урок 13 — `claude -p` в скрипте
└── plugin/orders-toolkit/         # урок 11 — всё выше, упакованное в plugin
```

Перед копированием сделайте хуки исполняемыми: `chmod +x .claude/hooks/*`.
