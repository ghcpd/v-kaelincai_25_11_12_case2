from flask import Flask, jsonify, request, send_from_directory
import time
from flask_cors import CORS
import os
from .utils import cart_total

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


@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/cart')
def get_cart():
    resp = {"items": CART['items'], "cart_total": cart_total(CART)}
    return jsonify(resp)

@app.route('/cart/update', methods=['POST'])
def update_cart():
    # Accept updates but frontend in Project A does not update UI immediately.
    # We validate quantity server-side to simulate real server behavior.
    data = request.json
    item_id = data.get('item_id')
    new_qty = data.get('quantity')
    if not isinstance(new_qty, int) or new_qty < 1 or new_qty > 9999:
        return jsonify({'success': False, 'error': 'invalid quantity'}), 400
    # find item
    for item in CART['items']:
        if item['item_id'] == item_id:
            item['quantity'] = new_qty
            break
    time.sleep(0.5)  # simulate some server processing latency
    return jsonify({"success": True, "items": CART['items'], "cart_total": cart_total(CART)})
