from flask import Flask, jsonify, request
from flask_cors import CORS
import time
import random

app = Flask(__name__)
CORS(app)

# simple catalog
CATALOG = [
    {"id": 1, "name": "Widget A", "price": 10.0},
    {"id": 2, "name": "Widget B", "price": 25.0}
]

# default quantities
DEFAULT_Q = [1, 1]


def compute_totals(qs):
    items = []
    total = 0.0
    for i, qty in enumerate(qs):
        price = CATALOG[i]['price']
        subtotal = round(price * qty, 2)
        items.append({"id": CATALOG[i]['id'], "qty": qty, "price": price, "subtotal": subtotal})
        total += subtotal
    return {"items": items, "total": round(total, 2)}


@app.route('/api/cart', methods=['GET', 'POST'])
def api_cart():
    # optional query params: delay_ms, fail_rate
    delay_ms = 0
    fail_rate = 0.0
    if request.method == 'GET':
        try:
            delay_ms = int(request.args.get('delay_ms', 0))
            fail_rate = float(request.args.get('fail_rate', 0.0))
        except:
            pass
        qs = DEFAULT_Q
    else:
        body = request.get_json() or {}
        qs = [1, 1]
        try:
            # extract qtys
            if 'items' in body:
                qs = [int(body['items'][0].get('qty', 1)), int(body['items'][1].get('qty', 1))]
            delay_ms = int(body.get('delay_ms', 0))
            fail_rate = float(body.get('fail_rate', 0.0))
        except Exception as e:
            return jsonify({"error": "invalid request"}), 400

    # simulate delay
    if delay_ms:
        time.sleep(delay_ms/1000.0)

    # simulate failure
    if random.random() < fail_rate:
        return jsonify({"error": "simulated server failure"}), 500

    result = compute_totals(qs)
    return jsonify(result)


@app.route('/api/ping')
def ping():
    return jsonify({"status":"ok"})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
