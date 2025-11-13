#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

# Install Python deps if missing
python -m pip install -q -r requirements.txt
python -m playwright install chromium

# Start static server
python -m http.server 3000 > results/http_server.log 2>&1 &
HTTP_PID=$!

# Start Flask server (non-blocking)
python server/app.py > results/flask_server.log 2>&1 &
FLASK_PID=$!

# Wait for servers
sleep 1

# Run unit tests
pytest tests/test_calculations.py -q | tee results/unit_test_log.txt

# Run e2e tests
python -u tests/e2e_playwright.py | tee results/e2e_log.txt

# Stop servers
kill $HTTP_PID || true
kill $FLASK_PID || true

# Print results
ls -la results
