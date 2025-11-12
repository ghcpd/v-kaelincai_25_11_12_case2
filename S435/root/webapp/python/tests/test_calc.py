import pytest
import sys
import os

# ensure server module is importable
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from server.app import compute_totals


def test_compute_totals_basic():
    qs = [1, 1]
    res = compute_totals(qs)
    assert res['total'] == 35.00
    assert res['items'][0]['subtotal'] == 10.0
    assert res['items'][1]['subtotal'] == 25.0


def test_compute_totals_large_quantity():
    qs = [10, 4]
    res = compute_totals(qs)
    assert res['items'][0]['subtotal'] == 100.0
    assert res['items'][1]['subtotal'] == 100.0
    assert res['total'] == 200.0


def test_compute_totals_edge():
    qs = [0, 0]
    # zero qty allowed here but frontends will block it; compute should be fine
    res = compute_totals(qs)
    assert res['total'] == 0.0


if __name__ == '__main__':
    pytest.main(['-q'])
