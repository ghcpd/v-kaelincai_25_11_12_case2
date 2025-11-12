from playwright.sync_api import sync_playwright
import time
import json

RESULTS = []

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto('http://localhost:3000/post/index.html')

    page.wait_for_selector('#total')
    t = page.locator('#total').text_content()
    initial_total = t.strip() if t else ''
    page.screenshot(path='../../results/screenshot_post_initial.png')

    # collect network timings for /api/cart POST
    timings = []
    def on_request(request):
        if request.method == 'POST' and '/api/cart' in request.url:
            request.t0 = time.time()
    def on_response(response):
        try:
            req = response.request
            if req.method == 'POST' and '/api/cart' in req.url and hasattr(req, 't0'):
                latency = (time.time() - req.t0) * 1000.0
                timings.append(latency)
        except Exception:
            pass

    page.on('request', on_request)
    page.on('response', on_response)

    # change quantity 1 to 3 (reactive cart should update instantly)
    page.fill('#qty-1', '3')
    time.sleep(0.3)
    t = page.locator('#total').text_content()
    after_change_total = t.strip() if t else ''
    page.screenshot(path='../../results/screenshot_post_after_change.png')

    RESULTS.append({
        'test': 'reactive_total_updates_on_input',
        'initial_total': initial_total,
        'after_change_total': after_change_total
    })

    # test invalid input
    page.fill('#qty-1', '0')
    time.sleep(0.2)
    err1 = page.is_visible('#err-1')
    t = page.locator('#total').text_content()
    total_when_invalid = t.strip() if t else ''
    page.screenshot(path='../../results/screenshot_post_invalid_input.png')

    RESULTS.append({
        'test': 'reactive_invalid_input_shows_error',
        'error_visible': err1,
        'total_when_invalid': total_when_invalid
    })

    # test deterministic rollback with simulate-fail-100
    # set to a known value first
    page.fill('#qty-1', '1')
    time.sleep(0.3)
    prev_val = page.locator('#qty-1').input_value()

    page.click('#simulate-fail-100')
    # attempt to change to 4
    page.fill('#qty-1', '4')
    time.sleep(1.0)
    # after failure, optimistic UI should rollback to previous value
    after_fail_val = page.locator('#qty-1').input_value()
    page.screenshot(path='../../results/screenshot_post_rollback.png')

    RESULTS.append({
        'test': 'reactive_failure_rolls_back',
        'prev_val': prev_val,
        'after_fail_val': after_fail_val
    })

    RESULTS.append({
        'test': 'network_timings',
        'latencies_ms': timings
    })

    with open('../../results/results_post.json', 'w') as f:
        json.dump(RESULTS, f, indent=2)

    browser.close()
