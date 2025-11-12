import requests
import time

BASE = 'http://localhost:5000/api/cart'


def test_get_cart():
    r = requests.get(BASE, params={'delay_ms': 10})
    assert r.status_code == 200
    data = r.json()
    assert 'total' in data


def test_post_cart_delay_and_failure():
    payload = {'items': [{'id':1,'qty':3}, {'id':2,'qty':1}], 'delay_ms': 200, 'fail_rate': 0.0}
    start = time.time()
    r = requests.post(BASE, json=payload)
    elapsed = (time.time()-start)*1000.0
    assert r.status_code == 200
    assert elapsed >= 200

    # test failure: set fail_rate=1.0 to force failure
    payload['fail_rate'] = 1.0
    r = requests.post(BASE, json=payload)
    assert r.status_code == 500


if __name__ == '__main__':
    test_get_cart()
    test_post_cart_delay_and_failure()
    print('API tests ok')
