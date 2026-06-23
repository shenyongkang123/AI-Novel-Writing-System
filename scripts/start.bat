@echo off
REM 一键启动前后端开发服务器（Windows）
setlocal
cd /d "%~dp0\.."

REM 清空可能存在的错误 NODE_OPTIONS
set NODE_OPTIONS=

REM 检查 .env
if not exist backend\.env (
  echo [!] 未找到 backend\.env，从 .env.example 复制...
  copy .env.example backend\.env >nul
  echo [!] 请编辑 backend\.env 填入 LLM_API_KEY 后重启
)

REM 启动后端
echo [>] 启动后端...
start "AI-Novel-Backend" cmd /c "cd backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"

REM 启动前端
echo [>] 启动前端...
start "AI-Novel-Frontend" cmd /c "cd frontend && pnpm dev"

echo.
echo ========================================
echo   AI 小说创作系统 - 已启动
echo ========================================
echo   前端: http://localhost:5173
echo   后端: http://localhost:8000
echo   API 文档: http://localhost:8000/docs
echo ========================================
echo.
echo 关闭窗口即可停止对应服务
pause
