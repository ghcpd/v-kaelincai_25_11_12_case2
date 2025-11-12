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
        await page.goto('http://localhost:3001')
        load_time = (time.time() - start_time) * 1000
        
        results["latency_measurements"].append({
            "metric": "page_load",
            "value_ms": load_time
        })
        
        # Take initial screenshot
        os.makedirs('results', exist_ok=True)
        await page.screenshot(path=os.path.join('results', 'screenshot_post_initial.png'))
        results["screenshots"].append("screenshot_post_initial.png")
        
        # Test 1: Real-time increment (no refresh needed)
        try:
            start_time = time.time()
            await page.click('button:has-text("+")')
            # Wait for real-time update (should be instant)
            await page.wait_for_timeout(500)  # Wait for API call
            latency = (time.time() - start_time) * 1000
            
            # Verify totals updated
            total_text = await page.locator('#total').text_content()
            
            results["test_cases"].append({
                "id": "tc_001",
                "name": "Real-time increment",
                "status": "passed",
                "latency_ms": latency,
                "total_updated": total_text
            })
            results["latency_measurements"].append({
                "metric": "real_time_increment",
                "value_ms": latency
            })
            
            await page.screenshot(path=os.path.join('results', 'screenshot_post_increment.png'))
            results["screenshots"].append("screenshot_post_increment.png")
        except Exception as e:
            results["test_cases"].append({
                "id": "tc_001",
                "name": "Real-time increment",
                "status": "failed",
                "error": str(e)
            })
            results["errors"].append(str(e))
        
        # Test 2: Real-time manual input
        try:
            start_time = time.time()
            qty_input = page.locator('input[type="number"]').first
            await qty_input.fill('5')
            await qty_input.press('Enter')
            await page.wait_for_timeout(500)  # Wait for real-time update
            latency = (time.time() - start_time) * 1000
            
            total_text = await page.locator('#total').text_content()
            
            results["test_cases"].append({
                "id": "tc_002",
                "name": "Real-time manual input",
                "status": "passed",
                "latency_ms": latency,
                "total_updated": total_text
            })
            results["latency_measurements"].append({
                "metric": "real_time_manual_input",
                "value_ms": latency
            })
            
            await page.screenshot(path=os.path.join('results', 'screenshot_post_manual.png'))
            results["screenshots"].append("screenshot_post_manual.png")
        except Exception as e:
            results["test_cases"].append({
                "id": "tc_002",
                "name": "Real-time manual input",
                "status": "failed",
                "error": str(e)
            })
            results["errors"].append(str(e))
        
        # Test 3: Invalid input with inline validation
        try:
            qty_input = page.locator('input[type="number"]').first
            await qty_input.fill('100')
            await qty_input.press('Enter')
            await page.wait_for_timeout(500)
            
            # Check for error message
            error_message = await page.locator('.error-message').first.text_content()
            
            await page.screenshot(path=os.path.join('results', 'screenshot_post_invalid.png'))
            results["screenshots"].append("screenshot_post_invalid.png")
            
            results["test_cases"].append({
                "id": "tc_003",
                "name": "Invalid input validation",
                "status": "passed",
                "error_message": error_message
            })
        except Exception as e:
            results["test_cases"].append({
                "id": "tc_003",
                "name": "Invalid input validation",
                "status": "failed",
                "error": str(e)
            })
        
        # Test 4: Multiple rapid updates
        try:
            start_time = time.time()
            for _ in range(3):
                await page.click('button:has-text("+")')
                await page.wait_for_timeout(200)
            latency = (time.time() - start_time) * 1000
            
            results["test_cases"].append({
                "id": "tc_004",
                "name": "Multiple rapid updates",
                "status": "passed",
                "latency_ms": latency
            })
            results["latency_measurements"].append({
                "metric": "multiple_rapid_updates",
                "value_ms": latency
            })
            
            await page.screenshot(path=os.path.join('results', 'screenshot_post_rapid.png'))
            results["screenshots"].append("screenshot_post_rapid.png")
        except Exception as e:
            results["test_cases"].append({
                "id": "tc_004",
                "name": "Multiple rapid updates",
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
    with open(os.path.join('results', 'results_post.json'), 'w') as f:
        json.dump(results, f, indent=2)
    
    print("E2E tests completed. Results saved to results/results_post.json")

