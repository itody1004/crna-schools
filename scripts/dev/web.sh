#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "$ROOT_DIR/scripts/common/load_env.sh"
WEB_DIR="$ROOT_DIR/web"
WEB_HOST="${WEB_HOST:-0.0.0.0}"
WEB_PORT="${WEB_PORT:-3002}"
API_PORT="${API_PORT:-8000}"
export INTERNAL_API_BASE_URL="${INTERNAL_API_BASE_URL:-http://127.0.0.1:${API_PORT}}"

cd "$WEB_DIR"

if [[ ! -d node_modules ]]; then
  npm install
fi

exec npm run dev -- --hostname "$WEB_HOST" --port "$WEB_PORT"
