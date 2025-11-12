from playwright.sync_api import sync_playwright
import time
import json

RESULTS = []

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto('http://localhost:3000/pre/index.html')

    page.wait_for_selector('#total')
    t = page.locator('#total').text_content()
    initial_total = t.strip() if t else ''
    page.screenshot(path='../../results/screenshot_pre_initial.png')

    timings = []
    def pre_req(request):
        if request.method == 'GET' and '/api/cart' in request.url:
            request.t0 = time.time()
    def pre_res(response):
        try:
            req = response.request
            if req.method == 'GET' and '/api/cart' in req.url and hasattr(req, 't0'):
                timings.append((time.time() - req.t0)*1000.0)
        except Exception:
            pass
    page.on('request', pre_req)
    page.on('response', pre_res)

    # change quantity 1 to 3 (stale cart should not update instantly)
    page.fill('#qty-1', '3')
    time.sleep(0.5)
    t = page.locator('#total').text_content()
    after_change_total = t.strip() if t else ''
    page.screenshot(path='../../results/screenshot_pre_after_change.png')

    # ensure total did not change
    RESULTS.append({
        'test': 'stale_total_unchanged_on_input',
        'initial_total': initial_total,
        'after_change_total': after_change_total
    })

    RESULTS.append({ 'test': 'network_timings_get', 'latencies_ms': timings })

    # reload and check total updated
    page.reload()
    time.sleep(0.3)
    updated_total = page.locator('#total').text_content().strip()
    page.screenshot(path='../../results/screenshot_pre_after_reload.png')

    RESULTS.append({
        'test': 'stale_total_changes_on_reload',
        'after_reload_total': updated_total
    })

    with open('../../results/results_pre.json', 'w') as f:
        json.dump(RESULTS, f, indent=2)

    browser.close()
