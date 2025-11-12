from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import time
import random

app = Flask(__name__, static_folder='.')
CORS(app)

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/api/calculate', methods=['POST'])
def calculate():
    """Calculate cart totals - simulates server-side calculation with API"""
    data = request.json
    items = data.get('items', [])
    
    # Simulate network delay (shorter for better UX)
    time.sleep(0.05 + random.random() * 0.15)
    
    # Simulate occasional failures (10% chance)
    if random.random() < 0.1:
        return jsonify({'error': 'Server error occurred'}), 500
    
    subtotal = sum(item['price'] * item['quantity'] for item in items)
    tax = subtotal * 0.08  # 8% tax
    total = subtotal + tax
    
    return jsonify({
        'subtotal': round(subtotal, 2),
        'tax': round(tax, 2),
        'total': round(total, 2)
    })

if __name__ == '__main__':
    app.run(port=3001, debug=True)

