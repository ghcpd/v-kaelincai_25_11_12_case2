from playwright.sync_api import sync_playwright
import time
import json

OUT_JSON = 'results/results_pre.json'
SCREEN_PREFIX = 'results/screenshot_pre'

def run_case():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        # try pointing at the network server, fall back to a file URL if the static server isn't running
        try:
            page.goto('http://localhost:3000')
        except Exception:
            # fallback for local environment where the file path has to be absolute
            import os
            page.goto('file:///' + os.path.abspath('index.html').replace('\\','/'))

        # wait for initial render
        page.wait_for_selector('#items-a .inc')
        page.wait_for_selector('#items-a input')
        page.wait_for_selector('#total-a')

        inc = page.query_selector('#items-a .inc')
        qty_input = page.query_selector('#items-a input')
        total_el = page.query_selector('#total-a')

        before_qty = int(qty_input.get_attribute('value') or '0')
        before_total = float(total_el.inner_text() or '0')

        # click inc (should not change total in Project A)
        inc.click()
        # allow UI update of per-row but not yet refreshed total
        page.wait_for_timeout(250)
        after_qty = int(qty_input.get_attribute('value') or '0')
        after_total = float(total_el.inner_text() or '0')

        # assert that the displayed total didn't change
        changed_on_click = (after_total != before_total)

        # now click Refresh totals, measure latency
        start = time.time()
        page.click('#refresh-a')
        # wait for a small window to let server update the total display
        page.wait_for_timeout(350)
        end = time.time()
        updated_total = float(total_el.inner_text() or '0')
        latency_ms = int((end-start) * 1000)

        page.screenshot(path=f'{SCREEN_PREFIX}_after_click.png', full_page=True)
        # Save results
        result = {
            'before_qty': before_qty,
            'after_qty': after_qty,
            'before_total': before_total,
            'after_total': updated_total,
            'changed_on_click': changed_on_click,
            'refresh_latency_ms': latency_ms
        }
        with open(OUT_JSON, 'w') as fh:
            json.dump(result, fh, indent=2)
        print('Results saved to', OUT_JSON)
        browser.close()

if __name__ == '__main__':
    run_case()
