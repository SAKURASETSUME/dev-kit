#!/bin/bash
set -e

source "$(dirname "$0")/env.sh"

is_port_listening() {
  lsof -nP -iTCP:"$1" -sTCP:LISTEN >/dev/null 2>&1
}

start_service() {
  local name="$1"
  local port="$2"
  local command="$3"
  local log_file="$LOG_DIR/$4"
  local service_dir="$5"
  local label="$6"
  local err_file="$LOG_DIR/$4.err"

  if is_port_listening "$port"; then
    echo "✅ $name 已在运行 (端口: ${port})"
    return
  fi

  echo "正在启动 $name (端口: ${port})..."
  launchctl remove "$label" >/dev/null 2>&1 || true
  : >"$log_file"
  : >"$err_file"
  launchctl submit -l "$label" -o "$log_file" -e "$err_file" -- /bin/bash -lc "cd \"$service_dir\" && $command"
  sleep 3

  if is_port_listening "$port"; then
    echo "✅ $name 启动成功"
  else
    echo "❌ $name 启动失败，请查看日志：$log_file"
    return 1
  fi
}

start_infra_service() {
  local name="$1"
  local service="$2"
  local port="$3"

  if is_port_listening "$port"; then
    echo "✅ $name 已在运行或端口已被占用 (端口: ${port})，跳过 Docker 启动"
    return
  fi

  echo "正在启动 $name..."
  cd "$BASE_DIR"
  docker compose up -d "$service"
}

echo "===== 启动 {{PROJECT_NAME}} 全部服务 ====="
echo ""

# 1. 启动基础设施（Docker）
if command -v docker >/dev/null 2>&1; then
  echo "正在启动基础设施..."
  {{INFRA_STARTUP}}
  sleep 2
else
  echo "⚠️ 未找到 docker，跳过基础设施启动"
fi

# 2. 可选数据库初始化
if [ "$RUN_DB_SETUP" = "1" ]; then
  echo "正在执行数据库迁移..."
  cd "$BASE_DIR"
  pnpm db:migrate

  echo "正在导入种子数据..."
  pnpm db:seed
else
  echo "跳过数据库迁移和种子数据。如需执行，请使用：RUN_DB_SETUP=1 ./bin/start-all.sh"
fi

# 3. 启动应用服务
{{APP_STARTUP}}

echo ""
echo "✅ 所有服务启动完成"
echo "📝 日志路径: $LOG_DIR/"
echo ""
echo "访问地址："
echo "  Web 前端：{{FRONTEND_URL}}"
echo "  API：{{API_URL}}"
