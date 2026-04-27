#!/bin/sh
set -eu

echo "[init] Waiting for Ollama..."
until ollama list >/dev/null 2>&1; do
  sleep 2
done

RECON_MODEL="${OLLAMA_RECON_MODEL:-hbgpt-recon}"
FULL_MODEL="${OLLAMA_FULL_MODEL:-hbgpt-full}"
RECON_BASE="${OLLAMA_RECON_BASE:-qwen2.5:7b-instruct}"
FULL_BASE="${OLLAMA_FULL_BASE:-qwen2.5:14b-instruct}"

echo "[init] Pulling base models..."
ollama pull "${RECON_BASE}"
ollama pull "${FULL_BASE}"

if [ -f /opt/ollama/Modelfile.recon ]; then
  echo "[init] Creating model ${RECON_MODEL}..."
  sed "s|__BASE_MODEL__|${RECON_BASE}|g" /opt/ollama/Modelfile.recon > /tmp/Modelfile.recon
  ollama create "${RECON_MODEL}" -f /tmp/Modelfile.recon
else
  echo "[init] No /opt/ollama/Modelfile.recon"
  exit 1
fi

if [ -f /opt/ollama/Modelfile.full-lab ]; then
  echo "[init] Creating model ${FULL_MODEL}..."
  sed "s|__BASE_MODEL__|${FULL_BASE}|g" /opt/ollama/Modelfile.full-lab > /tmp/Modelfile.full-lab
  ollama create "${FULL_MODEL}" -f /tmp/Modelfile.full-lab
else
  echo "[init] No /opt/ollama/Modelfile.full-lab"
  exit 1
fi

echo "[init] Available models:"
ollama list
echo "[init] Initialization complete"