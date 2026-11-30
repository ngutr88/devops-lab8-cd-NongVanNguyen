FROM node:24-alpine AS builder
WORKDIR /app
COPY app/package*.json ./
RUN npm ci --omit=dev

FROM node:24-alpine
WORKDIR /app
ENV NODE_ENV=production
COPY --from=builder /app/node_modules ./node_modules
COPY app/package.json app/server.js ./
RUN addgroup -g 1001 -S appgroup && adduser -S appuser -u 1001 -G appgroup
USER appuser
EXPOSE 3000
HEALTHCHECK --interval=5s --timeout=3s --start-period=5s --retries=12 \
  CMD wget -q --spider http://127.0.0.1:3000/health || exit 1
CMD ["node", "server.js"]
