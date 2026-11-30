# No build step: Node 24 runs .ts directly (type stripping). Types are checked with `npm run typecheck`.
FROM node:24-alpine
WORKDIR /srv
ENV NODE_ENV=production
COPY package.json package-lock.json ./
RUN npm ci --omit=dev
COPY src src
USER node
EXPOSE 8200
CMD ["node", "src/server.ts"]
