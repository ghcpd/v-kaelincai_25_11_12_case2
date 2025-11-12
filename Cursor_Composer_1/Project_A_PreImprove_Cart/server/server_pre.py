#!/usr/bin/env python3
"""
Baseline cart server - simulates server-side cart management
Requires client to refresh to see updated totals
"""

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import json
import os

app = Flask(__name__, static_folder='../src', static_url_path='')
CORS(app)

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
            # Use first test case as default
            if test_data.get('test_cases'):
                cart_data['items'] = test_data['test_cases'][0]['initial_cart_state']['items'].copy()

@app.route('/api/cart', methods=['GET'])
def get_cart():
    """Get current cart state"""
    return jsonify(cart_data)

@app.route('/api/cart/update', methods=['POST'])
def update_cart():
    """Update cart quantities (simulates server sync)"""
    data = request.json
    updates = data.get('updates', [])
    
    for update in updates:
        item_id = update.get('item_id')
        quantity = update.get('quantity')
        
        # Find and update item
        for item in cart_data['items']:
            if item['item_id'] == item_id:
                # Server-side validation
                if quantity < 1 or quantity > 99:
                    return jsonify({
                        'error': f'Invalid quantity for {item_id}: {quantity}'
                    }), 400
                item['quantity'] = quantity
                break
    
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
    data = request.json
    test_case_id = data.get('test_case_id', 'TC001')
    
    test_data_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'test_data.json')
    if os.path.exists(test_data_path):
        with open(test_data_path, 'r') as f:
            test_data = json.load(f)
            for tc in test_data.get('test_cases', []):
                if tc['test_id'] == test_case_id:
                    cart_data['items'] = tc['initial_cart_state']['items'].copy()
                    return jsonify({'success': True, 'cart': cart_data})
    
    return jsonify({'error': 'Test case not found'}), 404

@app.route('/')
def index():
    """Serve main cart page"""
    return send_from_directory('../src', 'index.html')

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    load_test_cart()
    print("Starting baseline cart server on http://localhost:5000")
    print("Cart requires page refresh to update totals")
    app.run(host='0.0.0.0', port=5000, debug=False)

