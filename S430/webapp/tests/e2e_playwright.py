import time
import json
from playwright.sync_api import sync_playwright

OUTPUT_DIR = './results'

def measure_pre(page):
    # Pre: change qty and check stale behavior
    page.goto('http://localhost:3000')
    pre_qty = page.query_selector('#pre .quantity')
    pre_total = page.query_selector('#pre-total')
    start = time.time()
    # change qty without hitting refresh
    pre_qty.fill('3')
    # wait small time for potential auto update
    time.sleep(0.5)
    mid = time.time()
    # read total
    total_before = pre_total.text_content()
    # refresh via button
    page.click('#pre-refresh')
    # wait for network
    page.wait_for_timeout(600)
    total_after = pre_total.text_content()
    t_update = (time.time() - mid)*1000.0
    return {"total_before": total_before, "total_after": total_after, "latency_ms": t_update}


def measure_post(page):
    page.goto('http://localhost:3000')
    post_qty = page.query_selector('#post .quantity')
    post_total = page.query_selector('#post-total')
    # measure optimistic update latency
    post_qty.fill('4')
    start = time.time()
    # wait for total to change from initial
    t0 = time.time()
    # wait up to 3s
    for _ in range(30):
        if post_total.text_content() != '$39.98':
            break
        time.sleep(0.1)
    elapsed = (time.time() - start) * 1000.0
    return {"total_now": post_total.text_content(), "latency_ms": elapsed}


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        pre_result = measure_pre(page)
        page.screenshot(path='./results/screenshot_pre_1.png')
    post_result = measure_post(page)
    page.screenshot(path='./results/screenshot_post_1.png')

    # test invalid input and capture UI message
    page.goto('http://localhost:3000')
    page.fill('#post .quantity', '0')
    time.sleep(0.2)
    el = page.query_selector('#post .subtotal')
    invalid_msg = el.text_content() if el else ''

    browser.close()
    with open('./results/results_pre.json','w') as f:
        json.dump(pre_result,f,indent=2)
    with open('./results/log_pre.txt','w') as f:
        f.write(str(pre_result) + '\n')
    with open('./results/results_post.json','w') as f:
        json.dump(post_result,f,indent=2)
    with open('./results/log_post.txt','w') as f:
        f.write('invalid_msg: ' + (invalid_msg or '') + '\n')
if __name__ == '__main__':
    main()
