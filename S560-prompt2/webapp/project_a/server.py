from flask import Flask, request, jsonify
import time
import random

app = Flask(__name__)

@app.route('/health')
def health():
    return 'ok'

@app.route('/calc', methods=['POST'])
def calc():
    data = request.get_json(force=True)
    items = data.get('items', [])
    # Simulate a server delay for Project A to reinforce the stale behaviour
    delay = float(request.args.get('delay', 0))
    if delay:
        time.sleep(delay/1000.0)
    # Validate quantities and calculate totals; return only after full validation
    total = 0.0
    invalid = []
    for i in items:
        qty = int(i.get('qty', 0))
        if qty < 0 or qty > 99999:
            invalid.append({'id': i.get('id'), 'qty':qty})
        total += float(i.get('price', 0)) * qty
    return jsonify({'total': round(total, 2), 'invalid': invalid})

if __name__ == '__main__':
    app.run(port=5000)
