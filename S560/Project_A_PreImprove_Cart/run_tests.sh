#!/usr/bin/env bash
set -e
ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT_DIR"

# Create virtual env and install
python -m venv .venv
. .venv/Scripts/activate; pip install --upgrade pip; pip install -r requirements.txt; playwright install

# Start server in background
python server/server_pre.py > logs/log_pre.txt 2>&1 &
SERVER_PID=$!
sleep 1

# Run tests
pytest -q --disable-warnings --maxfail=1 > logs/test_pre_run.txt || true

# Stop server
kill -9 $SERVER_PID || true

# Collect results (already captured by test code) and exit
echo "Project A tests complete. Results: results/results_pre.json"
