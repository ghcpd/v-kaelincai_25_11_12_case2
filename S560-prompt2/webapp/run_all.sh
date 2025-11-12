#!/usr/bin/env bash
set -e
ROOTDIR=$(pwd)
mkdir -p results
# Start static front-end server on port 3000
pushd $ROOTDIR > /dev/null
python -m http.server 3000 &
HTTP_PID=$!
GLOBAL_START_TS=$(date -u +%s)
export GLOBAL_START_TS
sleep 0.8
echo "Started static server on http://localhost:3000 (PID=$HTTP_PID)"

# Run project tests sequentially
bash project_a/run_tests.sh
bash project_b/run_tests.sh

# Collect results and generate compare report
python - <<'PY'
import json
from pathlib import Path
pre = json.load(open('results/results_pre.json'))
post = json.load(open('results/results_post.json'))
report = {
    'pre': pre,
    'post': post
}
Path('results/compare_report.json').write_text(json.dumps(report, indent=2))
PY

# Make a human-readable compare_report.md
python - <<'PY'
import json, time, os
pre = json.load(open('results/results_pre.json'))
post = json.load(open('results/results_post.json'))
end_ts = int(time.time())
start_ts = int(os.environ.get('GLOBAL_START_TS') or 0)
elapsed = end_ts - start_ts if start_ts else None
with open('compare_report.md', 'w') as fh:
    fh.write('# Cart Pricing Improvement Comparison\n\n')
    fh.write('**Start UTC**: {}\n\n'.format(time.asctime(time.gmtime(start_ts))))
    fh.write('**End UTC**: {}\n\n'.format(time.asctime(time.gmtime(end_ts))))
    fh.write('**Duration (s)**: {}\n\n'.format(elapsed))
    fh.write('## Summary\n')
    fh.write('- Project A (stale) refresh latency: {} ms\n'.format(pre.get('refresh_latency_ms')))
    fh.write('- Project B (reactive) server latency: {} ms\n'.format(post.get('server_latency_ms')))
    fh.write('\n## Correctness\n')
    fh.write('- Pre changed on click: {}\n'.format(pre.get('changed_on_click')))
    fh.write('- Post UI changed instantly: {}\n'.format(post.get('ui_changed')))
    fh.write('\n## Error handling\n')
    fh.write('- Post rollback on failure: {}\n'.format(post.get('rollback_on_fail')))
    fh.write('\n## Visuals\n')
    fh.write('![](/results/screenshot_pre_after_click.png)\n')
    fh.write('![](/results/screenshot_post_after_click.png)\n')
print('compare_report.md generated')
PY

# Stop static server
kill $HTTP_PID || true
popd > /dev/null

echo "All runs complete. Results are in results/ and compare_report.md"
