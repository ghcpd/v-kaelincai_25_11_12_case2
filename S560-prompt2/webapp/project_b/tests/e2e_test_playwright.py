from playwright.sync_api import sync_playwright
import time, json

OUT_JSON = 'results/results_post.json'
SCREEN_PREFIX = 'results/screenshot_post'


def run_case():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        try:
            page.goto('http://localhost:3000')
        except Exception:
            import os
            page.goto('file:///' + os.path.abspath('index.html').replace('\\','/'))

        # wait for UI
        page.wait_for_selector('#items-b .inc')
        page.wait_for_selector('#items-b input')
        page.wait_for_selector('#total-b')

        inc = page.query_selector_all('#items-b .inc')[0]
        qty_input = page.query_selector_all('#items-b input')[0]
        total_el = page.query_selector('#total-b')

        previous_qty = int(qty_input.get_attribute('value') or '0')
        previous_total = float(total_el.inner_text() or '0')

        # Prepare to capture request timing
        t0 = None; t1 = None
        def on_request(request):
            nonlocal t0
            if 'http://localhost:5001/calc' in request.url and request.method == 'POST':
                t0 = time.time()
        def on_response(response):
            nonlocal t1
            if 'http://localhost:5001/calc' in response.url:
                t1 = time.time()
        page.on('request', on_request)
        page.on('response', on_response)

        # Click increment — should update UI immediately (optimistic)
        inc.click()
        page.wait_for_timeout(150)
        after_qty = int(qty_input.get_attribute('value') or '0')
        after_total = float(total_el.inner_text() or '0')
        ui_changed = (after_qty != previous_qty)

        # Wait for server response to arrive and compute server sync latency
        page.wait_for_timeout(800)
        server_latency = None
        if t0 and t1:
            server_latency = int((t1 - t0) * 1000)

        # Now test failure rollback: toggle simulate fail, click again, and verify rollback
        page.click('#simulate-fail')
        page.wait_for_timeout(200)
        prev_for_fail = int(qty_input.get_attribute('value') or '0')
        page.query_selector_all('#items-b .inc')[0].click()
        page.wait_for_timeout(400)
        after_fail_qty = int(qty_input.get_attribute('value') or '0')
        # If rollback happened, after_fail_qty should equal prev_for_fail
        rollback_happened = (after_fail_qty == prev_for_fail)

        page.screenshot(path=f'{SCREEN_PREFIX}_after_click.png', full_page=True)

        result = {
            'previous_qty': previous_qty,
            'after_qty': after_qty,
            'ui_changed': ui_changed,
            'server_latency_ms': server_latency,
            'rollback_on_fail': rollback_happened
        }
        with open(OUT_JSON, 'w') as fh:
            json.dump(result, fh, indent=2)
        print('Saved', OUT_JSON)
        browser.close()

if __name__ == '__main__':
    run_case()
