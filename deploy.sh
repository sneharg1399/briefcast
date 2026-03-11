#!/usr/bin/env bash
# deploy.sh — Deploy Briefcast to a VPS via Docker Compose
# Usage: ./deploy.sh [user@host]
# Example: ./deploy.sh ubuntu@203.0.113.10
set -euo pipefail

HOST="${1:-}"
if [[ -z "$HOST" ]]; then
  echo "Usage: $0 user@your-vps-ip"
  exit 1
fi

REMOTE_DIR="/opt/briefcast"

echo "▶  Syncing project to $HOST:$REMOTE_DIR …"
rsync -az --exclude '.git' --exclude 'node_modules' \
  --exclude '__pycache__' --exclude '*.pyc' \
  --exclude 'briefcast.db' \
  ./ "$HOST:$REMOTE_DIR/"

echo "▶  Running docker compose on the VPS …"
# shellcheck disable=SC2029
ssh "$HOST" "
  cd $REMOTE_DIR
  cp .env.example .env 2>/dev/null || true
  docker compose pull openclaw || true
  docker compose up -d --build
  docker compose ps
"

echo "✅  Briefcast deployed to $HOST"
echo "    Frontend : http://$HOST"
echo "    API docs : http://$HOST:8000/docs"
