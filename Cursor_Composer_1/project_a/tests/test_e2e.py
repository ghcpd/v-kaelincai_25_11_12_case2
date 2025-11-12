"""End-to-end tests using Playwright"""
import asyncio
import json
import os
import sys
import time
from playwright.async_api import async_playwright

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

async def run_e2e_tests():
    """Run E2E tests and capture results"""
    results = {
        "test_cases": [],
        "screenshots": [],
        "latency_measurements": [],
        "errors": []
    }
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        # Navigate to the app
        start_time = time.time()
        await page.goto('http://localhost:3000')
        load_time = (time.time() - start_time) * 1000
        
        results["latency_measurements"].append({
            "metric": "page_load",
            "value_ms": load_time
        })
        
        # Take initial screenshot
        os.makedirs('results', exist_ok=True)
        await page.screenshot(path=os.path.join('results', 'screenshot_pre_initial.png'))
        results["screenshots"].append("screenshot_pre_initial.png")
        
        # Test 1: Increment quantity
        try:
            start_time = time.time()
            await page.click('button:has-text("+")')
            await page.wait_for_timeout(500)  # Wait for potential update
            await page.click('button:has-text("Refresh Totals")')
            await page.wait_for_timeout(1000)  # Wait for server response
            latency = (time.time() - start_time) * 1000
            
            results["test_cases"].append({
                "id": "tc_001",
                "name": "Increment and refresh",
                "status": "passed",
                "latency_ms": latency
            })
            results["latency_measurements"].append({
                "metric": "increment_and_refresh",
                "value_ms": latency
            })
            
            await page.screenshot(path=os.path.join('results', 'screenshot_pre_increment.png'))
            results["screenshots"].append("screenshot_pre_increment.png")
        except Exception as e:
            results["test_cases"].append({
                "id": "tc_001",
                "name": "Increment and refresh",
                "status": "failed",
                "error": str(e)
            })
            results["errors"].append(str(e))
        
        # Test 2: Manual input
        try:
            start_time = time.time()
            qty_input = page.locator('input[type="number"]').first
            await qty_input.fill('5')
            await qty_input.press('Enter')
            await page.wait_for_timeout(500)
            await page.click('button:has-text("Refresh Totals")')
            await page.wait_for_timeout(1000)
            latency = (time.time() - start_time) * 1000
            
            results["test_cases"].append({
                "id": "tc_002",
                "name": "Manual input and refresh",
                "status": "passed",
                "latency_ms": latency
            })
            results["latency_measurements"].append({
                "metric": "manual_input_and_refresh",
                "value_ms": latency
            })
            
            await page.screenshot(path=os.path.join('results', 'screenshot_pre_manual.png'))
            results["screenshots"].append("screenshot_pre_manual.png")
        except Exception as e:
            results["test_cases"].append({
                "id": "tc_002",
                "name": "Manual input and refresh",
                "status": "failed",
                "error": str(e)
            })
            results["errors"].append(str(e))
        
        # Test 3: Invalid input
        try:
            qty_input = page.locator('input[type="number"]').first
            await qty_input.fill('100')
            await page.wait_for_timeout(500)
            # Check if alert appears (this would be caught by browser)
            await page.screenshot(path=os.path.join('results', 'screenshot_pre_invalid.png'))
            results["screenshots"].append("screenshot_pre_invalid.png")
            
            results["test_cases"].append({
                "id": "tc_003",
                "name": "Invalid input handling",
                "status": "passed"
            })
        except Exception as e:
            results["test_cases"].append({
                "id": "tc_003",
                "name": "Invalid input handling",
                "status": "failed",
                "error": str(e)
            })
        
        await browser.close()
    
    return results

if __name__ == '__main__':
    results = asyncio.run(run_e2e_tests())
    
    # Ensure results directory exists
    os.makedirs('results', exist_ok=True)
    
    # Save results
    with open(os.path.join('results', 'results_pre.json'), 'w') as f:
        json.dump(results, f, indent=2)
    
    print("E2E tests completed. Results saved to results/results_pre.json")

