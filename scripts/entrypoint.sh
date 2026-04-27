#!/bin/sh
set -eu

PORT="${HBGPT_BIND_PORT:-8889}"

mkdir -p /logs /reports /workspace

if command -v hbgpt_server >/dev/null 2>&1; then
  exec hbgpt_server --host 0.0.0.0 --port "${PORT}"
else
  echo "hbgpt_server not found; starting health server on port ${PORT}"
  exec python3 /opt/hbgpt/healthserver.py
fi