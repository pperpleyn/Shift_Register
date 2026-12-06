#!/bin/sh
# One-click setup for macOS / Linux. Creates .env with random passwords, then builds and starts the app.
cd "$(dirname "$0")" || exit 1

command -v docker >/dev/null 2>&1 || {
  echo "Docker is not installed. Get it from https://docs.docker.com/get-docker/ and run this again."
  exit 1
}
docker info >/dev/null 2>&1 || {
  echo "Docker is installed but not running. Start Docker, wait until it is ready, then run this again."
  exit 1
}
docker compose version >/dev/null 2>&1 || {
  echo "The 'docker compose' command is missing. Install Docker Desktop or the Docker Compose plugin."
  exit 1
}

sh scripts/make-env.sh || exit 1

echo "Building and starting the app (the first run takes a few minutes)..."
docker compose up -d --build || exit 1

CODE=$(grep '^CAI_TEACHER_CODE=' .env | cut -d= -f2)
echo
echo "Done. Open http://localhost:5000  (the very first start can take another minute)"
[ -n "$CODE" ] && echo "Teacher sign-up code: $CODE   (also saved in .env)"
echo "Stop: docker compose down      Logs: docker compose logs -f web"
