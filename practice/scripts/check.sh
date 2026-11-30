#!/usr/bin/env bash
# Единая точка проверки: то же самое запускает CI.
# Порядок — от дешёвых проверок к дорогим.
set -euo pipefail
cd "$(dirname "$0")/.."

echo "== ruff format =="
ruff format --check .
echo "== ruff lint =="
ruff check .
echo "== mypy =="
mypy
echo "== pytest =="
pytest
echo "OK: все проверки пройдены"
