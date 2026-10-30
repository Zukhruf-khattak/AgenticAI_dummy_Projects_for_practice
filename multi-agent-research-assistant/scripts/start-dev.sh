#!/usr/bin/env bash
# Multi-Agent Research Assistant — Unix/Linux Development Launcher
set -e

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
BACKEND_DIR="$DIR/../backend"
FRONTEND_DIR="$DIR/../frontend"

echo "=========================================================="
echo "  Starting Multi-Agent Research Assistant (Dev Mode)"
echo "=========================================================="

echo -e "\n[1/2] Starting FastAPI Backend on :8000..."
(cd "$BACKEND_DIR" && python -m uvicorn app.main:app --reload --port 8000) &
BACKEND_PID=$!

echo -e "[2/2] Starting React Vite Frontend on :5173..."
(cd "$FRONTEND_DIR" && npm run dev) &
FRONTEND_PID=$!

cleanup() {
    echo -e "\nShutting down dev services..."
    kill $BACKEND_PID $FRONTEND_PID 2>/dev/null || true
    exit 0
}

trap cleanup SIGINT SIGTERM

echo -e "\nServices running!"
echo "API Docs: http://localhost:8000/docs"
echo "Frontend: http://localhost:5173"
echo "Press Ctrl+C to stop all services."

wait
