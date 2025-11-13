#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

# run tests and collect logs
./run_tests.sh

# Read results
PRE_JSON=results/results_pre.json
POST_JSON=results/results_post.json

if [ ! -f "$PRE_JSON" ] || [ ! -f "$POST_JSON" ]; then
  echo "Missing results JSON; check e2e logs" >&2
  exit 1
fi

python - <<'PY'
import json
pre = json.load(open('results/results_pre.json'))
post = json.load(open('results/results_post.json'))

report = {
    'pre': pre,
    'post': post
}

open('compare_report.md','w').write(
    '# Cart Pricing Comparison Report\n\n'
    '## Latency and Correctness\n\n'
    f"- Pre update before refresh: **{pre.get('total_before')}** after: **{pre.get('total_after')}** (latency_ms: {pre.get('latency_ms', 'N/A')})\n\n"
    f"- Post update total: **{post.get('total_now')}** (latency_ms: {post.get('latency_ms', 'N/A')})\n\n"
    '## Visual proof\n\n'
    'Pre screenshot: ![pre](results/screenshot_pre_1.png)\n\n'
    'Post screenshot: ![post](results/screenshot_post_1.png)\n\n'
    '## Logs\n\n'
    'See `results/log_pre.txt` and `results/log_post.txt` for E2E details.\n'
)

print('Report written to compare_report.md')
PY

# Move logs to results
mv compare_report.md results/compare_report.md

echo "All artifacts in ./results"
ls -la results
