import json
import os
import subprocess
import time
import pytest
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
TEST_DATA = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'shared', 'test_data.json'))


def start_server():
    cmd = ['python', 'server/server_post.py']
    p = subprocess.Popen(cmd, cwd=ROOT)
    time.sleep(1)
    return p


def stop_server(p):
    p.terminate()
    p.wait()


def test_reactive_updates_and_validation():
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
        page.goto('http://localhost:5002')
        for t in tests:
            tid = t['id']
            if tid == 'TC1':
                total_before = page.text_content('#total')
                start = time.time()
                page.click('button.incr[data-sku="SKU1"]')
                # poll for change
                end = start
                while end - start < 1.0:
                    total_after = page.text_content('#total')
                    if total_after != total_before:
                        break
                    time.sleep(0.01)
                    end = time.time()
                latency = (end - start) * 1000.0
                page.screenshot(path=f'../screenshots/screenshot_post_{tid}.png')
                results.append({'id': tid, 'pass': total_before != total_after, 'latency_ms': latency})
            if tid == 'TC2':
                input_sel = 'input.qty[data-sku="SKU2"]'
                page.fill(input_sel, '5')
                page.dispatch_event(input_sel, 'blur')
                # should show subtotal 25.00
                subtotal = page.text_content('.cart-item:nth-child(2) .subtotal')
                page.screenshot(path=f'../screenshots/screenshot_post_{tid}.png')
                results.append({'id': tid, 'pass': '25.00' in subtotal})
            if tid == 'TC3':
                input_sel = 'input.qty[data-sku="SKU3"]'
                page.fill(input_sel, '0')
                page.dispatch_event(input_sel, 'blur')
                # inline error
                err = page.text_content('.cart-item:nth-child(3) .error')
                page.screenshot(path=f'../screenshots/screenshot_post_{tid}.png')
                results.append({'id': tid, 'pass': 'Quantity must be 1–99' in err})
            if tid == 'TC4':
                input_sel = 'input.qty[data-sku="SKU4"]'
                page.fill(input_sel, '10000')
                page.dispatch_event(input_sel, 'blur')
                err = page.text_content('.cart-item:nth-child(4) .error')
                page.screenshot(path=f'../screenshots/screenshot_post_{tid}.png')
                results.append({'id': tid, 'pass': 'Quantity must be 1–99' in err})
            if tid == 'TC5':
                # instruct server to fail the next update for SKU5
                page.evaluate("() => fetch('/api/simulate_fail_once?sku=SKU5')")
                # now click +; the optimistic update will be rolled back on server rejection
                page.click('button.incr[data-sku="SKU5"]')
                time.sleep(0.5)
                page.screenshot(path=f'../screenshots/screenshot_post_{tid}.png')
                # Expected behavior: UI rolled back (or error shown). We assume roll back to 1
                qty = page.get_attribute('input.qty[data-sku="SKU5"]', 'value')
                results.append({'id': tid, 'pass': qty == '1'})
        browser.close()
    # Save network and console logs
    with open('../logs/log_post.txt', 'w') as f:
        f.write('NETWORK:\n')
        json.dump(network, f, indent=2)
        f.write('\nCONSOLE:\n')
        json.dump(console_logs, f, indent=2)
    stop_server(server)
    out = {'tests': results, 'network': network, 'console': console_logs}
    with open('../results/results_post.json', 'w') as f:
        json.dump(out, f, indent=2)
    # require all pass
    assert all(r['pass'] for r in results)
