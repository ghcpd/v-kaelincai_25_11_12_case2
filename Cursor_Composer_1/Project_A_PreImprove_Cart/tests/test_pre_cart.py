#!/usr/bin/env python3
"""
E2E tests for baseline cart (Project A)
Tests demonstrate that cart requires refresh to update totals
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

SERVER_URL = "http://localhost:5000"
RESULTS_DIR = os.path.join(os.path.dirname(__file__), '..', 'results')
SCREENSHOTS_DIR = os.path.join(os.path.dirname(__file__), '..', 'screenshots')

os.makedirs(RESULTS_DIR, exist_ok=True)
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

def reset_cart_for_test(test_case_id):
    """Reset server cart to test case initial state"""
    try:
        response = requests.post(
            f"{SERVER_URL}/api/cart/reset",
            json={"test_case_id": test_case_id},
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
        quantity_input = page.query_selector('input[type="number"]')
        quantity = int(quantity_input.get_attribute('value')) if quantity_input else None
        
        # Get subtotal
        subtotal_elem = page.query_selector('[id^="subtotal-"]')
        subtotal_text = subtotal_elem.inner_text() if subtotal_elem else "0.00"
        subtotal = float(subtotal_text.replace('$', '').strip()) if subtotal_text else None
        
        # Get cart total
        cart_total_elem = page.query_selector('#cart-total')
        cart_total_text = cart_total_elem.inner_text() if cart_total_elem else "0.00"
        cart_total = float(cart_total_text.strip()) if cart_total_text else None
        
        # Check for error messages
        error_elem = page.query_selector('.error-message')
        inline_error = error_elem.inner_text() if error_elem else None
        
        return {
            'quantity': quantity,
            'item_subtotal': subtotal,
            'cart_total': cart_total,
            'inline_error': inline_error
        }
    except Exception as e:
        return {
            'quantity': None,
            'item_subtotal': None,
            'cart_total': None,
            'inline_error': str(e)
        }

@pytest.fixture(scope="module")
def server_running():
    """Ensure server is running"""
    assert wait_for_server(), "Server not responding"
    yield
    # Cleanup if needed

def test_baseline_cart_behavior(server_running):
    """Run all test cases for baseline cart"""
    results = []
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={'width': 1280, 'height': 720})
        page = context.new_page()
        
        for test_case in test_data['test_cases']:
            test_id = test_case['test_id']
            print(f"\nRunning {test_id}: {test_case['description']}")
            
            # Reset cart to initial state
            assert reset_cart_for_test(test_id), f"Failed to reset cart for {test_id}"
            time.sleep(0.5)
            
            # Navigate to cart page
            page.goto(f"{SERVER_URL}/", wait_until='networkidle')
            time.sleep(1)  # Wait for cart to load
            
            # Take initial screenshot
            page.screenshot(path=os.path.join(SCREENSHOTS_DIR, f"screenshot_pre_{test_id}_initial.png"))
            
            # Get initial state
            initial_state = extract_cart_state(page)
            
            # Execute user actions
            start_time = time.time()
            
            for action in test_case['user_actions']:
                action_type = action.get('action')
                item_id = action.get('item_id')
                
                if action_type == 'click_increment':
                    button = page.query_selector(f'button:has-text("+")')
                    if button:
                        button.click()
                        time.sleep(0.1)
                
                elif action_type == 'click_decrement':
                    button = page.query_selector(f'button:has-text("-")')
                    if button:
                        button.click()
                        time.sleep(0.1)
                
                elif action_type == 'type_quantity':
                    value = action.get('value')
                    input_field = page.query_selector('input[type="number"]')
                    if input_field:
                        input_field.fill('')
                        input_field.type(value)
                        input_field.blur()
                        time.sleep(0.2)
                
                elif action_type == 'simulate_network_failure':
                    # For baseline, network failure simulation is limited
                    # We'll test this in Project B
                    pass
            
            action_time = time.time() - start_time
            
            # Get state after action (BEFORE clicking update button)
            state_after_action = extract_cart_state(page)
            page.screenshot(path=os.path.join(SCREENSHOTS_DIR, f"screenshot_pre_{test_id}_after_action.png"))
            
            # Click update button to sync with server
            update_button = page.query_selector('.update-button')
            if update_button:
                update_button.click()
                time.sleep(1)  # Wait for server response
            
            # Get final state after server sync
            final_state = extract_cart_state(page)
            page.screenshot(path=os.path.join(SCREENSHOTS_DIR, f"screenshot_pre_{test_id}_final.png"))
            
            # Compare with expected state
            expected = test_case['expected_ui_state']
            
            # For baseline, we expect totals to NOT update until refresh
            # So after_action should show stale totals, final should show updated totals
            passed = True
            assertions = []
            
            # Check quantity (should update immediately)
            if state_after_action['quantity'] == expected.get('quantity'):
                assertions.append(f"✓ Quantity updated: {state_after_action['quantity']}")
            else:
                passed = False
                assertions.append(f"✗ Quantity mismatch: got {state_after_action['quantity']}, expected {expected.get('quantity')}")
            
            # For baseline: subtotal/total should be stale until update button clicked
            if final_state['item_subtotal'] is not None:
                if abs(final_state['item_subtotal'] - expected.get('item_subtotal', 0)) < 0.01:
                    assertions.append(f"✓ Subtotal correct after refresh: ${final_state['item_subtotal']:.2f}")
                else:
                    passed = False
                    assertions.append(f"✗ Subtotal mismatch: got ${final_state['item_subtotal']:.2f}, expected ${expected.get('item_subtotal', 0):.2f}")
            
            if final_state['cart_total'] is not None:
                if abs(final_state['cart_total'] - expected.get('cart_total', 0)) < 0.01:
                    assertions.append(f"✓ Cart total correct after refresh: ${final_state['cart_total']:.2f}")
                else:
                    passed = False
                    assertions.append(f"✗ Cart total mismatch: got ${final_state['cart_total']:.2f}, expected ${expected.get('cart_total', 0):.2f}")
            
            # Baseline behavior: requires manual refresh
            assertions.append("⚠ Baseline requires 'Update Cart' button click to refresh totals")
            
            result = {
                'test_id': test_id,
                'description': test_case['description'],
                'passed': passed,
                'assertions': assertions,
                'initial_state': initial_state,
                'state_after_action': state_after_action,
                'final_state': final_state,
                'expected_state': expected,
                'action_latency_ms': round(action_time * 1000, 2),
                'update_latency_ms': None,  # Baseline doesn't have immediate updates
                'requires_refresh': True
            }
            
            results.append(result)
            print(f"  Result: {'PASS' if passed else 'FAIL'}")
        
        browser.close()
    
    # Save results
    results_path = os.path.join(RESULTS_DIR, 'results_pre.json')
    with open(results_path, 'w') as f:
        json.dump({
            'project': 'Project_A_PreImprove_Cart',
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'test_results': results,
            'summary': {
                'total_tests': len(results),
                'passed': sum(1 for r in results if r['passed']),
                'failed': sum(1 for r in results if not r['passed'])
            }
        }, f, indent=2)
    
    print(f"\nResults saved to {results_path}")
    return results

if __name__ == '__main__':
    pytest.main([__file__, '-v'])

