#!/usr/bin/env bash
set -euo pipefail
# Print versions for logs
if command -v audiveris >/dev/null 2>&1; then
  echo "[startup] $(audiveris -version || true)"
fi

# Ensure directories
mkdir -p /data/in /data/out

# Run API
exec uvicorn app.main:app   --host 0.0.0.0   --port "${API_PORT:-8080}"   --workers "${UVICORN_WORKERS:-2}"
