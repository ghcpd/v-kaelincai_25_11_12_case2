import sys, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from server.utils import cart_total, validate_quantity


def test_cart_total_basic():
    cart = {"items": [{"item_id":"X","unit_price":2.5,"quantity":4},{"item_id":"Y","unit_price":1.25,"quantity":2}]}
    assert cart_total(cart) == 12.5


def test_validate_quantity_bounds():
    assert validate_quantity(1)
    assert validate_quantity(99)
    assert not validate_quantity(0)
    assert not validate_quantity(100)
    assert not validate_quantity('5')
