#!/usr/bin/env bash
# Run both backend and frontend together.
# Assumes setup_backend.sh and setup_frontend.sh already ran once.
# Usage: ./run.sh   (run from project root, one level above backend/ and frontend/)

set -e

# Start backend
(
  cd backend
  source venv/bin/activate
  echo "[backend] starting on http://127.0.0.1:8000"
  uvicorn main:app --reload
) &
BACKEND_PID=$!

# Start frontend
(
  cd frontend
  echo "[frontend] starting on http://localhost:5173"
  npm run dev
) &
FRONTEND_PID=$!

# Stop both on Ctrl+C
trap "echo 'Stopping...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null" EXIT

wait
