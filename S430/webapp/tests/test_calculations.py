import pytest
from server import compute_total

@pytest.mark.parametrize("qty,expected_subtotal",[
    (1, 19.99),
    (2, 39.98),
    (3, 59.97),
    (50, 999.5) # sanity check; we only care about rounding
])
def test_subtotals(qty, expected_subtotal):
    r = compute_total(qty)
    assert r['subtotal'] == round(expected_subtotal,2)
    assert 'total' in r


def test_edge_cases():
    r = compute_total(1)
    assert r['shipping'] == 5.0
    r2 = compute_total(5)
    assert r2['shipping'] in (0.0,5.0)
