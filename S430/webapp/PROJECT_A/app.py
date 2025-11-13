"""
PROJECT_A: Pre-Improvement Cart Backend
Minimal backend that serves static files and simulates slow/batch cart updates.
"""
from flask import Flask, render_template, jsonify, request
import json
import time
from datetime import datetime

app = Flask(__name__, 
            static_folder='static',
            static_url_path='/static')

CART_DATA = {
    1: {"name": "Laptop", "price": 999.99, "quantity": 1},
    2: {"name": "Wireless Mouse", "price": 29.99, "quantity": 2},
    3: {"name": "USB-C Cable", "price": 15.50, "quantity": 3},
    4: {"name": "Monitor Stand", "price": 45.00, "quantity": 1}
}

@app.route('/')
def index():
    return app.send_static_file('index.html')

@app.route('/api/cart', methods=['GET'])
def get_cart():
    """Get current cart state"""
    time.sleep(0.5)  # Simulate server latency
    subtotal = sum(item["price"] * item["quantity"] for item in CART_DATA.values())
    tax = subtotal * 0.08
    return jsonify({
        "items": CART_DATA,
        "subtotal": round(subtotal, 2),
        "tax": round(tax, 2),
        "total": round(subtotal + tax, 2),
        "timestamp": datetime.now().isoformat()
    })

@app.route('/api/cart/update', methods=['POST'])
def update_cart():
    """Update cart (only after full page refresh expected)"""
    data = request.json or {}
    product_id = data.get('product_id')
    quantity = data.get('quantity')
    
    if product_id not in CART_DATA:
        return jsonify({"error": "Product not found"}), 404
    
    # Validation
    if not isinstance(quantity, int) or quantity < 1 or quantity > 99:
        return jsonify({"error": "Invalid quantity"}), 400
    
    # Simulate slower update in pre-improvement version (requires full page load)
    time.sleep(1.0)  # Longer latency
    
    CART_DATA[product_id]["quantity"] = quantity
    
    subtotal = sum(item["price"] * item["quantity"] for item in CART_DATA.values())
    tax = subtotal * 0.08
    
    return jsonify({
        "success": True,
        "message": "Page refresh required to see updated totals",
        "items": CART_DATA,
        "subtotal": round(subtotal, 2),
        "tax": round(tax, 2),
        "total": round(subtotal + tax, 2),
        "timestamp": datetime.now().isoformat()
    })

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({"status": "ok", "version": "pre-improvement"})

@app.errorhandler(404)
def not_found(error):
    # Try to serve static files for any non-API route
    return app.send_static_file('index.html')

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=3000, debug=True)
