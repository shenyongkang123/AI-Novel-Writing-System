#!/usr/bin/env bash
# 一键启动前后端开发服务器（Linux/macOS）
set -e

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

# 清空可能存在的错误 NODE_OPTIONS preload
export NODE_OPTIONS=""

# 检查 .env
if [ ! -f backend/.env ]; then
  echo "⚠️  未找到 backend/.env，从 .env.example 复制..."
  cp .env.example backend/.env
  echo "⚠️  请编辑 backend/.env 填入 LLM_API_KEY 后重启（AI 生成功能需要）"
fi

# 后端依赖
if [ ! -d backend/__pycache__ ] && ! python3 -c "import fastapi" 2>/dev/null; then
  echo "📦 安装后端依赖..."
  (cd backend && pip install -r requirements.txt)
fi

# 前端依赖
if [ ! -d frontend/node_modules ]; then
  echo "📦 安装前端依赖..."
  (cd frontend && pnpm install)
fi

echo ""
echo "========================================"
echo "  AI 小说创作系统 - 启动中"
echo "========================================"
echo "  前端: http://localhost:5173"
echo "  后端: http://localhost:8000"
echo "  API 文档: http://localhost:8000/docs"
echo "========================================"
echo ""

# 启动后端
echo "▶ 启动后端..."
(cd backend && python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000) &
BACKEND_PID=$!

# 启动前端
echo "▶ 启动前端..."
(cd frontend && pnpm dev) &
FRONTEND_PID=$!

# 捕获退出
trap "echo ''; echo '🛑 正在停止...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0" INT TERM

wait
