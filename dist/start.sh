#!/bin/sh
cd "$(dirname "$0")"
command -v docker >/dev/null || { echo "Install Docker first."; exit 1; }
if [ ! -f .env ]; then
  cp .env.example .env
  echo "First run: edit .env (secret key + passwords), then run this script again."
  exit 0
fi
docker load -i cai-images.tar && docker compose up -d && echo "Open http://localhost:5000"
