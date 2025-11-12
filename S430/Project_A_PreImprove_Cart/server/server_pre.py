from flask import Flask, jsonify, request, send_from_directory
import time
import threading

app = Flask(__name__, static_folder='../src/static', template_folder='../src')

# In-memory cart state
cart = {
    'items': [
        {'id': 'SKU1', 'name': 'Widget', 'price': 9.99, 'quantity': 1},
        {'id': 'SKU2', 'name': 'Gadget', 'price': 5.0, 'quantity': 3},
        {'id': 'SKU3', 'name': 'Thing', 'price': 2.5, 'quantity': 1},
        {'id': 'SKU4', 'name': 'Bulk', 'price': 1.0, 'quantity': 1},
        {'id': 'SKU5', 'name': 'Fragile', 'price': 20.0, 'quantity': 1}
    ]
}

def compute_total():
    return sum(i['price'] * i['quantity'] for i in cart['items'])

@app.route('/')
def index():
    return send_from_directory('../src', 'index.html')

@app.route('/api/cart')
def api_cart():
    return jsonify({
        'items': cart['items'],
        'total': compute_total()
    })

@app.route('/api/update_quantity', methods=['POST'])
def update_quantity():
    payload = request.get_json()
    sku = payload.get('sku')
    qty = int(payload.get('quantity'))
    # simulate occasional latency parameter
    if request.args.get('delay'):
        time.sleep(float(request.args.get('delay')))
    for i in cart['items']:
        if i['id'] == sku:
            i['quantity'] = qty
            break
    # Return server canonical totals, but the baseline front-end ignores them
    return jsonify({ 'ok': True, 'total': compute_total() })

if __name__ == '__main__':
    app.run(port=5001)
