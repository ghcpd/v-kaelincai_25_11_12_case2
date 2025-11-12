from flask import Flask, request, jsonify
from time import sleep
import random
import logging
import os

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

from server import compute_total

@app.route('/api/pre/totals')
def pre_totals():
    q = request.args.get('q', default=1, type=int)
    # simulate processing delay
    sleep(0.3)
    result = compute_total(q)
    app.logger.info(f"Pre totals for q={q}: {result}")
    return jsonify(result)

@app.route('/api/post/totals')
def post_totals():
    q = request.args.get('q', default=1, type=int)
    sleep(0.2)
    result = compute_total(q)
    return jsonify(result)

@app.route('/api/post/update', methods=['POST'])
def post_update():
    doc = request.get_json(force=True)
    q = int(doc.get('qty',1))
    # simulate random delay
    delay = random.uniform(0.05, 0.4)
    sleep(delay)
    # Simulate failure when too large or with small random probability
    if q < 1 or q > 99:
        response = jsonify({'error':'invalid quantity', 'confirmed':1})
        response.status_code = 400
        return response
    if q > 50 or random.random() < 0.15:
        # return rejected with current confirmed qty=1
        response = jsonify({'error':'too large or rejected', 'confirmed':1})
        response.status_code = 409
        return response

    result = compute_total(q)
    return jsonify(result)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8000))
    app.run(host='0.0.0.0', port=port)
