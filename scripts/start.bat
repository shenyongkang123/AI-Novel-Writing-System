@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0\.."

REM 清空可能存在的错误 NODE_OPTIONS
set NODE_OPTIONS=

echo ========================================
echo   AI Novel Writing System - Starting
echo ========================================
echo.

REM 检查环境
echo [1/5] Checking environment...
where python >nul 2>nul
if errorlevel 1 (
  echo [X] python not found in PATH
  echo     Please install Python 3.10+ from https://www.python.org/downloads/
  echo     Remember to check "Add to PATH" during installation
  pause
  exit /b 1
)
where node >nul 2>nul
if errorlevel 1 (
  echo [X] node not found in PATH
  echo     Please install Node.js 18+ from https://nodejs.org/
  pause
  exit /b 1
)
where pnpm >nul 2>nul
if errorlevel 1 (
  echo [!] pnpm not found, installing...
  call npm install -g pnpm
)
echo [OK] python / node / pnpm ready
echo.

REM 检查 .env
echo [2/5] Checking backend/.env...
if not exist backend\.env (
  echo [!] backend\.env not found, copying from .env.example
  copy .env.example backend\.env >nul
  echo [!] Please edit backend\.env and fill in LLM_API_KEY
  echo     AI generation will not work without a valid key
  echo.
)
echo [OK] .env ready
echo.

REM 检查后端依赖
echo [3/5] Checking backend dependencies...
python -c "import fastapi" >nul 2>nul
if errorlevel 1 (
  echo [!] Backend dependencies missing, installing...
  cd backend
  pip install -r requirements.txt
  cd ..
)
echo [OK] backend dependencies ready
echo.

REM 检查前端依赖
echo [4/5] Checking frontend dependencies...
if not exist frontend\node_modules (
  echo [!] frontend/node_modules not found, installing...
  cd frontend
  call pnpm install
  cd ..
)
echo [OK] frontend dependencies ready
echo.

REM 启动后端（新窗口保持打开，出错可见）
echo [5/5] Starting services...
echo.
echo Starting backend (new window)...
start "AI-Novel-Backend" cmd /k "cd backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"

REM 等 2 秒让后端先起
timeout /t 2 /nobreak >nul

echo Starting frontend (new window)...
start "AI-Novel-Frontend" cmd /k "cd frontend && pnpm dev"

echo.
echo ========================================
echo   AI Novel Writing System - Started
echo ========================================
echo   Frontend: http://localhost:5173
echo   Backend:  http://localhost:8000
echo   API Docs: http://localhost:8000/docs
echo ========================================
echo.
echo Two new windows opened for backend and frontend.
echo Close those windows to stop the services.
echo.
pause
