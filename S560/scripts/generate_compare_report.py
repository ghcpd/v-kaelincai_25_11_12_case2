import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
PRE = os.path.join(ROOT, 'results', 'results_pre.json')
POST = os.path.join(ROOT, 'results', 'results_post.json')
OUT = os.path.join(ROOT, 'results', 'compare_report.md')
PRE_SCREEN_DIR = os.path.join(ROOT, 'Project_A_PreImprove_Cart', 'screenshots')
POST_SCREEN_DIR = os.path.join(ROOT, 'Project_B_PostImprove_Cart', 'screenshots')

import sys

start_time = sys.argv[1] if len(sys.argv) > 1 else None
end_time = sys.argv[2] if len(sys.argv) > 2 else None

pre = json.load(open(PRE)) if os.path.exists(PRE) else []
post = json.load(open(POST)) if os.path.exists(POST) else []

# Map by id
pre_map = {r['id']: r for r in pre}
post_map = {r['id']: r for r in post}

lines = []
lines.append('# Compare Report — Cart UX Improvement')
lines.append('')
lines.append('## Executive Summary')
lines.append('This report compares the pre-improvement (stale totals) behavior with the post-improvement (reactive UI, inline validation, optimistic sync with rollback) behavior.')
if start_time and end_time:
    from datetime import datetime
    fmt = '%Y-%m-%dT%H:%M:%SZ'
    try:
        s = datetime.strptime(start_time, fmt)
        e = datetime.strptime(end_time, fmt)
        duration = str(e - s)
    except Exception:
        duration = 'unknown'
    lines.append('')
    lines.append(f'- Tests started at: **{start_time}** and ended at: **{end_time}** (UTC) — duration: **{duration}**')
lines.append('')

lines.append('## Per-test Comparison')
lines.append('| Test ID | Title | Pre (immediate) | Post (immediate) | Pre (after reload) | Post (after sync) | Delta | Screenshot Pre | Screenshot Post |')
lines.append('|---|---|---|---|---|---|---|---|---|')

for testid in sorted(set(list(pre_map.keys()) + list(post_map.keys()))):
    p = pre_map.get(testid)
    q = post_map.get(testid)
    title = ''
    if p: title = p.get('id', '')
    pre_immediate = p['immediate_total'] if p else ''
    post_immediate = q['immediate_total'] if q else ''
    pre_after = p['after_total'] if p else ''
    post_after = q['after_total'] if q else ''
    delta = ''
    try:
        delta = (float(post_immediate.strip('$')) - float(pre_immediate.strip('$'))) if (pre_immediate and post_immediate) else ''
    except Exception:
        delta = ''
    pre_ss = os.path.join('..','Project_A_PreImprove_Cart','screenshots', f'screenshot_pre_{testid}.png')
    post_ss = os.path.join('..','Project_B_PostImprove_Cart','screenshots', f'screenshot_post_{testid}.png')
    lines.append(f'| {testid} | {title} | {pre_immediate} | {post_immediate} | {pre_after} | {post_after} | {delta} | ![]({pre_ss}) | ![]({post_ss}) |')

# Summary stats
lines.append('')
lines.append('## Summary Statistics')
pre_pass = sum(1 for r in pre if r['stale_behavior'])
post_success = sum(1 for r in post if r['immediate_total'] != r['before_total'])
lines.append(f'- Pre: {pre_pass}/{len(pre)} tests showed stale behavior (expected).')
lines.append(f'- Post: {post_success}/{len(post)} tests showed immediate UI update on quantity change (expected).')
lines.append('')
lines.append('---')
lines.append('Recommendations: Consider A/B testing rollout, error monitoring for optimistic rollbacks, i18n for currency formatting, and accessibility scans for screen readers announcing updated totals.')

with open(OUT, 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(lines))

print('Generated compare_report at', OUT)
