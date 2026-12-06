#!/bin/sh
# Builds dist-out/cai-dist.zip - the package you hand to other computers.
set -e
cd "$(dirname "$0")/.."
command -v zip >/dev/null 2>&1 || { echo "Install zip first (apt install zip / brew install zip)."; exit 1; }

docker compose build
docker pull mariadb:11
rm -rf dist-out && mkdir -p dist-out/cai-dist
docker save cai-web:latest mariadb:11 -o dist-out/cai-dist/cai-images.tar
cp dist/start.sh dist/start.bat dist/README.txt dist/docker-compose.yml dist-out/cai-dist/
cp scripts/make-env.sh scripts/make-env.ps1 dist-out/cai-dist/
(cd dist-out && zip -qr cai-dist.zip cai-dist)
echo "Created dist-out/cai-dist.zip"
