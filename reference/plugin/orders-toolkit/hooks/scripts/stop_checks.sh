#!/usr/bin/env bash
# Stop-хук: не даёт агенту завершить ход, пока проверки красные.
# Запускается только если в рабочем дереве есть изменения.
set -uo pipefail

INPUT=$(cat)

# Защита от бесконечного цикла: если мы уже вернули агента в работу,
# второй раз подряд не блокируем.
if python3 -c 'import json,sys; sys.exit(0 if json.load(sys.stdin).get("stop_hook_active") else 1)' <<<"$INPUT"; then
  exit 0
fi

cd "${CLAUDE_PROJECT_DIR:-.}"

if [ -z "$(git status --porcelain 2>/dev/null)" ]; then
  exit 0   # ничего не менялось — проверять нечего
fi

if OUTPUT=$(./scripts/check.sh 2>&1); then
  exit 0
fi

TAIL=$(printf '%s' "$OUTPUT" | tail -n 30)
python3 - "$TAIL" <<'PY'
import json, sys
print(json.dumps({
    "decision": "block",
    "reason": "Проверки ./scripts/check.sh красные. Исправь причину, не ослабляя тесты:\n" + sys.argv[1],
}))
PY
exit 0
