import pytest
import sys, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from server.utils import cart_total, validate_quantity


def test_cart_total_simple():
    cart = {"items": [{"item_id":"A","unit_price":1.0,"quantity":3},{"item_id":"B","unit_price":2.5,"quantity":2}]}
    assert cart_total(cart) == 8.0


def test_validate_quantity():
    assert validate_quantity(1)
    assert validate_quantity(99)
    assert not validate_quantity(0)
    assert not validate_quantity(-5)
    assert not validate_quantity('3')
    assert not validate_quantity(100000)
