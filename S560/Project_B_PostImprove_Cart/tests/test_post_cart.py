import json
import subprocess
import time
import os
import signal
import pytest
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SERVER_PATH = os.path.join(ROOT, 'Project_B_PostImprove_Cart', 'server', 'server_post.py')
BASE_URL = 'http://localhost:5002'
TEST_DATA = os.path.join(ROOT, 'data', 'test_data.json')


def start_server():
    proc = subprocess.Popen(['python', SERVER_PATH], cwd=os.path.dirname(SERVER_PATH))
    time.sleep(0.5)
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


def take_screenshot(page, testid, suffix='post'):
    out_dir = os.path.join(ROOT, 'Project_B_PostImprove_Cart', 'screenshots')
    os.makedirs(out_dir, exist_ok=True)
    fname = os.path.join(out_dir, f'screenshot_{suffix}_{testid}.png')
    page.screenshot(path=fname, full_page=True)
    return fname


def test_post_cart_reactive_update_and_rollbacks(server_process):
    with open(TEST_DATA) as fh:
        test_cases = json.load(fh)
    spw = sync_playwright().start()
    browser = spw.chromium.launch(headless=True)
    context = browser.new_context()
    page = context.new_page()
    page.goto(BASE_URL + '/')
    time.sleep(0.2)

    results = []
    for case in test_cases:
        cid = case['id']
        item_id = case['initial_cart']['items'][0]['item_id']
        qty_input_selector = f'input[data-item-id="{item_id}"]'
        if page.query_selector(qty_input_selector) is None:
            page.reload(); time.sleep(0.1)

        before_total = get_text(page, '#cart_total')
        # set data-old on input to reflect original qty
        input_el = page.query_selector(qty_input_selector)
        page.eval_on_selector(qty_input_selector, "el => el.setAttribute('data-old', '" + str(case['initial_cart']['items'][0]['quantity']) + "')")

        # Set simulate flag if needed (network failure test)
        if case['id'] == 'case_05_network_failure':
            page.eval_on_selector(qty_input_selector, "el => el.setAttribute('data-simulate','fail')")

        for action in case['action_sequence']:
            if action['action'] == 'click':
                for _ in range(action.get('times',1)):
                    btn_action = 'incr' if action['target']=='qty_incr' else 'decr'
                    btn_sel = f'button[data-action="{btn_action}"][data-item-id="{action["item_id"]}"]'
                    page.click(btn_sel)
                    time.sleep(0.05)
            elif action['action'] == 'type':
                page.fill(qty_input_selector, str(action['value']))
                page.dispatch_event(qty_input_selector, 'change')
                time.sleep(0.05)

        # immediate total should be updated in reactive UI
        immediate_total = get_text(page, '#cart_total')
        screenshot = take_screenshot(page, cid, suffix='post')

        # for simulated network failure test case, we can send an update with 'simulate': 'fail' to server
        # but our UI's optimistic update will revert after server error
        # For test we will detect 'Server failed' message in toast for that case
        toast_text = get_text(page, '#toast') or ''

        # After waiting a short time to allow server callback to process
        time.sleep(0.5)
        after_total = get_text(page, '#cart_total')

        results.append({
            'id': cid,
            'before_total': before_total,
            'immediate_total': immediate_total,
            'after_total': after_total,
            'toast_text': toast_text,
            'screenshot': screenshot
        })

    page.close()
    context.close()
    browser.close()
    spw.stop()

    out_file = os.path.join(ROOT, 'Project_B_PostImprove_Cart', 'results', 'results_post.json')
    os.makedirs(os.path.dirname(out_file), exist_ok=True)
    with open(out_file, 'w') as fh:
        json.dump(results, fh, indent=2)

    # Basic assertions: immediate_total should differ from before_total for at least one case
    assert any(r['immediate_total'] != r['before_total'] for r in results)
    # Ensure at least one rollback (for network failure) produced a visible toast
    assert any('Server failed' in (r['toast_text'] or '') or 'Network' in (r['toast_text'] or '') for r in results)
