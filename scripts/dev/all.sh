#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "$ROOT_DIR/scripts/common/load_env.sh"

"$ROOT_DIR/scripts/dev/api.sh" &
API_PID=$!

"$ROOT_DIR/scripts/dev/web.sh" &
WEB_PID=$!

cleanup() {
  kill "$API_PID" "$WEB_PID" >/dev/null 2>&1 || true
}

trap cleanup EXIT INT TERM
wait -n "$API_PID" "$WEB_PID"
