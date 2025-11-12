import unittest
from project_a.calc import compute_total

class TestACompute(unittest.TestCase):
    def test_basic_total(self):
        items = [{'id':'sku-1','price':10.0,'qty':2}, {'id':'sku-2','price':5.5,'qty':1}]
        total, invalid = compute_total(items)
        self.assertEqual(total, 25.5)
        self.assertEqual(invalid, [])
    def test_invalid_large(self):
        items = [{'id':'sku-1','price':1,'qty':100000}]
        total, invalid = compute_total(items)
        self.assertEqual(invalid[0]['qty'], 100000)

if __name__ == '__main__':
    unittest.main()
