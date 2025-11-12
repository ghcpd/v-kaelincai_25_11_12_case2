from flask import Flask, jsonify, request, send_from_directory
import time
app = Flask(__name__, static_folder='../src/static', template_folder='../src')

cart = {
    'items': [
        {'id': 'SKU1', 'name': 'Widget', 'price': 9.99, 'quantity': 1},
        {'id': 'SKU2', 'name': 'Gadget', 'price': 5.0, 'quantity': 3},
        {'id': 'SKU3', 'name': 'Thing', 'price': 2.5, 'quantity': 1},
        {'id': 'SKU4', 'name': 'Bulk', 'price': 1.0, 'quantity': 1},
        {'id': 'SKU5', 'name': 'Fragile', 'price': 20.0, 'quantity': 1}
    ]
}

def find_item(sku):
    for i in cart['items']:
        if i['id'] == sku:
            return i
    return None

@app.route('/')
def index():
    return send_from_directory('../src', 'index.html')

@app.route('/api/cart')
def api_cart():
    total = sum(i['price'] * i['quantity'] for i in cart['items'])
    return jsonify({'items': cart['items'], 'total': total})

fail_next = set()

@app.route('/api/update_quantity', methods=['POST'])

def update_quantity():
    payload = request.get_json()
    sku = payload.get('sku')
    qty = payload.get('quantity')
    try:
        qty = int(qty)
    except Exception:
        return jsonify({'ok': False, 'error': 'Invalid quantity', 'server_quantity': find_item(sku)['quantity'] if find_item(sku) else 0})
    # simulate server latency
    delay = request.args.get('delay')
    if delay:
        time.sleep(float(delay))
    # simulate server rejection via simulate_fail key
    if sku in fail_next:
        fail_next.remove(sku)
        return jsonify({'ok': False, 'error': 'Simulated server failure', 'server_quantity': find_item(sku)['quantity'] if find_item(sku) else 0})
    if payload.get('simulate_fail') or request.args.get('fail'):
        return jsonify({'ok': False, 'error': 'Simulated server failure', 'server_quantity': find_item(sku)['quantity'] if find_item(sku) else 0})
    # validation
    if qty < 1 or qty > 99:
        return jsonify({'ok': False, 'error': 'Quantity must be 1–99', 'server_quantity': find_item(sku)['quantity']})
    item = find_item(sku)
    if item:
        item['quantity'] = qty
    total = sum(i['price'] * i['quantity'] for i in cart['items'])
    return jsonify({'ok': True, 'total': total})

@app.route('/api/simulate_fail_once')
def simulate_fail_once():
    sku = request.args.get('sku')
    if sku:
        fail_next.add(sku)
    return jsonify({'ok': True, 'sku': sku})

if __name__ == '__main__':
    app.run(port=5002)
