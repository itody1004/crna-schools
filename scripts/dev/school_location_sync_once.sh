#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "$ROOT_DIR/scripts/common/load_env.sh"
PYTHON_BIN="${PYTHON_BIN:-$ROOT_DIR/.venv/bin/python}"

if [[ ! -x "$PYTHON_BIN" ]]; then
  PYTHON_BIN="$(command -v python3)"
fi

if [[ -n "${PYTHONPATH:-}" ]]; then
  export PYTHONPATH="$ROOT_DIR/src:$PYTHONPATH"
else
  export PYTHONPATH="$ROOT_DIR/src"
fi
if [[ -z "${DATABASE_URL:-}" ]]; then
  echo "DATABASE_URL is required. Set it in .env.local (recommended: SUPABASE_SESSION_DATABASE_URL)." >&2
  exit 1
fi
export CRNA_GEOCODER_BATCH_LIMIT="${CRNA_GEOCODER_BATCH_LIMIT:-250}"

cd "$ROOT_DIR"
exec "$PYTHON_BIN" "$ROOT_DIR/tools/maintenance/backfill_geo.py" --limit "$CRNA_GEOCODER_BATCH_LIMIT"
