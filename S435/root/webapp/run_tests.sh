#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT_DIR"

mkdir -p results

# Create venv and install dependencies (idempotent)
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
python -m playwright install

# Start backend and static server
# run flask app
nohup python server/app.py > results/log_server.txt 2>&1 &
SERVER_PID=$!
# start static http server in root dir
pushd "$ROOT_DIR"
nohup python -m http.server 3000 > results/log_static.txt 2>&1 &
STATIC_PID=$!
popd

echo "Started server PIDs: $SERVER_PID, static: $STATIC_PID"

# give servers time to start
sleep 1

# Run unit tests and api tests
pytest -q python/tests/test_calc.py python/tests/test_api.py > results/log_unit_tests.txt 2>&1 || true

# Run e2e tests
python -u python/tests/e2e_pre.py > results/log_pre.txt 2>&1 || true
python -u python/tests/e2e_post.py > results/log_post.txt 2>&1 || true

# clean up
kill $SERVER_PID || true
kill $STATIC_PID || true

# summarize
ls -la results | tee results/summary.txt

echo "Done tests. Results are in results/"
