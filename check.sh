#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "$0")"

uv run ruff check --fix
uv run ruff format

node_modules/.bin/eslint static/js --fix
node_modules/.bin/stylelint "static/css/**/*.css" --fix
node_modules/.bin/prettier --write index.html static
node_modules/.bin/html-validate index.html

uv run python -m pytest -v