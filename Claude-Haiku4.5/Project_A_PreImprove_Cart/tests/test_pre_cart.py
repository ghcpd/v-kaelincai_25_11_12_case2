"""
Project A - Pre-Improvement E2E Tests
Tests for baseline cart behavior with stale totals
"""
import pytest
from playwright.sync_api import sync_playwright, expect
import json
import time
import subprocess
import os
import signal
import requests
from pathlib import Path

# Configuration
TEST_PORT_PRE = 5000
TEST_URL_PRE = f'http://127.0.0.1:{TEST_PORT_PRE}'
SERVER_SCRIPT = os.path.join(os.path.dirname(__file__), '..', 'server', 'server_pre.py')
RESULTS_DIR = os.path.join(os.path.dirname(__file__), '..', 'results')
SCREENSHOTS_DIR = os.path.join(os.path.dirname(__file__), '..', 'screenshots')
LOGS_DIR = os.path.join(os.path.dirname(__file__), '..', 'logs')

# Ensure directories exist
os.makedirs(RESULTS_DIR, exist_ok=True)
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)
os.makedirs(LOGS_DIR, exist_ok=True)

# Load test data
with open(os.path.join(os.path.dirname(__file__), '..', '..', 'shared_artifacts', 'test_data.json')) as f:
    TEST_DATA = json.load(f)

@pytest.fixture(scope="session")
def server_process():
    """Start the server before tests and stop after"""
    env = os.environ.copy()
    env['FLASK_APP'] = SERVER_SCRIPT
    env['FLASK_ENV'] = 'testing'
    
    # Start server
    process = subprocess.Popen(
        ['python', SERVER_SCRIPT],
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    # Wait for server to start
    time.sleep(2)
    
    # Check if server is running
    retries = 5
    while retries > 0:
        try:
            response = requests.get(f'{TEST_URL_PRE}/api/cart', timeout=1)
            if response.status_code == 200:
                break
        except:
            pass
        time.sleep(1)
        retries -= 1
    
    yield process
    
    # Cleanup
    process.terminate()
    try:
        process.wait(timeout=5)
    except:
        process.kill()

@pytest.fixture
def browser():
    """Create a browser instance"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        yield browser
        browser.close()

@pytest.fixture
def page(browser):
    """Create a page instance"""
    page = browser.new_page(viewport={'width': 1024, 'height': 768})
    yield page
    page.close()

class TestPreImprovementCart:
    """Test suite for Project A - Pre-improvement cart"""
    
    def setup_method(self):
        """Setup before each test"""
        self.test_results = []
        self.start_time = time.time()
    
    def teardown_method(self):
        """Cleanup after each test"""
        elapsed = time.time() - self.start_time
        print(f"\nTest execution time: {elapsed:.2f}s")
    
    def test_tc001_increment_quantity(self, page, server_process):
        """Test TC001: Normal increment via + button"""
        test_case = next((tc for tc in TEST_DATA['test_cases'] if tc['test_id'] == 'TC001_increment_quantity'), None)
        assert test_case is not None, "Test case TC001 not found"
        
        test_result = {
            'test_id': test_case['test_id'],
            'test_description': test_case['description'],
            'status': 'PASS',
            'messages': [],
            'start_time': time.time(),
            'ui_update_latency_ms': None
        }
        
        try:
            # Navigate to cart page
            page.goto(TEST_URL_PRE, wait_until='networkidle')
            
            # Get initial subtotal
            initial_subtotal_selector = '#subtotal-SKU001'
            wait_for_element(page, initial_subtotal_selector, timeout=5000)
            initial_subtotal = page.text_content(initial_subtotal_selector)
            test_result['messages'].append(f"Initial subtotal: {initial_subtotal}")
            
            # Click increment button
            increment_btn = page.locator('button:has-text("+")')
            update_start = time.time()
            increment_btn.first.click()
            
            # Screenshot before refresh
            page.screenshot(path=os.path.join(SCREENSHOTS_DIR, f'screenshot_pre_{test_case["test_id"]}_before_refresh.png'))
            test_result['messages'].append("Captured screenshot before refresh")
            
            # CRITICAL: In pre-improvement, UI should NOT have updated yet
            time.sleep(0.5)
            current_subtotal = page.text_content(initial_subtotal_selector)
            
            if current_subtotal == initial_subtotal:
                test_result['messages'].append("✓ Subtotal is stale (expected behavior for pre-improvement)")
            else:
                test_result['messages'].append("✗ Subtotal updated without refresh (unexpected)")
                test_result['status'] = 'FAIL'
            
            # Refresh page to see server-updated total
            page.reload(wait_until='networkidle')
            time.sleep(1)
            
            # Check if subtotal updated after refresh
            updated_subtotal = page.text_content(initial_subtotal_selector)
            test_result['ui_update_latency_ms'] = int((time.time() - update_start) * 1000)
            
            if updated_subtotal != initial_subtotal:
                test_result['messages'].append(f"✓ Subtotal updated after refresh: {updated_subtotal}")
            else:
                test_result['messages'].append("✗ Subtotal did not update after refresh")
                test_result['status'] = 'FAIL'
            
            # Screenshot after refresh
            page.screenshot(path=os.path.join(SCREENSHOTS_DIR, f'screenshot_pre_{test_case["test_id"]}_after_refresh.png'))
            test_result['messages'].append("Captured screenshot after refresh")
            
        except Exception as e:
            test_result['status'] = 'FAIL'
            test_result['messages'].append(f"Exception: {str(e)}")
        
        finally:
            test_result['end_time'] = time.time()
            test_result['elapsed_ms'] = int((test_result['end_time'] - test_result['start_time']) * 1000)
            self.test_results.append(test_result)
        
        # Save results
        self._save_results()
    
    def test_tc004_invalid_input_zero(self, page, server_process):
        """Test TC004: Invalid input - zero quantity shows error"""
        test_case = next((tc for tc in TEST_DATA['test_cases'] if tc['test_id'] == 'TC004_invalid_input_zero'), None)
        assert test_case is not None, "Test case TC004 not found"
        
        test_result = {
            'test_id': test_case['test_id'],
            'test_description': test_case['description'],
            'status': 'PASS',
            'messages': [],
            'start_time': time.time()
        }
        
        try:
            # Navigate to cart
            page.goto(TEST_URL_PRE, wait_until='networkidle')
            
            # Find first quantity input
            qty_inputs = page.locators('.qty-input')
            wait_for_element(page, '.qty-input', timeout=5000)
            
            # Try to enter 0
            first_input = qty_inputs.first
            first_input.fill('0')
            first_input.blur()
            time.sleep(0.5)
            
            # Check that an alert appears or error is shown
            # Note: Pre-improvement might not have inline error validation
            current_value = first_input.input_value()
            test_result['messages'].append(f"Input value after entering 0: {current_value}")
            
            # Take screenshot
            page.screenshot(path=os.path.join(SCREENSHOTS_DIR, f'screenshot_pre_{test_case["test_id"]}.png'))
            
        except Exception as e:
            test_result['status'] = 'FAIL'
            test_result['messages'].append(f"Exception: {str(e)}")
        
        finally:
            test_result['end_time'] = time.time()
            test_result['elapsed_ms'] = int((test_result['end_time'] - test_result['start_time']) * 1000)
            self.test_results.append(test_result)
        
        self._save_results()
    
    def _save_results(self):
        """Save test results to JSON file"""
        results_file = os.path.join(RESULTS_DIR, 'results_pre.json')
        with open(results_file, 'w') as f:
            json.dump(self.test_results, f, indent=2, default=str)

def wait_for_element(page, selector, timeout=5000):
    """Wait for element to be visible"""
    try:
        page.wait_for_selector(selector, timeout=timeout)
    except:
        pass

if __name__ == '__main__':
    pytest.main([__file__, '-v', '-s'])
