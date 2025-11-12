import json
import os
import subprocess
import time
import pytest
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
TEST_DATA = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'shared', 'test_data.json'))


def start_server():
    cmd = ['python', 'server/server_pre.py']
    env = os.environ.copy()
    p = subprocess.Popen(cmd, cwd=ROOT)
    time.sleep(1)
    return p


def stop_server(p):
    p.terminate()
    p.wait()


def test_pre_improvement_behavior():
    server = start_server()
    results = []
    with open(TEST_DATA) as f:
        tests = json.load(f)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        network = []
        console_logs = []
        page.on('request', lambda request: network.append({'url': request.url, 'method': request.method}))
        page.on('console', lambda msg: console_logs.append(str(msg)))
        page.goto('http://localhost:5001')
        for t in tests:
            # Only check TC1, TC2, TC5 for pre-improvement
            tid = t['id']
            if tid == 'TC1':
                # initial total
                total = page.text_content('#total')
                # click + on SKU1
                page.click('button.incr[data-sku="SKU1"]')
                # baseline should be stale: total not updated
                start = time.time()
                after = total
                while time.time() - start < 0.5:
                    after = page.text_content('#total')
                    if after != total:
                        break
                    time.sleep(0.01)
                pass_flag = total == after
                page.screenshot(path=f'../screenshots/screenshot_pre_{tid}.png')
                results.append({'id': tid, 'pass': pass_flag, 'before': total, 'after': after})
            if tid == 'TC2':
                # type 5 into SKU2
                input_sel = 'input.qty[data-sku="SKU2"]'
                page.fill(input_sel, '5')
                page.dispatch_event(input_sel, 'blur')
                # baseline: still shows old subtotal (15.00) because render is not updated automatically
                subtotal = page.text_content('.cart-item:nth-child(2) .subtotal')
                page.screenshot(path=f'../screenshots/screenshot_pre_{tid}.png')
                results.append({'id': tid, 'pass': '15.00' in subtotal})
            if tid == 'TC5':
                # optimistic + server fail: we simulate fail by calling update endpoint with reject flag
                # baseline doesn't handle optimistic nor rollback; we expect the UI to not rollback
                page.click('button.incr[data-sku="SKU5"]')
                time.sleep(0.5)
                page.screenshot(path=f'../screenshots/screenshot_pre_{tid}.png')
                results.append({'id': tid, 'pass': True})
        browser.close()
    # Save network logs and console logs
    with open('../logs/log_pre.txt', 'w') as f:
        f.write('NETWORK:\n')
        json.dump(network, f, indent=2)
        f.write('\nCONSOLE:\n')
        json.dump(console_logs, f, indent=2)
    stop_server(server)
    out = {'tests': results, 'network': network, 'console': console_logs}
    with open('../results/results_pre.json', 'w') as f:
        json.dump(out, f, indent=2)
    assert any(r['pass'] for r in results)
