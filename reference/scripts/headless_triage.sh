#!/usr/bin/env bash
# Урок 13: агент без человека.
# Разбирает упавший CI-лог и возвращает структурированный вердикт (JSON),
# который дальше может обработать любой скрипт.
#
#   ./scripts/headless_triage.sh ci.log > triage.json
#
# В CI используйте --bare: тогда не подхватываются чужие хуки, плагины и CLAUDE.md
# с машины раннера, а результат воспроизводим. Для --bare нужен ANTHROPIC_API_KEY.
set -euo pipefail

LOG_FILE="${1:?usage: headless_triage.sh <ci-log-file>}"

SCHEMA='{
  "type": "object",
  "properties": {
    "category": {"type": "string", "enum": ["test", "lint", "types", "infra", "flaky", "unknown"]},
    "failing": {"type": "array", "items": {"type": "string"}},
    "root_cause": {"type": "string"},
    "evidence": {"type": "array", "items": {"type": "string"}},
    "safe_to_retry": {"type": "boolean"}
  },
  "required": ["category", "failing", "root_cause", "evidence", "safe_to_retry"]
}'

claude --bare -p "Разбери лог упавшего CI. Классифицируй причину, перечисли упавшие проверки, \
приведи строки лога как доказательства. safe_to_retry=true только для infra/flaky. \
Ничего не исправляй." \
  --allowedTools "Read,Grep,Glob" \
  --max-turns 8 \
  --output-format json \
  --json-schema "$SCHEMA" \
  < "$LOG_FILE" \
  | python3 -c 'import json,sys; r=json.load(sys.stdin); print(json.dumps(r.get("structured_output", {"error": r.get("result")}), ensure_ascii=False, indent=2))'
