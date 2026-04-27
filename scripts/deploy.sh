#!/usr/bin/env bash
set -euo pipefail

ACTION="${1:-up}"

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if [[ ! -f .env ]]; then
  cp .env.example .env
fi

RECON_PORT="${HBGPT_PORT:-8889}"
MCP_PORT="${RUNNER_PORT:-8080}"

wait_for_ollama_init() {
  local max_checks=120
  local i=0

  while (( i < max_checks )); do
    status="$(docker inspect -f '{{.State.Status}}' ollama-init 2>/dev/null || true)"
    code="$(docker inspect -f '{{.State.ExitCode}}' ollama-init 2>/dev/null || true)"

    if [[ "$status" == "exited" && "$code" == "0" ]]; then
      echo "[deploy] ollama-init completed successfully"
      return 0
    fi

    if [[ "$status" == "exited" && "$code" != "0" ]]; then
      echo "[deploy] ollama-init failed (ExitCode=$code)"
      docker logs ollama-init || true
      return 1
    fi

    sleep 2
    ((i+=1))
  done

  echo "[deploy] Timeout waiting for ollama-init"
  return 1
}

wait_for_health() {
  local url="$1"
  local max_checks=60
  local i=0

  echo "[deploy] Waiting for health at $url"
  while (( i < max_checks )); do
    if curl -sf "$url" >/dev/null; then
      echo "[deploy] Service available at $url"
      return 0
    fi
    sleep 2
    ((i+=1))
  done

  echo "[deploy] Timeout waiting for $url"
  return 1
}

case "$ACTION" in
  up)
    echo "[deploy] Validating docker-compose.yml"
    docker compose config -q

    echo "[deploy] Starting lab infrastructure"
    docker compose up -d ollama juice-shop dvwa lab-gateway

    echo "[deploy] Initializing Ollama models"
    docker compose up -d ollama-init
    wait_for_ollama_init

    echo "[deploy] Starting HackingBuddyGPT Agent"
    docker compose up -d --build hbgpt-agent

    wait_for_health "http://127.0.0.1:${RECON_PORT}/health"
    wait_for_health "http://127.0.0.1:${MCP_PORT}/health"

    echo "[deploy] Final status"
    docker compose ps
    ;;

  down)
    echo "[deploy] Stopping lab"
    docker compose down
    ;;

  ps)
    docker compose ps
    ;;

  logs)
    docker compose logs --tail=200 ollama ollama-init lab-gateway juice-shop dvwa hbgpt-agent
    ;;

  *)
    echo "Invalid action: $ACTION"
    echo "Usage: ./scripts/deploy.sh [up|down|ps|logs]"
    exit 1
    ;;
esac