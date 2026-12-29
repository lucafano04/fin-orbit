FROM node:24-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
# quasar prepare needs the sources, the build runs it anyway
RUN npm ci --no-audit --no-fund --ignore-scripts
COPY . .
ARG TELEGRAM_CLIENT_ID=
ENV QCLI_TELEGRAM_CLIENT_ID=$TELEGRAM_CLIENT_ID
RUN npm run build

FROM nginx:1.27-alpine
COPY --from=build /app/dist/spa /usr/share/nginx/html
