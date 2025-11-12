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
    # optional simulation flags
    force_fail = data.get('forceFail', False) or request.args.get('forceFail', 'false').lower() == 'true'
    # optional probability of failure
    fail_rate = float(request.args.get('failRate', 0) or 0)
    delay = float(request.args.get('delay', 0) or 0)

    # Simulate inconsistent latency
    jitter = random.uniform(50, 300) / 1000.0
    time.sleep((delay/1000.0) + jitter)

    # Force failure or random failure
    if force_fail or (fail_rate > 0 and random.random() < fail_rate):
        return jsonify({'error': 'simulated server failure'}), 500

    total = 0.0
    invalid = []
    for i in items:
        qty = int(i.get('qty', 0))
        if qty < 1 or qty > 99:
            invalid.append({'id': i.get('id'), 'qty': qty})
            # server will correct invalid for demo: clamp between 1 and 99
            qty = max(1, min(99, qty))
        total += float(i.get('price', 0)) * qty

    # server returns final total and maybe corrections
    return jsonify({'total': round(total, 2), 'invalid': invalid})

if __name__ == '__main__':
    app.run(port=5001)
