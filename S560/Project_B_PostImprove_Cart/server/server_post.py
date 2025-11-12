from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import os
import time

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), '..', 'src'))
CORS(app)

CART = {
    "items": [
        {"item_id": "SKU001", "name": "Widget", "unit_price": 9.99, "quantity": 2},
        {"item_id": "SKU002", "name": "Gadget", "unit_price": 3.33, "quantity": 1},
        {"item_id": "SKU003", "name": "Doodad", "unit_price": 15.0, "quantity": 2},
        {"item_id": "SKU004", "name": "BulkItem", "unit_price": 0.75, "quantity": 1},
        {"item_id": "SKU005", "name": "Fragile", "unit_price": 49.99, "quantity": 1}
    ]
}


def cart_total(cart):
    return round(sum(item['unit_price'] * item['quantity'] for item in cart['items']), 2)

@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/cart')
def get_cart():
    resp = {"items": CART['items'], "cart_total": cart_total(CART)}
    return jsonify(resp)

@app.route('/cart/update', methods=['POST'])
def update_cart():
    data = request.json
    item_id = data.get('item_id')
    new_qty = data.get('quantity')
    # Accept optional failure flag to simulate network or validation rejection
    if data.get('simulate') == 'fail':
        time.sleep(0.3)
        return jsonify({'success': False, 'error': 'simulated-network-failure'}), 500
    if not isinstance(new_qty, int) or new_qty < 1 or new_qty > 99:
        return jsonify({'success': False, 'error': 'invalid quantity'}), 400
    # find item
    for item in CART['items']:
        if item['item_id'] == item_id:
            item['quantity'] = new_qty
            break
    # Simulate latency
    time.sleep(0.2)
    return jsonify({"success": True, "items": CART['items'], "cart_total": cart_total(CART)})


if __name__ == '__main__':
    app.run(port=5002)
