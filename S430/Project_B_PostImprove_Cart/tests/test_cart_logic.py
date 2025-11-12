from server.server_post import cart
from server.server_post import find_item


def test_find_item():
    item = find_item('SKU1')
    assert item['name'] == 'Widget'


def test_total_computation():
    total = sum(i['price'] * i['quantity'] for i in cart['items'])
    assert type(total) == float
