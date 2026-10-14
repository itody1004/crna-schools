#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "$ROOT_DIR/scripts/common/load_env.sh"
PYTHON_BIN="${PYTHON_BIN:-$ROOT_DIR/.venv/bin/python}"

if [[ ! -x "$PYTHON_BIN" ]]; then
  PYTHON_BIN="$(command -v python3)"
fi

if [[ -n "${PYTHONPATH:-}" ]]; then
  export PYTHONPATH="$ROOT_DIR:$ROOT_DIR/src:$PYTHONPATH"
else
  export PYTHONPATH="$ROOT_DIR:$ROOT_DIR/src"
fi

if [[ -z "${SOURCE_DATABASE_URL:-}" ]]; then
  echo "SOURCE_DATABASE_URL is required for cutover verification." >&2
  exit 1
fi
export TARGET_DATABASE_URL="${TARGET_DATABASE_URL:-${SUPABASE_SESSION_DATABASE_URL:-}}"
if [[ -z "${TARGET_DATABASE_URL:-}" ]]; then
  echo "TARGET_DATABASE_URL or SUPABASE_SESSION_DATABASE_URL is required for cutover verification." >&2
  exit 1
fi

cd "$ROOT_DIR"
exec "$PYTHON_BIN" "$ROOT_DIR/tools/migration/verify_supabase_cutover.py"
