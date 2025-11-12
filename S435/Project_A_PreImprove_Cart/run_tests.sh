#!/usr/bin/env bash
set -e
. .venv/Scripts/activate || true
python -m pip install -r requirements.txt || true
# start server in background
python server/server_pre.py > logs/log_pre.txt 2>&1 &
SERVER_PID=$!
sleep 1
pytest -q --disable-warnings --maxfail=1 tests/ | tee results/test_pre_output.txt
kill $SERVER_PID || true
# move screenshots from results to screenshots folder
mkdir -p screenshots || true
cp results/screenshot_pre_* screenshots/ || true
# Collect artifacts: screenshots already saved by tests
echo "Tests finished, artifacts in results/ and screenshots/"