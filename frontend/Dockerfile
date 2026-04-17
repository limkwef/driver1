FROM node:22-alpine as build

WORKDIR /app

COPY package*.json ./
# 跳过 postinstall 脚本中的 quasar prepare
RUN npm install --ignore-scripts

COPY . .
RUN npm run build

FROM nginx:alpine

COPY --from=build /app/dist/spa /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 8080

CMD ["nginx", "-g", "daemon off;"]