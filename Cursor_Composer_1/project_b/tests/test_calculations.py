"""Unit tests for cart calculation logic"""
import unittest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class TestCartCalculations(unittest.TestCase):
    
    def setUp(self):
        self.items = [
            {"id": 1, "name": "Wireless Mouse", "price": 29.99, "quantity": 1},
            {"id": 2, "name": "Mechanical Keyboard", "price": 89.99, "quantity": 1},
            {"id": 3, "name": "USB-C Cable", "price": 12.99, "quantity": 2}
        ]
    
    def calculate_subtotal(self, items):
        """Calculate subtotal from items"""
        return sum(item['price'] * item['quantity'] for item in items)
    
    def calculate_total(self, items):
        """Calculate total with 8% tax"""
        subtotal = self.calculate_subtotal(items)
        tax = subtotal * 0.08
        return subtotal + tax
    
    def test_initial_subtotal(self):
        """Test initial cart subtotal"""
        subtotal = self.calculate_subtotal(self.items)
        self.assertAlmostEqual(subtotal, 132.97, places=2)
    
    def test_initial_total(self):
        """Test initial cart total with tax"""
        total = self.calculate_total(self.items)
        self.assertAlmostEqual(total, 143.61, places=2)
    
    def test_increment_quantity(self):
        """Test subtotal after incrementing quantity"""
        items = self.items.copy()
        items[0]['quantity'] = 2
        subtotal = self.calculate_subtotal(items)
        self.assertAlmostEqual(subtotal, 162.96, places=2)
    
    def test_decrement_quantity(self):
        """Test subtotal after decrementing quantity"""
        items = self.items.copy()
        items[2]['quantity'] = 1
        subtotal = self.calculate_subtotal(items)
        self.assertAlmostEqual(subtotal, 119.98, places=2)
    
    def test_multiple_changes(self):
        """Test subtotal after multiple quantity changes"""
        items = self.items.copy()
        items[0]['quantity'] = 3
        items[1]['quantity'] = 2
        items[2]['quantity'] = 5
        subtotal = self.calculate_subtotal(items)
        self.assertAlmostEqual(subtotal, 289.90, places=2)
    
    def test_zero_quantity_edge_case(self):
        """Test edge case with zero quantity"""
        items = self.items.copy()
        items[0]['quantity'] = 0
        subtotal = self.calculate_subtotal(items)
        self.assertAlmostEqual(subtotal, 102.98, places=2)
    
    def test_large_quantity(self):
        """Test with maximum allowed quantity"""
        items = self.items.copy()
        items[0]['quantity'] = 99
        subtotal = self.calculate_subtotal(items)
        self.assertAlmostEqual(subtotal, 2990.00, places=2)
    
    def test_real_time_update_logic(self):
        """Test that real-time updates calculate correctly"""
        items = self.items.copy()
        # Simulate multiple rapid updates
        items[0]['quantity'] = 5
        subtotal1 = self.calculate_subtotal(items)
        items[1]['quantity'] = 3
        subtotal2 = self.calculate_subtotal(items)
        items[2]['quantity'] = 10
        subtotal3 = self.calculate_subtotal(items)
        
        self.assertAlmostEqual(subtotal1, 239.92, places=2)
        self.assertAlmostEqual(subtotal2, 419.90, places=2)
        self.assertAlmostEqual(subtotal3, 549.80, places=2)

if __name__ == '__main__':
    unittest.main()

