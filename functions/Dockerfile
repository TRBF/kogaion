# The shared ledger API as a plain Node server (functions/api/bin/serve.ts), for self-hosting with docker compose
# (docs/SELF-HOSTING.md). The reference instance runs the same code as a Neon Function (functions/api/index.ts).
FROM node:24-slim
WORKDIR /srv
COPY package.json package-lock.json ./
RUN npm ci --omit=dev --ignore-scripts && npm cache clean --force
COPY functions ./functions
RUN useradd --system --uid 10001 --no-create-home --shell /usr/sbin/nologin kogaion
USER 10001
ENV NODE_ENV=production PORT=8080
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD ["node", "-e", "fetch('http://127.0.0.1:8080/health').then(r => process.exit(r.ok ? 0 : 1), () => process.exit(1))"]
CMD ["node", "functions/api/bin/serve.ts"]
