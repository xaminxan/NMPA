# ====================================================
# SAG Server — 多阶段构建 Dockerfile
# ====================================================

# ---- Stage 1: Build ----
FROM node:22-alpine AS builder

WORKDIR /app

# 1) 安装依赖（含 devDependencies，build 需要 tsc/vite）
COPY package*.json ./
RUN npm ci

# 2) 复制源码 & 构建配置
COPY tsconfig*.json vite.config.ts vitest.config.ts ./
COPY src/ src/
COPY web/ web/

# 3) 编译
RUN npm run build:api && npm run build:web

# ---- Stage 2: Production ----
FROM node:22-alpine

# 轻量 init 进程（处理 SIGTERM 转发到 node）
RUN apk add --no-cache tini

WORKDIR /app

# 只装生产依赖（--omit=dev）
COPY package*.json ./
RUN npm ci --omit=dev && npm cache clean --force

# 从 builder 复制编译产物（仅代码，不改 node_modules，保持 --omit=dev 的纯净）
COPY --from=builder /app/dist ./dist

# 数据库迁移脚本（migrate.ts 启动时自动执行）
COPY migrations/ migrations/

# 健康检查
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
  CMD wget --no-verbose --tries=1 --spider http://localhost:4173/health || exit 1

# 元数据
EXPOSE 4173
ENV NODE_ENV=production

ENTRYPOINT ["/sbin/tini", "--"]
CMD ["node", "dist/src/index.js"]