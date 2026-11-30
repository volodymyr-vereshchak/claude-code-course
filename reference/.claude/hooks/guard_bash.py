#!/usr/bin/env python3
"""PreToolUse(Bash): блокирует заведомо опасные команды.

Это вторая линия обороны. Первая — правила deny в settings.json и sandbox:
хук анализирует текст команды и обходится обфускацией, поэтому на него одного
полагаться нельзя.
"""

import json
import re
import sys

RULES = [
    (r"\brm\s+-[a-z]*r[a-z]*f|\brm\s+-[a-z]*f[a-z]*r", "рекурсивное удаление"),
    (r"git\s+push\b.*(--force|-f\b)", "force push"),
    (r"git\s+reset\s+--hard", "потеря незакоммиченных изменений"),
    (r"(curl|wget)[^|]*\|\s*(ba|z)?sh", "выполнение скачанного скрипта"),
    (r"\b(cat|less|head|tail|grep|sed|awk)\b[^|;&]*\.env\b(?!\.example)", "чтение секретов"),
    (r"\bprintenv\b|\benv\s*$", "вывод переменных окружения"),
    (r"DROP\s+TABLE|TRUNCATE", "разрушающий SQL"),
]


def main() -> int:
    data = json.load(sys.stdin)
    cmd = (data.get("tool_input") or {}).get("command", "")
    for pattern, reason in RULES:
        if re.search(pattern, cmd, flags=re.IGNORECASE):
            print(f"Blocked ({reason}): {cmd}", file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
