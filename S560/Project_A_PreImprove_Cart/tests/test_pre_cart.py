import json
import subprocess
import time
import os
import signal
import pytest
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SERVER_PATH = os.path.join(ROOT, 'Project_A_PreImprove_Cart', 'server', 'server_pre.py')
BASE_URL = 'http://localhost:5001'
TEST_DATA = os.path.join(ROOT, 'data', 'test_data.json')


def start_server():
    proc = subprocess.Popen(['python', SERVER_PATH], cwd=os.path.dirname(SERVER_PATH))
    # Wait for server to start
    time.sleep(1)
    return proc


def stop_server(proc):
    if proc:
        proc.terminate()
        try:
            proc.wait(timeout=2)
        except Exception:
            proc.kill()


@pytest.fixture(scope='module')
def server_process():
    proc = start_server()
    yield proc
    stop_server(proc)


def get_text(page, selector):
    e = page.query_selector(selector)
    return e.inner_text().strip() if e else ''


def take_screenshot(page, testid):
    out_dir = os.path.join(ROOT, 'Project_A_PreImprove_Cart', 'screenshots')
    os.makedirs(out_dir, exist_ok=True)
    fname = os.path.join(out_dir, f'screenshot_pre_{testid}.png')
    page.screenshot(path=fname, full_page=True)
    return fname


def test_pre_cart_behavior(server_process):
    with open(TEST_DATA) as fh:
        test_cases = json.load(fh)
    spw = sync_playwright().start()
    browser = spw.chromium.launch(headless=True)
    context = browser.new_context()
    page = context.new_page()
    page.goto(BASE_URL + '/')
    time.sleep(0.2)

    initial_total_text = get_text(page, '#cart_total')

    results = []
    for case in test_cases:
        cid = case['id']
        # Locate input by item id
        item_id = case['initial_cart']['items'][0]['item_id']
        qty_input_selector = f'input[data-item-id="{item_id}"]'
        if page.query_selector(qty_input_selector) is None:
            # Page may show different initial set; reload main page
            page.reload()
            time.sleep(0.1)
        # Capture before state
        before_total = get_text(page, '#cart_total')

        # Perform actions (click or type)
        for action in case['action_sequence']:
            if action['action'] == 'click':
                # apply each click times
                for _ in range(action.get('times', 1)):
                    btn_action = 'incr' if action['target'] == 'qty_incr' else 'decr'
                    btn_sel = f'button[data-action="{btn_action}"][data-item-id="{action["item_id"]}"]'
                    page.click(btn_sel)
                    time.sleep(0.05)
            elif action['action'] == 'type':
                page.fill(qty_input_selector, str(action['value']))
                # Trigger change event
                page.dispatch_event(qty_input_selector, 'change')
                time.sleep(0.05)

        # Capture immediate UI state (should be stale in pre-improvement)
        immediate_total = get_text(page, '#cart_total')
        screenshot = take_screenshot(page, cid)

        # Check that totals remain stale or unchanged immediately after update
        stale_or_unchanged = (immediate_total == before_total)

        # Then reload to get server-canonical state
        page.reload()
        time.sleep(0.2)
        after_total = get_text(page, '#cart_total')

        results.append({
            'id': cid,
            'before_total': before_total,
            'immediate_total': immediate_total,
            'after_total': after_total,
            'stale_behavior': stale_or_unchanged,
            'screenshot': screenshot
        })

    page.close()
    context.close()
    browser.close()
    spw.stop()

    # Save results
    out_file = os.path.join(ROOT, 'Project_A_PreImprove_Cart', 'results', 'results_pre.json')
    os.makedirs(os.path.dirname(out_file), exist_ok=True)
    with open(out_file, 'w') as fh:
        json.dump(results, fh, indent=2)

    # Basic assertions: at least one case shows stale behavior
    assert any(r['stale_behavior'] for r in results)
