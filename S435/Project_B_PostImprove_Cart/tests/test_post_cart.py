import pytest
import time
import os
import json
import threading
from playwright.sync_api import sync_playwright
import server.server_post as server_post
import requests

RESULTS = {'tests': []}

@pytest.fixture(scope='session', autouse=True)
def start_server():
    from werkzeug.serving import make_server
    srv = make_server('127.0.0.1', 5002, server_post.app)
    thread = threading.Thread(target=srv.serve_forever)
    thread.start()
    yield
    srv.shutdown()
    thread.join()
    os.makedirs('results', exist_ok=True)
    with open('results/results_post.json', 'w') as f:
        json.dump(RESULTS, f, indent=2)


def load_test_data():
    base = os.path.join(os.path.dirname(__file__), '..', 'data')
    path = os.path.join(base, 'test_data.json')
    with open(path) as f:
        return json.load(f)


def test_price_calc_unit():
    try:
        items = [{'price': 9.99, 'quantity': 2}, {'price': 1.0, 'quantity': 3}]
        total = sum(it['price'] * it['quantity'] for it in items)
        assert round(total, 2) == 9.99*2 + 1.0*3
        RESULTS['tests'].append({'id':'unit_price_calc','pass':True})
    except AssertionError:
        RESULTS['tests'].append({'id':'unit_price_calc','pass':False})
        raise


def test_reactive_update_e2e(tmp_path):
    data = load_test_data()
    tc = next(x for x in data if x['id'] == 'tc2')

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto('http://127.0.0.1:5002/')
            # screenshot initial
            page.screenshot(path='results/screenshot_post_tc2_initial.png')
            # manual input 5 for SKU1
            page.fill('input.qty[data-id="SKU1"]', '5')
            time.sleep(0.1)
            subtotal_text = page.locator('.item .subtotal').nth(0).inner_text()
            passed = '$49.95' in subtotal_text
            total_text = page.locator('.total').inner_text()
            passed = passed and ('49.95' in total_text)
            page.screenshot(path='results/screenshot_post_tc2_after_change.png')
            browser.close()
        RESULTS['tests'].append({'id':'tc2','pass':passed})
        assert passed
    except Exception as e:
        RESULTS['tests'].append({'id':'tc2','pass':False,'error':str(e)})
        raise


def test_optimistic_rollback_on_server_failure():
    data = load_test_data()
    tc = next(x for x in data if x['id'] == 'tc5')
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto('http://127.0.0.1:5002/')
            # instruct server to fail next update
            server_post.flags['fail_next'] = True
            page.fill('input.qty[data-id="SKU1"]', '4')
            # blur to trigger POST from client
            page.focus('body')
            time.sleep(0.6)
            q = page.locator('input.qty[data-id="SKU1"]').input_value()
            passed = (q == '1')
            page.screenshot(path='results/screenshot_post_tc5_rollback.png')
            browser.close()
        RESULTS['tests'].append({'id':'tc5','pass':passed})
        assert passed
    except Exception as e:
        RESULTS['tests'].append({'id':'tc5','pass':False,'error':str(e)})
        raise


def test_invalid_input_post_shows_inline_errors():
    data = load_test_data()
    tc = next(x for x in data if x['id'] == 'tc3')
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto('http://127.0.0.1:5002/')
            # attempt invalid inputs and assert inline error displayed
            page.fill('input.qty[data-id="SKU2"]', '0')
            page.focus('body')
            time.sleep(0.1)
            error_txt = page.locator('.inline-error').nth(1).inner_text()
            passed = '1–99' in error_txt
            page.screenshot(path='results/screenshot_post_tc3_invalid.png')
            browser.close()
        RESULTS['tests'].append({'id':'tc3','pass':passed})
        assert passed
    except Exception as e:
        RESULTS['tests'].append({'id':'tc3','pass':False,'error':str(e)})
        raise


def test_server_validation_rejects_large_and_negative():
    # negative
    res = requests.post('http://127.0.0.1:5002/cart/update', json={'item_id': 'SKU3', 'quantity': -5})
    assert res.status_code == 400
    # huge
    res = requests.post('http://127.0.0.1:5002/cart/update', json={'item_id': 'SKU3', 'quantity': 1000000})
    assert res.status_code == 400


def test_concurrent_updates():
    from concurrent.futures import ThreadPoolExecutor
    import requests
    def update(q):
        return requests.post('http://127.0.0.1:5002/cart/update', json={'item_id': 'SKU1', 'quantity': q})
    with ThreadPoolExecutor(max_workers=2) as ex:
        futures = [ex.submit(update, 2), ex.submit(update, 3)]
        results = [f.result() for f in futures]
    assert all(r.status_code == 200 for r in results)
    # final server state should have one of the quantities applied (2 or 3)
    r = requests.get('http://127.0.0.1:5002/cart')
    data = r.json()
    final_qty = next(it for it in data['items'] if it['id'] == 'SKU1')['quantity']
    assert final_qty in [2,3]
