#!/usr/bin/env bash
set -euo pipefail
# ============================================================
# 环境变量配置（初始化时填充）
# ============================================================

export BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export LOG_DIR="$BASE_DIR/logs"
mkdir -p "$LOG_DIR"

# 数据库
export DATABASE_URL='{{DATABASE_URL}}'

# Redis
export REDIS_URL='{{REDIS_URL}}'

# MinIO
export MINIO_ENDPOINT='{{MINIO_ENDPOINT}}'
export MINIO_ACCESS_KEY='{{MINIO_ACCESS_KEY}}'
export MINIO_SECRET_KEY='{{MINIO_SECRET_KEY}}'
export MINIO_BUCKET='{{MINIO_BUCKET}}'

# 服务端口
export API_PORT='{{API_PORT}}'
export WEB_PORT='{{WEB_PORT}}'

# 其他
export NODE_ENV=development
