"""
Flask app wrapper to serve static files for Project A
"""
from flask import Flask, render_template_string
import os

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'src'))

@app.route('/')
def index():
    with open(os.path.join(os.path.dirname(__file__), 'src', 'index.html'), 'r') as f:
        html_content = f.read()
    return html_content

@app.route('/api/cart', methods=['GET'])
def get_cart():
    from flask import jsonify
    return jsonify({
        "items": [
            {
                "item_id": "SKU001",
                "name": "Widget A",
                "unit_price": 19.99,
                "quantity": 1,
                "subtotal": 19.99
            }
        ],
        "cart_total": 19.99
    })

@app.route('/api/cart/item/<item_id>/quantity', methods=['PUT'])
def update_quantity(item_id):
    from flask import request, jsonify
    data = request.get_json()
    new_quantity = data.get('quantity')
    
    if not isinstance(new_quantity, int) or new_quantity < 1 or new_quantity > 99:
        return jsonify({
            "status": "error",
            "message": "Quantity must be between 1 and 99"
        }), 400
    
    return jsonify({
        "status": "ok",
        "message": "Quantity updated. Please refresh to see changes."
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
