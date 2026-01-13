#!/bin/bash
set -e

cd /home/ubuntu/app

# version.env → .env 변환
cp version.env .env

docker-compose pull
docker-compose up -d

