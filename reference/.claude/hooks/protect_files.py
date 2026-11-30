#!/usr/bin/env python3
"""PreToolUse(Edit|Write): запрещает правки защищённых файлов.

Exit 2 + текст в stderr = действие заблокировано, текст уходит агенту как обратная связь.
"""

import json
import sys

PROTECTED = {
    ".env": "секреты не редактируются агентом",
    ".git/": "служебная папка git",
    "SPEC.md": "спецификацию меняет только человек — опиши расхождение в отчёте",
    "incidents/": "улики инцидента — только чтение",
    ".claude/settings.json": "агент не меняет собственные ограничения",
}


def main() -> int:
    data = json.load(sys.stdin)
    path = (data.get("tool_input") or {}).get("file_path", "").replace("\\", "/")
    for pattern, reason in PROTECTED.items():
        if pattern in path and not path.endswith(".env.example"):
            print(f"Blocked: {path} — {reason}", file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
