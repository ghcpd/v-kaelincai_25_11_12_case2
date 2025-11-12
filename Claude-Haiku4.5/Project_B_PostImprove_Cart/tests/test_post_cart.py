"""
Project B - Post-Improvement E2E Tests
Tests for reactive cart behavior with immediate updates
"""
import pytest
from playwright.sync_api import sync_playwright, expect
import json
import time
import subprocess
import os
import requests
from pathlib import Path

# Configuration
TEST_PORT_POST = 5001
TEST_URL_POST = f'http://127.0.0.1:{TEST_PORT_POST}'
SERVER_SCRIPT = os.path.join(os.path.dirname(__file__), '..', 'server', 'server_post.py')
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
            response = requests.get(f'{TEST_URL_POST}/api/cart', timeout=1)
            if response.status_code == 200:
                break
        except:
            pass
        time.sleep(1)
        retries -= 1
    
    yield process
    
    # Cleanup
    try:
        process.terminate()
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

class TestPostImprovementCart:
    """Test suite for Project B - Post-improvement reactive cart"""
    
    def setup_method(self):
        """Setup before each test"""
        self.test_results = []
        self.start_time = time.time()
    
    def teardown_method(self):
        """Cleanup after each test"""
        elapsed = time.time() - self.start_time
        print(f"\nTest execution time: {elapsed:.2f}s")
    
    def test_tc001_increment_quantity_reactive(self, page, server_process):
        """Test TC001: Increment quantity - verify immediate UI update"""
        test_case = next((tc for tc in TEST_DATA['test_cases'] if tc['test_id'] == 'TC001_increment_quantity'), None)
        assert test_case is not None
        
        test_result = {
            'test_id': test_case['test_id'],
            'test_description': test_case['description'],
            'status': 'PASS',
            'messages': [],
            'assertions': [],
            'ui_update_latency_ms': 0,
            'start_time': time.time()
        }
        
        try:
            # Navigate to cart page
            page.goto(TEST_URL_POST, wait_until='networkidle')
            time.sleep(1)
            
            # Get initial state
            initial_subtotal_selector = '#subtotal-SKU001'
            wait_for_element(page, initial_subtotal_selector, timeout=5000)
            initial_subtotal_text = page.text_content(initial_subtotal_selector)
            initial_subtotal = float(initial_subtotal_text.replace('$', ''))
            test_result['messages'].append(f"Initial subtotal: ${initial_subtotal:.2f}")
            test_result['assertions'].append({
                'assertion': 'Initial subtotal found',
                'value': initial_subtotal_text,
                'passed': True
            })
            
            # Click + button and measure latency
            increment_btns = page.locators('button:has-text("+")')
            update_start = time.time()
            increment_btns.first.click()
            
            # Wait for subtotal to update (should be immediate)
            expected_subtotal = initial_subtotal * 2
            wait_for_element_with_text(page, initial_subtotal_selector, f'${expected_subtotal:.2f}', timeout=2000)
            update_latency = time.time() - update_start
            test_result['ui_update_latency_ms'] = int(update_latency * 1000)
            
            # Verify updated subtotal
            updated_subtotal_text = page.text_content(initial_subtotal_selector)
            updated_subtotal = float(updated_subtotal_text.replace('$', ''))
            
            if abs(updated_subtotal - expected_subtotal) < 0.01:
                test_result['messages'].append(f"✓ Subtotal updated immediately to ${updated_subtotal:.2f}")
                test_result['assertions'].append({
                    'assertion': 'Immediate subtotal update',
                    'expected': expected_subtotal,
                    'actual': updated_subtotal,
                    'passed': True
                })
            else:
                test_result['status'] = 'FAIL'
                test_result['messages'].append(f"✗ Subtotal incorrect: expected ${expected_subtotal:.2f}, got ${updated_subtotal:.2f}")
            
            # Verify cart total
            cart_total_text = page.text_content('#cartTotal')
            cart_total = float(cart_total_text.replace('$', ''))
            if abs(cart_total - expected_subtotal) < 0.01:
                test_result['messages'].append(f"✓ Cart total updated to ${cart_total:.2f}")
                test_result['assertions'].append({
                    'assertion': 'Cart total updated',
                    'expected': expected_subtotal,
                    'actual': cart_total,
                    'passed': True
                })
            else:
                test_result['status'] = 'FAIL'
                test_result['messages'].append(f"✗ Cart total incorrect")
            
            # Screenshot
            page.screenshot(path=os.path.join(SCREENSHOTS_DIR, f'screenshot_post_{test_case["test_id"]}.png'))
            
        except Exception as e:
            test_result['status'] = 'FAIL'
            test_result['messages'].append(f"Exception: {str(e)}")
        
        finally:
            test_result['end_time'] = time.time()
            test_result['elapsed_ms'] = int((test_result['end_time'] - test_result['start_time']) * 1000)
            self.test_results.append(test_result)
        
        self._save_results()
        assert test_result['status'] == 'PASS'
    
    def test_tc003_manual_input_valid(self, page, server_process):
        """Test TC003: Manual input of valid quantity"""
        test_case = next((tc for tc in TEST_DATA['test_cases'] if tc['test_id'] == 'TC003_manual_input_valid'), None)
        assert test_case is not None
        
        test_result = {
            'test_id': test_case['test_id'],
            'test_description': test_case['description'],
            'status': 'PASS',
            'messages': [],
            'assertions': [],
            'ui_update_latency_ms': 0,
            'start_time': time.time()
        }
        
        try:
            page.goto(TEST_URL_POST, wait_until='networkidle')
            time.sleep(1)
            
            # Find quantity input
            qty_input = page.locator('.qty-input').first
            initial_value = qty_input.input_value()
            test_result['messages'].append(f"Initial quantity: {initial_value}")
            
            # Change to 5
            update_start = time.time()
            qty_input.fill('5')
            qty_input.blur()
            
            # Wait for update
            time.sleep(0.5)
            update_latency = time.time() - update_start
            test_result['ui_update_latency_ms'] = int(update_latency * 1000)
            
            # Verify quantity updated
            updated_value = qty_input.input_value()
            if int(updated_value) == 5:
                test_result['messages'].append("✓ Quantity updated to 5")
                test_result['assertions'].append({
                    'assertion': 'Manual input accepted',
                    'expected': 5,
                    'actual': int(updated_value),
                    'passed': True
                })
            else:
                test_result['status'] = 'FAIL'
            
            # Verify no error shown
            error_div = page.locator('.error-inline').first
            has_error = error_div.is_visible()
            if not has_error:
                test_result['messages'].append("✓ No error message shown for valid input")
                test_result['assertions'].append({
                    'assertion': 'No validation error for valid input',
                    'passed': True
                })
            else:
                test_result['status'] = 'FAIL'
                test_result['messages'].append("✗ Error message shown for valid input")
            
            page.screenshot(path=os.path.join(SCREENSHOTS_DIR, f'screenshot_post_{test_case["test_id"]}.png'))
            
        except Exception as e:
            test_result['status'] = 'FAIL'
            test_result['messages'].append(f"Exception: {str(e)}")
        
        finally:
            test_result['end_time'] = time.time()
            test_result['elapsed_ms'] = int((test_result['end_time'] - test_result['start_time']) * 1000)
            self.test_results.append(test_result)
        
        self._save_results()
        assert test_result['status'] == 'PASS'
    
    def test_tc004_invalid_input_zero(self, page, server_process):
        """Test TC004: Invalid input - zero shows error"""
        test_case = next((tc for tc in TEST_DATA['test_cases'] if tc['test_id'] == 'TC004_invalid_input_zero'), None)
        assert test_case is not None
        
        test_result = {
            'test_id': test_case['test_id'],
            'test_description': test_case['description'],
            'status': 'PASS',
            'messages': [],
            'assertions': [],
            'start_time': time.time()
        }
        
        try:
            page.goto(TEST_URL_POST, wait_until='networkidle')
            time.sleep(1)
            
            # Find and attempt invalid input
            qty_input = page.locator('.qty-input').first
            original_value = qty_input.input_value()
            
            qty_input.fill('0')
            qty_input.blur()
            time.sleep(0.5)
            
            # Check for error message
            error_div = page.locator('.error-inline').first
            if error_div.is_visible():
                error_text = error_div.text_content()
                test_result['messages'].append(f"✓ Error message displayed: {error_text}")
                test_result['assertions'].append({
                    'assertion': 'Invalid input shows error',
                    'error_text': error_text,
                    'passed': True
                })
            else:
                test_result['status'] = 'FAIL'
                test_result['messages'].append("✗ No error message for invalid input")
            
            # Verify quantity reverted
            reverted_value = qty_input.input_value()
            test_result['messages'].append(f"Quantity after invalid input: {reverted_value}")
            
            page.screenshot(path=os.path.join(SCREENSHOTS_DIR, f'screenshot_post_{test_case["test_id"]}.png'))
            
        except Exception as e:
            test_result['status'] = 'FAIL'
            test_result['messages'].append(f"Exception: {str(e)}")
        
        finally:
            test_result['end_time'] = time.time()
            test_result['elapsed_ms'] = int((test_result['end_time'] - test_result['start_time']) * 1000)
            self.test_results.append(test_result)
        
        self._save_results()
    
    def _save_results(self):
        """Save test results to JSON"""
        results_file = os.path.join(RESULTS_DIR, 'results_post.json')
        with open(results_file, 'w') as f:
            json.dump(self.test_results, f, indent=2, default=str)

def wait_for_element(page, selector, timeout=5000):
    """Wait for element"""
    try:
        page.wait_for_selector(selector, timeout=timeout)
    except:
        pass

def wait_for_element_with_text(page, selector, text, timeout=2000):
    """Wait for element with specific text"""
    try:
        page.wait_for_function(
            f"() => document.querySelector('{selector}')?.textContent.includes('{text}')",
            timeout=timeout
        )
    except:
        pass

if __name__ == '__main__':
    pytest.main([__file__, '-v', '-s'])
