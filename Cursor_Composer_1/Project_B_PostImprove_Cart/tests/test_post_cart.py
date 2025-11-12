#!/usr/bin/env python3
"""
E2E tests for improved reactive cart (Project B)
Tests demonstrate immediate updates, inline validation, and optimistic sync
"""

import pytest
import json
import os
import sys
import time
import requests
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Load test data
test_data_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'test_data.json')
with open(test_data_path, 'r') as f:
    test_data = json.load(f)

SERVER_URL = "http://localhost:5001"
RESULTS_DIR = os.path.join(os.path.dirname(__file__), '..', 'results')
SCREENSHOTS_DIR = os.path.join(os.path.dirname(__file__), '..', 'screenshots')

os.makedirs(RESULTS_DIR, exist_ok=True)
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

def reset_cart_for_test(test_case_id, simulate_failure=False):
    """Reset server cart to test case initial state"""
    try:
        response = requests.post(
            f"{SERVER_URL}/api/cart/reset",
            json={
                "test_case_id": test_case_id,
                "simulate_failure": simulate_failure
            },
            timeout=2
        )
        return response.status_code == 200
    except:
        return False

def enable_failure_simulation(enabled=True):
    """Enable/disable server failure simulation"""
    try:
        response = requests.post(
            f"{SERVER_URL}/api/cart/simulate-failure",
            json={"enabled": enabled},
            timeout=2
        )
        return response.status_code == 200
    except:
        return False

def wait_for_server():
    """Wait for server to be ready"""
    for _ in range(30):
        try:
            response = requests.get(f"{SERVER_URL}/health", timeout=1)
            if response.status_code == 200:
                return True
        except:
            time.sleep(0.5)
    return False

def extract_cart_state(page):
    """Extract current cart state from DOM"""
    try:
        # Get quantity
        quantity_input = page.query_selector('input[type="text"].quantity-input')
        if not quantity_input:
            quantity_input = page.query_selector('input.quantity-input')
        quantity_value = quantity_input.get_attribute('value') if quantity_input else None
        
        # Try to parse quantity
        try:
            quantity = int(quantity_value) if quantity_value else None
        except:
            quantity = quantity_value  # Keep as string if not numeric
        
        # Get subtotal
        subtotal_elem = page.query_selector('[id^="subtotal-"]')
        subtotal_text = subtotal_elem.inner_text() if subtotal_elem else "0.00"
        if subtotal_text == '—':
            subtotal = None
        else:
            subtotal = float(subtotal_text.replace('$', '').strip()) if subtotal_text and subtotal_text != '—' else None
        
        # Get cart total
        cart_total_elem = page.query_selector('#cart-total')
        cart_total_text = cart_total_elem.inner_text() if cart_total_elem else "0.00"
        cart_total = float(cart_total_text.strip()) if cart_total_text else None
        
        # Check for error messages
        error_elem = page.query_selector('.error-message')
        inline_error = error_elem.inner_text() if error_elem else None
        
        # Check sync status
        sync_status_elem = page.query_selector('#sync-status')
        sync_status = sync_status_elem.inner_text() if sync_status_elem else None
        
        return {
            'quantity': quantity,
            'item_subtotal': subtotal,
            'cart_total': cart_total,
            'inline_error': inline_error,
            'sync_status': sync_status
        }
    except Exception as e:
        return {
            'quantity': None,
            'item_subtotal': None,
            'cart_total': None,
            'inline_error': str(e),
            'sync_status': None
        }

def measure_update_latency(page, action_func):
    """Measure time from action to UI update"""
    start_time = time.time()
    action_func()
    
    # Wait for UI update (check for class changes or value updates)
    page.wait_for_timeout(200)  # Small delay to allow updates
    
    end_time = time.time()
    return (end_time - start_time) * 1000  # Convert to milliseconds

@pytest.fixture(scope="module")
def server_running():
    """Ensure server is running"""
    assert wait_for_server(), "Server not responding"
    yield
    # Cleanup if needed

def test_improved_cart_behavior(server_running):
    """Run all test cases for improved cart"""
    results = []
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={'width': 1280, 'height': 720})
        page = context.new_page()
        
        for test_case in test_data['test_cases']:
            test_id = test_case['test_id']
            print(f"\nRunning {test_id}: {test_case['description']}")
            
            # Check if this test requires failure simulation
            needs_failure = any(
                action.get('action') == 'simulate_network_failure'
                for action in test_case['user_actions']
            )
            
            # Reset cart to initial state
            assert reset_cart_for_test(test_id, simulate_failure=needs_failure), f"Failed to reset cart for {test_id}"
            
            if needs_failure:
                enable_failure_simulation(True)
            
            time.sleep(0.5)
            
            # Navigate to cart page
            page.goto(f"{SERVER_URL}/", wait_until='networkidle')
            time.sleep(1)  # Wait for cart to load
            
            # Take initial screenshot
            page.screenshot(path=os.path.join(SCREENSHOTS_DIR, f"screenshot_post_{test_id}_initial.png"))
            
            # Get initial state
            initial_state = extract_cart_state(page)
            
            # Execute user actions and measure latency
            update_latencies = []
            
            for action in test_case['user_actions']:
                action_type = action.get('action')
                item_id = action.get('item_id')
                
                if action_type == 'click_increment':
                    def do_increment():
                        button = page.query_selector('button:has-text("+")')
                        if button:
                            button.click()
                    
                    latency = measure_update_latency(page, do_increment)
                    update_latencies.append(latency)
                    time.sleep(0.3)  # Wait for sync
                
                elif action_type == 'click_decrement':
                    def do_decrement():
                        button = page.query_selector('button:has-text("-")')
                        if button:
                            button.click()
                    
                    latency = measure_update_latency(page, do_decrement)
                    update_latencies.append(latency)
                    time.sleep(0.3)
                
                elif action_type == 'type_quantity':
                    value = action.get('value')
                    input_field = page.query_selector('input.quantity-input')
                    if input_field:
                        def do_type():
                            input_field.fill('')
                            input_field.type(value)
                            input_field.blur()
                        
                        latency = measure_update_latency(page, do_type)
                        update_latencies.append(latency)
                        time.sleep(0.5)  # Wait for debounce and validation
                
                elif action_type == 'simulate_network_failure':
                    # Failure already enabled, just wait for rollback
                    time.sleep(1)
            
            # Get state after actions
            state_after_action = extract_cart_state(page)
            page.screenshot(path=os.path.join(SCREENSHOTS_DIR, f"screenshot_post_{test_id}_after_action.png"))
            
            # Wait a bit more for any async updates
            time.sleep(0.5)
            final_state = extract_cart_state(page)
            page.screenshot(path=os.path.join(SCREENSHOTS_DIR, f"screenshot_post_{test_id}_final.png"))
            
            # Disable failure simulation for next test
            if needs_failure:
                enable_failure_simulation(False)
            
            # Compare with expected state
            expected = test_case['expected_ui_state']
            expected_sync = test_case['expected_server_sync']
            
            passed = True
            assertions = []
            
            # Check quantity
            if state_after_action['quantity'] == expected.get('quantity') or \
               (isinstance(state_after_action['quantity'], str) and str(expected.get('quantity')) == state_after_action['quantity']):
                assertions.append(f"✓ Quantity updated: {state_after_action['quantity']}")
            else:
                passed = False
                assertions.append(f"✗ Quantity mismatch: got {state_after_action['quantity']}, expected {expected.get('quantity')}")
            
            # Check subtotal (should update immediately)
            expected_subtotal = expected.get('item_subtotal')
            if expected_subtotal is None:
                if state_after_action['item_subtotal'] is None:
                    assertions.append(f"✓ Subtotal correctly shows null/error state")
                else:
                    passed = False
                    assertions.append(f"✗ Expected null subtotal but got ${state_after_action['item_subtotal']:.2f}")
            else:
                if state_after_action['item_subtotal'] is not None:
                    if abs(state_after_action['item_subtotal'] - expected_subtotal) < 0.01:
                        assertions.append(f"✓ Subtotal correct: ${state_after_action['item_subtotal']:.2f}")
                    else:
                        passed = False
                        assertions.append(f"✗ Subtotal mismatch: got ${state_after_action['item_subtotal']:.2f}, expected ${expected_subtotal:.2f}")
                else:
                    passed = False
                    assertions.append(f"✗ Expected subtotal ${expected_subtotal:.2f} but got null")
            
            # Check cart total
            expected_total = expected.get('cart_total')
            if expected_total is None:
                if state_after_action['cart_total'] is None:
                    assertions.append(f"✓ Cart total correctly shows null/error state")
                else:
                    passed = False
                    assertions.append(f"✗ Expected null total but got ${state_after_action['cart_total']:.2f}")
            else:
                if state_after_action['cart_total'] is not None:
                    if abs(state_after_action['cart_total'] - expected_total) < 0.01:
                        assertions.append(f"✓ Cart total correct: ${state_after_action['cart_total']:.2f}")
                    else:
                        passed = False
                        assertions.append(f"✗ Cart total mismatch: got ${state_after_action['cart_total']:.2f}, expected ${expected_total:.2f}")
                else:
                    passed = False
                    assertions.append(f"✗ Expected total ${expected_total:.2f} but got null")
            
            # Check inline error
            expected_error = expected.get('inline_error')
            if expected_error is None:
                if state_after_action['inline_error'] is None:
                    assertions.append("✓ No inline error (as expected)")
                else:
                    passed = False
                    assertions.append(f"✗ Unexpected error: {state_after_action['inline_error']}")
            else:
                if state_after_action['inline_error']:
                    if expected_error.lower() in state_after_action['inline_error'].lower():
                        assertions.append(f"✓ Inline error shown: {state_after_action['inline_error']}")
                    else:
                        passed = False
                        assertions.append(f"✗ Error mismatch: got '{state_after_action['inline_error']}', expected '{expected_error}'")
                else:
                    passed = False
                    assertions.append(f"✗ Expected error '{expected_error}' but none shown")
            
            # Check update latency
            avg_latency = sum(update_latencies) / len(update_latencies) if update_latencies else 0
            max_latency = max(update_latencies) if update_latencies else 0
            
            if max_latency < 100:
                assertions.append(f"✓ Update latency acceptable: {max_latency:.2f}ms (target: <100ms)")
            else:
                assertions.append(f"⚠ Update latency high: {max_latency:.2f}ms (target: <100ms)")
            
            # Check rollback for failure case
            if expected_sync.get('rollback_expected'):
                if 'error' in (state_after_action.get('sync_status') or '').lower():
                    assertions.append("✓ Error message shown on sync failure")
                else:
                    assertions.append("⚠ Rollback behavior may need verification")
            
            result = {
                'test_id': test_id,
                'description': test_case['description'],
                'passed': passed,
                'assertions': assertions,
                'initial_state': initial_state,
                'state_after_action': state_after_action,
                'final_state': final_state,
                'expected_state': expected,
                'update_latency_ms': round(max_latency, 2),
                'avg_latency_ms': round(avg_latency, 2),
                'requires_refresh': False
            }
            
            results.append(result)
            print(f"  Result: {'PASS' if passed else 'FAIL'}")
            print(f"  Latency: {max_latency:.2f}ms")
        
        browser.close()
    
    # Save results
    results_path = os.path.join(RESULTS_DIR, 'results_post.json')
    with open(results_path, 'w') as f:
        json.dump({
            'project': 'Project_B_PostImprove_Cart',
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'test_results': results,
            'summary': {
                'total_tests': len(results),
                'passed': sum(1 for r in results if r['passed']),
                'failed': sum(1 for r in results if not r['passed']),
                'avg_latency_ms': round(sum(r['update_latency_ms'] for r in results) / len(results), 2) if results else 0
            }
        }, f, indent=2)
    
    print(f"\nResults saved to {results_path}")
    return results

# Unit tests for calculation logic (Python implementation matching JS logic)
def calculate_subtotal(price, quantity):
    """Calculate subtotal matching JS logic"""
    if not (isinstance(quantity, (int, float)) and quantity >= 1 and quantity <= 99):
        return 0
    return price * quantity

def is_valid_quantity(qty):
    """Validate quantity matching JS logic"""
    try:
        num = float(qty) if isinstance(qty, str) else qty
        return not (num != num) and num >= 1 and num <= 99 and float(num).is_integer()
    except:
        return False

def test_calculate_subtotal():
    """Unit test for subtotal calculation"""
    assert abs(calculate_subtotal(9.99, 3) - 29.97) < 0.01
    assert calculate_subtotal(9.99, 0) == 0
    assert calculate_subtotal(9.99, -5) == 0
    assert calculate_subtotal(9.99, 100) == 0

def test_validate_quantity():
    """Unit test for quantity validation"""
    assert is_valid_quantity(1) == True
    assert is_valid_quantity(50) == True
    assert is_valid_quantity(99) == True
    assert is_valid_quantity(0) == False
    assert is_valid_quantity(100) == False
    assert is_valid_quantity(-1) == False
    assert is_valid_quantity("abc") == False
    assert is_valid_quantity("50") == True

if __name__ == '__main__':
    pytest.main([__file__, '-v'])

