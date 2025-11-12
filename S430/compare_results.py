import json
import os

def load(path):
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return {}

pre = load('Project_A_PreImprove_Cart/results/results_pre.json')
post = load('Project_B_PostImprove_Cart/results/results_post.json')

md = []
md.append('# Compare Report: Cart UX Improvement')
md.append('')
md.append('## Executive Summary')
md.append('- Results pre: %d tests' % len(pre.get('tests', [])))
md.append('- Results post: %d tests' % len(post.get('tests', [])))
md.append('')
md.append('## Per-test comparison')
md.append('| Test | Pre pass | Post pass | Pre screenshot | Post screenshot |')
md.append('|------|----------|-----------|-----------------|------------------|')
for pre_t, post_t in zip(pre.get('tests', []), post.get('tests', [])):
    tid = pre_t['id']
    pre_pass = pre_t.get('pass')
    post_pass = post_t.get('pass')
    msrc = f'Project_A_PreImprove_Cart/screenshots/screenshot_pre_{tid}.png'
    psrc = f'Project_B_PostImprove_Cart/screenshots/screenshot_post_{tid}.png'
    row = f'| {tid} | {pre_pass} | {post_pass} | ![]({msrc}) | ![]({psrc}) |'
    md.append(row)

with open('compare_report.md','w') as f:
    f.write('\n'.join(md))
print('compare_report.md generated')
