"""
PROJECT_B: Post-Improvement Cart Backend
Enhanced backend with real-time sync, optimistic updates, and graceful error handling.
"""
from flask import Flask, render_template, jsonify, request
import json
import time
from datetime import datetime
import random

app = Flask(__name__, 
            static_folder='static',
            static_url_path='/static')

CART_DATA = {
    1: {"name": "Laptop", "price": 999.99, "quantity": 1},
    2: {"name": "Wireless Mouse", "price": 29.99, "quantity": 2},
    3: {"name": "USB-C Cable", "price": 15.50, "quantity": 3},
    4: {"name": "Monitor Stand", "price": 45.00, "quantity": 1}
}

REQUEST_LATENCIES = []  # Track request latencies for reporting

@app.route('/')
def index():
    return app.send_static_file('index.html')

@app.route('/api/cart', methods=['GET'])
def get_cart():
    """Get current cart state (optimized for real-time)"""
    start = time.time()
    time.sleep(0.1)  # Minimal latency for real-time responsiveness
    
    subtotal = sum(item["price"] * item["quantity"] for item in CART_DATA.values())
    tax = subtotal * 0.08
    
    latency = (time.time() - start) * 1000  # Convert to ms
    REQUEST_LATENCIES.append(latency)
    
    return jsonify({
        "items": CART_DATA,
        "subtotal": round(subtotal, 2),
        "tax": round(tax, 2),
        "total": round(subtotal + tax, 2),
        "latency_ms": round(latency, 2),
        "timestamp": datetime.now().isoformat()
    })

@app.route('/api/cart/update', methods=['POST'])
def update_cart():
    """Update cart with real-time sync (no page refresh needed)"""
    start = time.time()
    data = request.json or {}
    product_id = data.get('product_id')
    quantity = data.get('quantity')
    
    if product_id not in CART_DATA:
        return jsonify({"error": "Product not found"}), 404
    
    # Strict validation
    if not isinstance(quantity, int) or quantity < 1 or quantity > 99:
        return jsonify({"error": "Invalid quantity (must be 1-99)"}), 400
    
    # Simulate fast real-time sync with minimal latency
    time.sleep(random.uniform(0.05, 0.15))  # 50-150ms realistic latency
    
    CART_DATA[product_id]["quantity"] = quantity
    
    subtotal = sum(item["price"] * item["quantity"] for item in CART_DATA.values())
    tax = subtotal * 0.08
    
    latency = (time.time() - start) * 1000
    REQUEST_LATENCIES.append(latency)
    
    return jsonify({
        "success": True,
        "items": CART_DATA,
        "subtotal": round(subtotal, 2),
        "tax": round(tax, 2),
        "total": round(subtotal + tax, 2),
        "latency_ms": round(latency, 2),
        "timestamp": datetime.now().isoformat()
    })

@app.route('/api/cart/metrics', methods=['GET'])
def get_metrics():
    """Get performance metrics"""
    if not REQUEST_LATENCIES:
        return jsonify({"message": "No requests yet"}), 200
    
    avg_latency = sum(REQUEST_LATENCIES) / len(REQUEST_LATENCIES)
    max_latency = max(REQUEST_LATENCIES)
    min_latency = min(REQUEST_LATENCIES)
    
    return jsonify({
        "total_requests": len(REQUEST_LATENCIES),
        "avg_latency_ms": round(avg_latency, 2),
        "max_latency_ms": round(max_latency, 2),
        "min_latency_ms": round(min_latency, 2),
        "all_latencies_ms": [round(l, 2) for l in REQUEST_LATENCIES]
    })

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({"status": "ok", "version": "post-improvement"})

@app.errorhandler(404)
def not_found(error):
    # Try to serve static files for any non-API route
    return app.send_static_file('index.html')

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=3001, debug=True)
