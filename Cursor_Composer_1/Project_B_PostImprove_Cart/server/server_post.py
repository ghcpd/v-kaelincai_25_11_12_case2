#!/usr/bin/env python3
"""
Improved cart server - supports real-time updates, validation, and failure simulation
"""

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import json
import os
import random
import time

app = Flask(__name__, static_folder='../src', static_url_path='')
CORS(app)

# Configuration flags
SIMULATE_FAILURE = False
SIMULATE_DELAY = False
DELAY_SECONDS = 0.5

# In-memory cart storage
cart_data = {
    "items": []
}

def load_test_cart():
    """Load initial cart state from test data"""
    test_data_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'test_data.json')
    if os.path.exists(test_data_path):
        with open(test_data_path, 'r') as f:
            test_data = json.load(f)
            if test_data.get('test_cases'):
                cart_data['items'] = test_data['test_cases'][0]['initial_cart_state']['items'].copy()

@app.route('/')
def index():
    """Serve main cart page"""
    return send_from_directory('../src', 'index.html')

@app.route('/api/cart', methods=['GET'])
def get_cart():
    """Get current cart state"""
    return jsonify(cart_data)

@app.route('/api/cart/update', methods=['POST'])
def update_cart():
    """Update cart quantities with validation and optional failure simulation"""
    global SIMULATE_FAILURE, SIMULATE_DELAY
    
    # Simulate network delay if enabled
    if SIMULATE_DELAY:
        time.sleep(DELAY_SECONDS)
    
    # Simulate network failure if enabled
    if SIMULATE_FAILURE:
        return jsonify({
            'error': 'Network error',
            'message': 'Failed to update cart. Please try again.'
        }), 500
    
    data = request.json
    updates = data.get('updates', [])
    
    for update in updates:
        item_id = update.get('item_id')
        quantity = update.get('quantity')
        
        # Server-side validation
        if not isinstance(quantity, int):
            try:
                quantity = int(quantity)
            except (ValueError, TypeError):
                return jsonify({
                    'error': f'Invalid quantity for {item_id}: {quantity}',
                    'message': 'Quantity must be a number'
                }), 400
        
        if quantity < 1 or quantity > 99:
            return jsonify({
                'error': f'Invalid quantity for {item_id}: {quantity}',
                'message': 'Quantity must be between 1 and 99'
            }), 400
        
        # Find and update item
        found = False
        for item in cart_data['items']:
            if item['item_id'] == item_id:
                item['quantity'] = quantity
                found = True
                break
        
        if not found:
            return jsonify({
                'error': f'Item not found: {item_id}'
            }), 404
    
    # Recalculate totals server-side
    total = sum(item['price'] * item['quantity'] for item in cart_data['items'])
    
    return jsonify({
        'success': True,
        'cart': cart_data,
        'total': round(total, 2)
    })

@app.route('/api/cart/reset', methods=['POST'])
def reset_cart():
    """Reset cart to initial test state"""
    global SIMULATE_FAILURE, SIMULATE_DELAY
    
    data = request.json
    test_case_id = data.get('test_case_id', 'TC001')
    
    # Reset failure simulation
    SIMULATE_FAILURE = data.get('simulate_failure', False)
    SIMULATE_DELAY = data.get('simulate_delay', False)
    
    test_data_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'test_data.json')
    if os.path.exists(test_data_path):
        with open(test_data_path, 'r') as f:
            test_data = json.load(f)
            for tc in test_data.get('test_cases', []):
                if tc['test_id'] == test_case_id:
                    cart_data['items'] = tc['initial_cart_state']['items'].copy()
                    return jsonify({'success': True, 'cart': cart_data})
    
    return jsonify({'error': 'Test case not found'}), 404

@app.route('/api/cart/simulate-failure', methods=['POST'])
def simulate_failure():
    """Enable/disable failure simulation"""
    global SIMULATE_FAILURE
    data = request.json
    SIMULATE_FAILURE = data.get('enabled', False)
    return jsonify({'success': True, 'simulate_failure': SIMULATE_FAILURE})

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    load_test_cart()
    print("Starting improved cart server on http://localhost:5001")
    print("Cart supports real-time updates and optimistic sync")
    app.run(host='0.0.0.0', port=5001, debug=False)

