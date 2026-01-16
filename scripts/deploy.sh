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

echo "===== Load DB credentials from Secrets Manager ====="
REGION="ap-northeast-2"
SECRET_ID="rds!db-1fa65bc1-e967-4b58-8c0e-1c41ce9efbea"

DB_HOST="ucs-mysql.c1sso6ccg1p4.ap-northeast-2.rds.amazonaws.com"
DB_PORT="3306"
DB_NAME="ucs_ai"

# AWS Secret Manger에서 관리 되고 있는 DB 정보 Get
SECRET_JSON="$(aws secretsmanager get-secret-value \
  --region "$REGION" \
  --secret-id "$SECRET_ID" \
  --query SecretString \
  --output text)"

DB_USERNAME="$(echo "$SECRET_JSON" | jq -r '.username')"
DB_PASSWORD="$(echo "$SECRET_JSON" | jq -r '.password')"

JDBC_URL="jdbc:mysql://${DB_HOST}:${DB_PORT}/${DB_NAME}?serverTimezone=Asia/Seoul&useSSL=false"

# .env 갱신 (있으면 수정, 없으면 추가)
grep -q '^DB_USERNAME=' .env && sed -i "s|^DB_USERNAME=.*|DB_USERNAME=$DB_USERNAME|" .env || echo "DB_USERNAME=$DB_USERNAME" >> .env
grep -q '^DB_PASSWORD=' .env && sed -i "s|^DB_PASSWORD=.*|DB_PASSWORD=$DB_PASSWORD|" .env || echo "DB_PASSWORD=$DB_PASSWORD" >> .env
grep -q '^JDBC_URL=' .env && sed -i "s|^JDBC_URL=.*|JDBC_URL=$JDBC_URL|" .env || echo "JDBC_URL=$JDBC_URL" >> .env

echo "===== ECR Login ====="
AWS_REGION="ap-northeast-2"
AWS_ACCOUNT_ID="148952810847"
ECR_REGISTRY="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"

aws ecr get-login-password --region "${AWS_REGION}" | docker login --username AWS --password-stdin "${ECR_REGISTRY}"

echo "===== Pull new images ====="
docker-compose pull

echo "===== Restart containers ====="
docker-compose down
docker-compose up -d
