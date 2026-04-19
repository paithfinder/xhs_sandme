#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_PID=""
FRONTEND_PID=""

cleanup() {
  if [[ -n "${BACKEND_PID}" ]]; then
    kill "${BACKEND_PID}" 2>/dev/null || true
  fi
  if [[ -n "${FRONTEND_PID}" ]]; then
    kill "${FRONTEND_PID}" 2>/dev/null || true
  fi
}

trap cleanup EXIT INT TERM

if command -v python3 >/dev/null 2>&1; then
  PYTHON_BIN="python3"
elif command -v python >/dev/null 2>&1; then
  PYTHON_BIN="python"
else
  echo "[ERROR] Python was not found. Please install Python 3.12+ and try again."
  exit 1
fi

if ! command -v pnpm >/dev/null 2>&1; then
  echo "[ERROR] pnpm was not found. Please install pnpm and try again."
  echo "You can install it with: npm install -g pnpm"
  exit 1
fi

if [[ ! -f "${ROOT_DIR}/backend/app/main.py" ]]; then
  echo "[ERROR] Backend entry was not found: ${ROOT_DIR}/backend/app/main.py"
  exit 1
fi

if [[ ! -f "${ROOT_DIR}/frontend/package.json" ]]; then
  echo "[ERROR] Frontend package was not found: ${ROOT_DIR}/frontend/package.json"
  exit 1
fi

echo "========================================"
echo "XHS Analytics Platform - Dev Startup"
echo "Root: ${ROOT_DIR}"
echo "Backend:  http://127.0.0.1:8000"
echo "Frontend: http://127.0.0.1:5174"
echo "========================================"
echo

echo "[1/4] Checking backend dependencies..."
if ! "${PYTHON_BIN}" -B -c "import fastapi, pydantic_settings, uvicorn" >/dev/null 2>&1; then
  echo "Backend dependencies are missing. Installing..."
  "${PYTHON_BIN}" -m pip install -r "${ROOT_DIR}/backend/requirements.txt"
else
  echo "Backend dependencies are ready."
fi

echo
echo "[2/4] Checking frontend dependencies..."
if [[ ! -f "${ROOT_DIR}/frontend/node_modules/.modules.yaml" ]]; then
  echo "Frontend dependencies are missing. Installing with pnpm..."
  (cd "${ROOT_DIR}/frontend" && pnpm install)
else
  echo "Frontend dependencies are ready."
fi

echo
echo "[3/4] Starting FastAPI backend..."
(cd "${ROOT_DIR}/backend" && "${PYTHON_BIN}" -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000) &
BACKEND_PID="$!"

echo "[4/4] Starting Vue frontend..."
(cd "${ROOT_DIR}/frontend" && pnpm dev --host 0.0.0.0) &
FRONTEND_PID="$!"

echo
echo "Services are starting."
echo "Open http://127.0.0.1:5174 after Vite is ready."
echo "Default login: admin / admin123"
echo "Press Ctrl+C to stop both services."
echo

wait
