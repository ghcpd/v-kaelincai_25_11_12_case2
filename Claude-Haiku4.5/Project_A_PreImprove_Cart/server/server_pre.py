"""
Project A - Pre-Improvement Backend Server
Simulates stale cart behavior where cart totals are only updated on page refresh.
"""
from flask import Flask, render_template, request, jsonify
import json
import os
from datetime import datetime

app = Flask(__name__)

# Mock cart storage (in-memory)
cart_storage = {
    "items": [
        {
            "item_id": "SKU001",
            "name": "Widget A",
            "unit_price": 19.99,
            "quantity": 1,
            "subtotal": 19.99
        }
    ],
    "cart_total": 19.99
}

# Server config for simulating failures
server_config = {
    "sync_failure_mode": "success",  # can be "success", "server_error", "delay"
    "sync_latency_ms": 300,
    "should_log": True
}

def log_request(action, data):
    """Log API requests and responses"""
    if server_config["should_log"]:
        timestamp = datetime.now().isoformat()
        log_entry = {
            "timestamp": timestamp,
            "action": action,
            "data": data
        }
        print(f"[{timestamp}] {action}: {json.dumps(data)}")

@app.route('/')
def index():
    """Serve the main cart page"""
    return render_template('index.html')

@app.route('/api/cart', methods=['GET'])
def get_cart():
    """Return the current cart state (server-canonical)"""
    log_request("GET_CART", cart_storage)
    return jsonify(cart_storage)

@app.route('/api/cart/item/<item_id>/quantity', methods=['PUT'])
def update_quantity_pre(item_id):
    """
    Pre-improvement endpoint: accepts quantity update.
    In the pre-improvement version, UI does NOT update until page refresh.
    This endpoint just updates server-side and returns success.
    """
    data = request.get_json()
    new_quantity = data.get('quantity')
    
    log_request("PUT_QUANTITY_PRE", {
        "item_id": item_id,
        "new_quantity": new_quantity
    })
    
    # Validate quantity
    if not isinstance(new_quantity, int) or new_quantity < 1 or new_quantity > 99:
        log_request("VALIDATION_ERROR", {
            "item_id": item_id,
            "reason": "Invalid quantity range"
        })
        return jsonify({
            "status": "error",
            "message": "Quantity must be between 1 and 99"
        }), 400
    
    # Simulate server processing delay
    if server_config["sync_failure_mode"] == "delay":
        import time
        time.sleep(server_config["sync_latency_ms"] / 1000)
    
    # Simulate server error
    if server_config["sync_failure_mode"] == "server_error":
        log_request("SERVER_ERROR", {
            "item_id": item_id,
            "error": "Internal server error"
        })
        return jsonify({
            "status": "error",
            "message": "Internal server error"
        }), 500
    
    # Find and update item in cart
    for item in cart_storage["items"]:
        if item["item_id"] == item_id:
            item["quantity"] = new_quantity
            item["subtotal"] = round(item["unit_price"] * new_quantity, 2)
            break
    
    # Recalculate cart total
    cart_storage["cart_total"] = round(
        sum(item["subtotal"] for item in cart_storage["items"]), 2
    )
    
    log_request("QUANTITY_UPDATED", {
        "item_id": item_id,
        "new_quantity": new_quantity,
        "new_subtotal": item["subtotal"],
        "new_cart_total": cart_storage["cart_total"]
    })
    
    return jsonify({
        "status": "ok",
        "item_subtotal": item["subtotal"],
        "cart_total": cart_storage["cart_total"],
        "message": "Quantity updated. Please refresh to see changes."
    })

@app.route('/api/config', methods=['GET', 'POST'])
def config():
    """Endpoint to configure server behavior for testing"""
    if request.method == 'POST':
        data = request.get_json()
        server_config.update(data)
        log_request("CONFIG_UPDATED", server_config)
        return jsonify({"status": "ok", "config": server_config})
    return jsonify(server_config)

if __name__ == '__main__':
    app.run(debug=True, port=5000, host='127.0.0.1')
