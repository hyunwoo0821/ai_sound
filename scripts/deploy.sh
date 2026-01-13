#!/bin/bash
set -e

cd /home/ubuntu/app

echo "===== Load version.env ====="
cat version.env
source version.env

echo "===== Update .env ====="
sed -i "s/^TAG_BACKEND=.*/TAG_BACKEND=$TAG_BACKEND/" .env
sed -i "s/^TAG_FRONTEND=.*/TAG_FRONTEND=$TAG_FRONTEND/" .env
sed -i "s/^TAG_AI=.*/TAG_AI=$TAG_AI/" .env

echo "===== Pull new images ====="
docker-compose pull

echo "===== Restart containers ====="
docker-compose down
docker-compose up -d
