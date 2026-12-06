#!/bin/sh
# Starts the app from the offline package. Needs Docker, nothing else.
cd "$(dirname "$0")" || exit 1

command -v docker >/dev/null 2>&1 || { echo "Install Docker first: https://docs.docker.com/get-docker/"; exit 1; }
docker info >/dev/null 2>&1 || { echo "Docker is installed but not running. Start it, then run this again."; exit 1; }

sh ./make-env.sh || exit 1

echo "Loading images (the first run takes a minute)..."
docker load -i cai-images.tar || exit 1
docker compose up -d || exit 1

CODE=$(grep '^CAI_TEACHER_CODE=' .env | cut -d= -f2)
echo
echo "Done. Open http://localhost:5000  (the very first start can take another minute)"
[ -n "$CODE" ] && echo "Teacher sign-up code: $CODE   (also saved in .env)"
echo "Stop: docker compose down      Logs: docker compose logs -f web"
