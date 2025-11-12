#!/usr/bin/env bash
set -e
. .venv/Scripts/activate || true
python -m pip install -r requirements.txt || true
# start server in background
python server/server_post.py > logs/log_post.txt 2>&1 &
SERVER_PID=$!
sleep 1
pytest -q --disable-warnings --maxfail=1 tests/ | tee results/test_post_output.txt
kill $SERVER_PID || true
mkdir -p screenshots || true
cp results/screenshot_post_* screenshots/ || true

echo "Tests finished, artifacts in results/ and screenshots/"