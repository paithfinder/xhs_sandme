@echo off
setlocal

set "ROOT=%~dp0"
if "%ROOT:~-1%"=="\" set "ROOT=%ROOT:~0,-1%"

echo ========================================
echo XHS Analytics Platform - Dev Startup
echo Root: %ROOT%
echo Backend:  http://127.0.0.1:8000
echo Frontend: http://127.0.0.1:5174
echo ========================================
echo.

where python >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Python was not found. Please install Python 3.12+ and try again.
  pause
  exit /b 1
)

where pnpm >nul 2>nul
if errorlevel 1 (
  echo [ERROR] pnpm was not found. Please install pnpm and try again.
  echo You can install it with: npm install -g pnpm
  pause
  exit /b 1
)

if not exist "%ROOT%\backend\app\main.py" (
  echo [ERROR] Backend entry was not found: %ROOT%\backend\app\main.py
  pause
  exit /b 1
)

if not exist "%ROOT%\frontend\package.json" (
  echo [ERROR] Frontend package was not found: %ROOT%\frontend\package.json
  pause
  exit /b 1
)

echo [1/4] Checking backend dependencies...
python -B -c "import fastapi, pydantic_settings, uvicorn" >nul 2>nul
if errorlevel 1 (
  echo Backend dependencies are missing. Installing...
  python -m pip install -r "%ROOT%\backend\requirements.txt"
  if errorlevel 1 (
    echo [ERROR] Failed to install backend dependencies.
    pause
    exit /b 1
  )
) else (
  echo Backend dependencies are ready.
)

echo.
echo [2/4] Checking frontend dependencies...
if not exist "%ROOT%\frontend\node_modules\.modules.yaml" (
  echo Frontend dependencies are missing. Installing with pnpm...
  pushd "%ROOT%\frontend"
  pnpm install
  if errorlevel 1 (
    popd
    echo [ERROR] Failed to install frontend dependencies.
    pause
    exit /b 1
  )
  popd
) else (
  echo Frontend dependencies are ready.
)

echo.
echo [3/4] Starting FastAPI backend...
start "XHS Backend - FastAPI" cmd /k pushd "%ROOT%\backend" ^&^& python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

echo [4/4] Starting Vue frontend...
start "XHS Frontend - Vite" cmd /k pushd "%ROOT%\frontend" ^&^& pnpm dev --host 0.0.0.0

echo.
echo All services are starting in separate windows.
echo Open http://127.0.0.1:5174 after Vite is ready.
echo Default login: admin / admin123
echo.
pause
