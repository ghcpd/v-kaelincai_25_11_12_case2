#!/usr/bin/env bash
set -e
mkdir -p results
pip install -r requirements.txt
python -m playwright install chromium
python project_b/server.py &
SERVER_PID=$!
START_TS=$(date -u +%s)
echo "Started Project B server (PID $SERVER_PID) at $START_TS"
# unit tests
python -m pytest project_b/tests/test_calc.py -q
# E2E
python project_b/tests/e2e_test_playwright.py
# write logs
python - <<'PY'
import json, time
r=json.load(open('results/results_post.json'))
with open('results/log_post.txt','w') as fh:
    fh.write('start:'+str(int(time.time()))+'\n')
    fh.write(json.dumps(r, indent=2))
PY
# stop server
kill $SERVER_PID || true

echo "Project B tests complete. Results: results/results_post.json, results/log_post.txt"
