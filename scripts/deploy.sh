#!/bin/bash
set -e

APP_DIR=/home/ubuntu/app
AWS_REGION=ap-northeast-2
ECR=148952810847.dkr.ecr.ap-northeast-2.amazonaws.com

cd $APP_DIR

# 🔥 EC2에서 ECR 재로그인 (토큰 만료 방지)
aws ecr get-login-password --region $AWS_REGION \
 | docker login --username AWS --password-stdin $ECR

docker-compose pull
docker-compose up -d