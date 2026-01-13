# 1단계: build
FROM node:20-alpine AS build

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .
RUN npm run build


# 2단계: serve
FROM nginx:alpine

# 🔥 nginx 프록시 설정 적용
COPY nginx.conf /etc/nginx/conf.d/default.conf

# React build 결과
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
