#!/usr/bin/env bash

set -a
if [[ -f "$ROOT_DIR/.env" ]]; then
  # shellcheck disable=SC1091
  source "$ROOT_DIR/.env"
fi
if [[ -f "$ROOT_DIR/.env.local" ]]; then
  # shellcheck disable=SC1091
  source "$ROOT_DIR/.env.local"
fi
if [[ -z "${DATABASE_URL:-}" && -n "${SUPABASE_SESSION_DATABASE_URL:-}" ]]; then
  export DATABASE_URL="$SUPABASE_SESSION_DATABASE_URL"
fi
set +a
