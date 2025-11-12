import json, os

rp = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'results'))
pre_json = os.path.join(rp, 'results_pre.json')
post_json = os.path.join(rp, 'results_post.json')

report = []

pre = None
post = None
if os.path.exists(pre_json):
    with open(pre_json) as f:
        pre = json.load(f)
if os.path.exists(post_json):
    with open(post_json) as f:
        post = json.load(f)

md_lines = []
md_lines.append('# Compare Report')
md_lines.append('')
md_lines.append('## Summary')
if pre:
    md_lines.append('* Pre results found')
if post:
    md_lines.append('* Post results found')
md_lines.append('')

# parse latencies
pre_latencies = []
post_latencies = []
if pre:
    for entry in pre:
        if entry.get('test') == 'network_timings_get':
            pre_latencies.extend(entry.get('latencies_ms', []))
if post:
    for entry in post:
        if entry.get('test') == 'network_timings':
            post_latencies.extend(entry.get('latencies_ms', []))

md_lines.append('## Latency Measurements (ms)')
if pre_latencies:
    md_lines.append('* Pre: avg=%.2f ms, samples=%d' % (sum(pre_latencies)/len(pre_latencies), len(pre_latencies)))
else:
    md_lines.append('* Pre: no samples')
if post_latencies:
    md_lines.append('* Post: avg=%.2f ms, samples=%d' % (sum(post_latencies)/len(post_latencies), len(post_latencies)))
else:
    md_lines.append('* Post: no samples')

md_lines.append('')
md_lines.append('## Correctness and Behavior')
# check stale behavior
if pre:
    for entry in pre:
        if entry.get('test') == 'stale_total_unchanged_on_input':
            same = entry['initial_total'] == entry['after_change_total']
            md_lines.append('* Pre: totals unchanged on input: %s' % ('PASS' if same else 'FAIL'))
        if entry.get('test') == 'stale_total_changes_on_reload':
            md_lines.append('* Pre: totals updated on reload: %s' % ('PASS' if entry['after_reload_total'] != entry['initial_total'] else 'FAIL'))

if post:
    for entry in post:
        if entry.get('test') == 'reactive_total_updates_on_input':
            md_lines.append('* Post: totals updated on input: %s' % ('PASS' if entry['initial_total'] != entry['after_change_total'] else 'FAIL'))
        if entry.get('test') == 'reactive_invalid_input_shows_error':
            md_lines.append('* Post: invalid input shows error: %s' % ('PASS' if entry['error_visible'] else 'FAIL'))
        if entry.get('test') == 'reactive_failure_rolls_back':
            md_lines.append('* Post: failure causes rollback: %s' % ('PASS' if entry['prev_val'] == entry['after_fail_val'] else 'FAIL'))

md_lines.append('')
md_lines.append('## Visual Differences')
if os.path.exists(os.path.join(rp, 'screenshot_pre_initial.png')):
    md_lines.append('* Pre start screenshot: results/screenshot_pre_initial.png')
if os.path.exists(os.path.join(rp, 'screenshot_post_initial.png')):
    md_lines.append('* Post start screenshot: results/screenshot_post_initial.png')

with open('compare_report.md', 'w') as f:
    f.write('\n'.join(md_lines))

print('compare_report.md generated')
