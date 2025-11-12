from flask import Flask, jsonify, request, send_from_directory
import time

app = Flask(__name__)

cart_state = {
    'items': [
        {'id': 'SKU1', 'name': 'Widget', 'price': 9.99, 'quantity': 1},
        {'id': 'SKU2', 'name': 'Gadget', 'price': 15.0, 'quantity': 2},
        {'id': 'SKU3', 'name': 'Doohickey', 'price': 1.0, 'quantity': 1}
    ]
}
flags = {'fail_next': False, 'delay_ms': 0}

def compute_total(items):
    total = 0
    for it in items:
        total += it['price'] * it['quantity']
    return round(total, 2)

@app.route('/')
def index():
    return send_from_directory('../src', 'index.html')

@app.route('/<path:filename>')
def static_files(filename):
    return send_from_directory('../src', filename)

@app.route('/cart')
def get_cart():
    cart = cart_state.copy()
    cart['cart_total'] = compute_total(cart['items'])
    return jsonify(cart)

@app.route('/admin/flags', methods=['GET','POST'])
def admin_flags():
    global flags
    if request.method == 'GET':
        return jsonify(flags)
    data = request.json or {}
    if 'fail_next' in data:
        flags['fail_next'] = bool(data['fail_next'])
    if 'delay_ms' in data:
        flags['delay_ms'] = int(data['delay_ms'])
    return jsonify(flags)

@app.route('/cart/update', methods=['POST'])
def update_cart():
    data = request.json
    item_id = data.get('item_id')
    quantity = data.get('quantity')

    # Simulated server failure toggles
    if flags.get('delay_ms', 0) > 0:
        time.sleep(flags['delay_ms']/1000.0)
    if flags.get('fail_next', False):
        # reset and fail
        flags['fail_next'] = False
        return jsonify({'error': 'Simulated server failure'}), 500

    if not isinstance(quantity, int) or quantity < 1 or quantity > 9999:
        return jsonify({'error': 'Invalid quantity'}), 400

    for it in cart_state['items']:
        if it['id'] == item_id:
            it['quantity'] = quantity
            break
    cart_state['cart_total'] = compute_total(cart_state['items'])
    return jsonify({'items': cart_state['items'], 'cart_total': cart_state['cart_total']})

if __name__ == '__main__':
    app.run(port=5002)