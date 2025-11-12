import unittest
from project_b.calc import compute_total

class TestBCompute(unittest.TestCase):
    def test_basic_total(self):
        items = [{'id':'sku-2','price':12.5,'qty':2}, {'id':'sku-3','price':2.5,'qty':3}]
        total, invalid = compute_total(items)
        self.assertEqual(total, 32.5)
        self.assertEqual(invalid, [])
    def test_invalid_quantity_corrected(self):
        items = [{'id':'sku-1','price':5,'qty':0}]  # server corrects to 1
        total, invalid = compute_total(items)
        self.assertEqual(total, 5.0)
        self.assertTrue(len(invalid) == 1)

if __name__ == '__main__':
    unittest.main()
