#!/bin/sh
# Builds dist-out/cai-dist.zip - the package you hand to other computers.
set -e
cd "$(dirname "$0")/.."
docker compose build
docker pull mariadb:11
rm -rf dist-out && mkdir -p dist-out/cai-dist
docker save cai-web:1.0 mariadb:11 -o dist-out/cai-dist/cai-images.tar
cp dist/* dist/.env.example dist-out/cai-dist/
(cd dist-out && zip -qr cai-dist.zip cai-dist)
echo "Created dist-out/cai-dist.zip"
