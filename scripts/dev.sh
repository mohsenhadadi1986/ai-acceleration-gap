#!/usr/bin/env bash
# Start API + frontend for local development.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
export PATH="${HOME}/.local/bin:${PATH}"

cd "$ROOT"
uvicorn backend.app:app --host 0.0.0.0 --port 8000 --reload &
API_PID=$!
cleanup() { kill "$API_PID" 2>/dev/null || true; }
trap cleanup EXIT

cd "$ROOT/frontend"
npm run dev -- --host 0.0.0.0 --port 5173
