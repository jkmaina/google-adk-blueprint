#!/usr/bin/env bash
set -euo pipefail

example_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if ! command -v uv >/dev/null 2>&1; then
  echo "uv is required. Install it from https://docs.astral.sh/uv/ and rerun this script." >&2
  exit 1
fi

if [[ ! -x "$example_dir/.venv/bin/python" ]]; then
  uv venv "$example_dir/.venv" --python 3.12
fi
uv pip install \
  --python "$example_dir/.venv/bin/python" \
  -r "$example_dir/requirements.txt"

"$example_dir/.venv/bin/python" -c \
  'from google.adk import Agent; import importlib.metadata; print("Google ADK", importlib.metadata.version("google-adk"), "ready", Agent.__name__)'
