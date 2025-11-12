#!/usr/bin/env bash
set -e
mkdir -p results
pip install -r requirements.txt
# install playwright browsers
python -m playwright install chromium
# start the Flask server in background
python project_a/server.py &
SERVER_PID=$!
START_TS=$(date -u +%s)
echo "Started Project A server (PID $SERVER_PID) at $START_TS"
# run unit tests
python -m pytest project_a/tests/test_calc.py -q
# run E2E
python project_a/tests/e2e_test_playwright.py
# collect logs (for this demo, just write a small log)
python - <<'PY'
import json, time
r=json.load(open('results/results_pre.json'))
with open('results/log_pre.txt','w') as fh:
    fh.write('start:'+str(int(time.time()))+'\n')
    fh.write(json.dumps(r, indent=2))
PY
# stop background server
kill $SERVER_PID || true

echo "Project A tests complete. Results: results/results_pre.json, results/log_pre.txt"
