from flask import Flask, jsonify, request
import time

app = Flask(__name__)

# Simple in-memory cart state
cart_state = {
    'items': [
        {'id': 'SKU1', 'name': 'Widget', 'price': 9.99, 'quantity': 2},
        {'id': 'SKU2', 'name': 'Gadget', 'price': 15.0, 'quantity': 2},
        {'id': 'SKU3', 'name': 'Doohickey', 'price': 1.0, 'quantity': 1}
    ]
}

def compute_total(items):
    total = 0
    for it in items:
        total += it['price'] * it['quantity']
    return round(total, 2)

from flask import send_from_directory

@app.route('/')
def index():
    # serve the static index.html
    return send_from_directory('../src', 'index.html')

@app.route('/<path:filename>')
def static_files(filename):
    # serve files from src
    return send_from_directory('../src', filename)

@app.route('/cart')
def get_cart():
    cart = cart_state.copy()
    cart['cart_total'] = compute_total(cart['items'])
    return jsonify(cart)

@app.route('/cart/update', methods=['POST'])
def update_cart():
    # simulate validate and return updated cart
    data = request.json
    item_id = data.get('item_id')
    quantity = data.get('quantity')

    # simulate optional delay/failure for testing via query params
    fail = request.args.get('fail', 'false') == 'true'
    delay = int(request.args.get('delay', '0'))
    if delay > 0:
        time.sleep(delay/1000.0)
    if fail:
        return jsonify({'error': 'Simulated server failure'}), 500

    # enforce server-side validation: quantity must be 1..999
    if not isinstance(quantity, int) or quantity < 1 or quantity > 999:
        return jsonify({'error': 'Invalid quantity'}), 400

    for it in cart_state['items']:
        if it['id'] == item_id:
            it['quantity'] = quantity
            break
    cart_state['cart_total'] = compute_total(cart_state['items'])
    return jsonify({'items': cart_state['items'], 'cart_total': cart_state['cart_total']})

if __name__ == '__main__':
    app.run(port=5001)
