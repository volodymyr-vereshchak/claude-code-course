#!/usr/bin/env python3
"""Хук субагента test-designer: писать можно только в tests/.

Так тест-дизайнер не может «подогнать» код под свои тесты.
"""

import json
import os
import sys


def main() -> int:
    data = json.load(sys.stdin)
    path = (data.get("tool_input") or {}).get("file_path", "")
    root = os.environ.get("CLAUDE_PROJECT_DIR", data.get("cwd", ""))
    rel = os.path.relpath(os.path.abspath(path), root).replace("\\", "/")
    if not rel.startswith("tests/"):
        print(
            f"Blocked: test-designer пишет только в tests/, а не в {rel}. "
            "Опиши нужное изменение кода в отчёте.",
            file=sys.stderr,
        )
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
