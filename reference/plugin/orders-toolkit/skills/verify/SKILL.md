---
name: verify
description: Запускает все проверки проекта и сверяет изменения с SPEC.md. Use before saying a task is done and before every commit.
allowed-tools: Bash(./scripts/check.sh) Bash(git diff *) Bash(git status)
---

## Изменения

!`git status --short`

!`git diff --stat HEAD`

## Что сделать

1. Запусти `./scripts/check.sh` и приведи последние строки вывода дословно.
2. Для каждого изменённого файла в `app/` назови пункт `SPEC.md`, которого касается изменение, и тест, который его проверяет.
3. Найди в diff признаки «подгонки»: удалённые assert'ы, `skip`, `xfail`, `type: ignore`, `noqa`. Перечисли их или напиши «не найдено».
4. Итог одной строкой: `VERIFIED` — только если check.sh зелёный и у каждого изменения есть тест. Иначе `NOT VERIFIED: <причина>`.
