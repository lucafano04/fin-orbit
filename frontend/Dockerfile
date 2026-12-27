# The web app, built and served by the stack's nginx: no separate frontend container.
FROM node:24-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
# no postinstall here: `quasar prepare` needs the sources, and `quasar build` does it anyway
RUN npm ci --no-audit --no-fund --ignore-scripts
COPY . .
# the id of the Telegram bot is public and is compiled into the page: changing it means rebuilding
ARG TELEGRAM_CLIENT_ID=
ENV QCLI_TELEGRAM_CLIENT_ID=$TELEGRAM_CLIENT_ID
RUN npm run build

# nginx's configuration and certificate are mounted by infra/compose.common.yml
FROM nginx:1.27-alpine
COPY --from=build /app/dist/spa /usr/share/nginx/html
