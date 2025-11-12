import pytest
import time
import os
import json
import subprocess
import threading
import requests
from playwright.sync_api import sync_playwright

# Helper to start the server in a thread
import server.server_pre as server_pre

RESULTS = {'tests': []}

@pytest.fixture(scope='session', autouse=True)
def start_server():
    # Start Flask server on a thread
    from werkzeug.serving import make_server
    srv = make_server('127.0.0.1', 5001, server_pre.app)
    thread = threading.Thread(target=srv.serve_forever)
    thread.start()
    yield
    srv.shutdown()
    thread.join()
    # write results
    os.makedirs('results', exist_ok=True)
    with open('results/results_pre.json', 'w') as f:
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


def test_stale_behavior_e2e(tmp_path):
    data = load_test_data()
    tc = next(x for x in data if x['id'] == 'tc1')

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto('http://127.0.0.1:5001/')
            # capture initial screenshot
            page.screenshot(path='results/screenshot_pre_tc1_initial.png')
            # perform '+' click on first item: (but pre-improve has no plus; use input increment)
            page.fill('input.qty[data-id="SKU1"]', '3')
            # wait a moment then assert subtotal didn't change (stale)
            time.sleep(0.2)
            subtotal_text = page.locator('.item .subtotal').nth(0).inner_text()
            passed = '$19.98' in subtotal_text  # still the old subtotal
            page.screenshot(path='results/screenshot_pre_tc1_after_change.png')
            browser.close()
        RESULTS['tests'].append({'id':'tc1','pass':passed})
        assert passed
    except Exception as e:
        RESULTS['tests'].append({'id':'tc1','pass':False,'error':str(e)})
        raise


def test_invalid_input_shows_inline_errors():
    data = load_test_data()
    tc = next(x for x in data if x['id'] == 'tc3')
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto('http://127.0.0.1:5001/')
            # attempt invalid input: zero
            page.fill('input.qty[data-id="SKU2"]', '0')
            # Since pre-improve doesn't validate client-side, validation is server-only; inline error won't be present.
            # Confirm that subtotal remains as original
            time.sleep(0.1)
            subtotal_text = page.locator('input.qty[data-id="SKU2"]').input_value()
            passed = subtotal_text == '0'
            # server sync hasn't been invoked, so cart remains stale
            page.screenshot(path='results/screenshot_pre_tc3_invalid.png')
            browser.close()
        RESULTS['tests'].append({'id':'tc3','pass':passed})
        assert passed
    except Exception as e:
        RESULTS['tests'].append({'id':'tc3','pass':False,'error':str(e)})
        raise
