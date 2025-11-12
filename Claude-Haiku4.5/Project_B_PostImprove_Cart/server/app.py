"""
Flask app wrapper to serve static files for Project B
"""
from flask import Flask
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
    
    # Simulate server calculation
    unit_price = 19.99
    item_subtotal = unit_price * new_quantity
    cart_total = item_subtotal
    
    return jsonify({
        "status": "ok",
        "item_id": item_id,
        "item_subtotal": round(item_subtotal, 2),
        "cart_total": round(cart_total, 2)
    })

if __name__ == '__main__':
    app.run(debug=True, port=5001)
