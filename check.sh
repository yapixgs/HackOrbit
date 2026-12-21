#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "$0")"

uv run ruff check --fix
uv run ruff format
uv run python -m pytest -v