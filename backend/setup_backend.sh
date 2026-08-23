#!/usr/bin/env bash
# Backend setup script - run once from backend/
set -e

echo "=== Backend Setup ==="
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

if [ ! -f .env ]; then
  cp .env.example .env
  echo "[!] Created .env from .env.example. Edit it with your MongoDB credentials before starting the API."
fi

echo "=== Backend setup done ==="
echo "Run with: source venv/bin/activate && uvicorn main:app --reload"
