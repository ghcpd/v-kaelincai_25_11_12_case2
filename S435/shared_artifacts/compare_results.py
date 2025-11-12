import json, os

pre = 'Project_A_PreImprove_Cart/results/results_pre.json'
post = 'Project_B_PostImprove_Cart/results/results_post.json'

report = ['# Compare Report\n']
report.append('## Executive Summary\n')
report.append('\n')

def safe_load(path):
    if not os.path.exists(path):
        return None
    with open(path) as f:
        return json.load(f)

rpre = safe_load(pre)
rpost = safe_load(post)

pass_pre = len([t for t in (rpre or {}).get('tests',[]) if t.get('pass')])
pass_post = len([t for t in (rpost or {}).get('tests',[]) if t.get('pass')])

total_pre = len((rpre or {}).get('tests', []))
total_post = len((rpost or {}).get('tests', []))

report.append(f'* Pre-improve pass rate: {pass_pre}/{total_pre}\n')
report.append(f'* Post-improve pass rate: {pass_post}/{total_post}\n')
report.append('\n## Per-test comparison\n')

all_tests = set([t.get('id') for t in (rpre or {}).get('tests',[])] + [t.get('id') for t in (rpost or {}).get('tests',[])])

for t in sorted(all_tests):
    report.append(f'### Test {t}\n')
    pre_t = next((x for x in (rpre or {}).get('tests',[]) if x.get('id')==t), None)
    post_t = next((x for x in (rpost or {}).get('tests',[]) if x.get('id')==t), None)
    report.append('| Stage | Pass | Details | Screenshot |\n')
    report.append('|---|---|---|---|\n')
    if pre_t:
        # search for screenshot in project results or screenshots folders
        pre_candidates = [f'Project_A_PreImprove_Cart/results/screenshot_pre_{t}.png', f'Project_A_PreImprove_Cart/screenshots/screenshot_pre_{t}.png']
        s_path = next((p for p in pre_candidates if os.path.exists(p)), None)
        s = f'![pre]({s_path})' if s_path else ''
        report.append(f'| Pre | {pre_t.get("pass")} | {pre_t.get("error","-")} | {s} |\n')
    else:
        report.append('| Pre | - | - | - |\n')
    if post_t:
        post_candidates = [f'Project_B_PostImprove_Cart/results/screenshot_post_{t}.png', f'Project_B_PostImprove_Cart/screenshots/screenshot_post_{t}.png']
        s_path = next((p for p in post_candidates if os.path.exists(p)), None)
        s = f'![post]({s_path})' if s_path else ''
        report.append(f'| Post | {post_t.get("pass")} | {post_t.get("error","-")} | {s} |\n')
    else:
        report.append('| Post | - | - | - |\n')
    report.append('\n')

with open('shared_artifacts/compare_report.md','w') as f:
    f.write('\n'.join(report))
print('compare_report.md written to shared_artifacts')
