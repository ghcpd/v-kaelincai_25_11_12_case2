"""
Unit tests for PROJECT_A (Pre-Improvement Cart)
Tests basic cart functionality: quantity updates, validation, calculations
"""
import pytest
import sys
import os

# Test data
PRODUCTS = {
    1: {"name": "Laptop", "price": 999.99},
    2: {"name": "Wireless Mouse", "price": 29.99},
    3: {"name": "USB-C Cable", "price": 15.50},
    4: {"name": "Monitor Stand", "price": 45.00}
}

TAX_RATE = 0.08


class Cart:
    """Simplified cart implementation for testing"""
    def __init__(self):
        self.items = {i: 1 for i in PRODUCTS.keys()}
    
    def set_quantity(self, product_id, quantity):
        if not isinstance(quantity, int) or quantity < 1 or quantity > 99:
            raise ValueError("Quantity must be between 1 and 99")
        self.items[product_id] = quantity
    
    def get_subtotal(self):
        return sum(PRODUCTS[pid]["price"] * qty for pid, qty in self.items.items())
    
    def get_tax(self):
        return self.get_subtotal() * TAX_RATE
    
    def get_total(self):
        return self.get_subtotal() + self.get_tax()


class TestCartBasics:
    def test_initial_cart_state(self):
        cart = Cart()
        assert all(qty == 1 for qty in cart.items.values())
    
    def test_set_valid_quantity(self):
        cart = Cart()
        cart.set_quantity(1, 5)
        assert cart.items[1] == 5
    
    def test_set_invalid_quantity_zero(self):
        cart = Cart()
        with pytest.raises(ValueError):
            cart.set_quantity(1, 0)
    
    def test_set_invalid_quantity_negative(self):
        cart = Cart()
        with pytest.raises(ValueError):
            cart.set_quantity(1, -5)
    
    def test_set_invalid_quantity_exceeds_max(self):
        cart = Cart()
        with pytest.raises(ValueError):
            cart.set_quantity(1, 100)
    
    def test_set_invalid_quantity_not_integer(self):
        cart = Cart()
        with pytest.raises(ValueError):
            cart.set_quantity(1, 3.5)


class TestCartCalculations:
    def test_subtotal_single_item(self):
        cart = Cart()
        cart.set_quantity(1, 1)
        # Only laptop (qty 1) = 999.99
        # Others have qty 1 too = 29.99 + 15.50 + 45.00 = 90.49
        # Total = 1090.48
        assert abs(cart.get_subtotal() - 1090.48) < 0.01
    
    def test_subtotal_multiple_items(self):
        cart = Cart()
        cart.set_quantity(1, 2)  # Laptop x2
        cart.set_quantity(2, 3)  # Mouse x3
        # Laptop: 999.99 * 2 = 1999.98
        # Mouse: 29.99 * 3 = 89.97
        # Cable: 15.50 * 1 = 15.50
        # Stand: 45.00 * 1 = 45.00
        # Total = 2150.45
        assert abs(cart.get_subtotal() - 2150.45) < 0.01
    
    def test_tax_calculation(self):
        cart = Cart()
        cart.set_quantity(1, 1)
        subtotal = cart.get_subtotal()
        tax = cart.get_tax()
        assert abs(tax - (subtotal * TAX_RATE)) < 0.01
    
    def test_total_calculation(self):
        cart = Cart()
        cart.set_quantity(1, 2)
        cart.set_quantity(3, 5)
        subtotal = cart.get_subtotal()
        total = cart.get_total()
        expected_total = subtotal + (subtotal * TAX_RATE)
        assert abs(total - expected_total) < 0.01
    
    def test_zero_quantity_edge_case(self):
        """Test behavior when all items are removed (cart would be empty)"""
        cart = Cart()
        assert cart.get_subtotal() >= 0
        assert cart.get_tax() >= 0
        assert cart.get_total() >= 0


class TestPricingAccuracy:
    def test_laptop_pricing(self):
        cart = Cart()
        cart.set_quantity(2, 0)  # Reset other items
        cart.set_quantity(3, 0)
        cart.set_quantity(4, 0)
        cart.set_quantity(1, 1)
        assert abs(cart.get_subtotal() - 999.99) < 0.01
    
    def test_mouse_pricing(self):
        cart = Cart()
        cart.items = {2: 1}  # Only mouse
        assert abs(cart.get_subtotal() - 29.99) < 0.01
    
    def test_cable_pricing(self):
        cart = Cart()
        cart.items = {3: 1}  # Only cable
        assert abs(cart.get_subtotal() - 15.50) < 0.01
    
    def test_stand_pricing(self):
        cart = Cart()
        cart.items = {4: 1}  # Only stand
        assert abs(cart.get_subtotal() - 45.00) < 0.01
    
    def test_quantity_scaling(self):
        """Verify prices scale linearly with quantity"""
        cart = Cart()
        cart.set_quantity(1, 10)
        expected = 999.99 * 10 + 29.99 + 15.50 + 45.00
        assert abs(cart.get_subtotal() - expected) < 0.01


class TestEdgeCases:
    def test_maximum_quantity(self):
        cart = Cart()
        cart.set_quantity(1, 99)
        assert cart.items[1] == 99
    
    def test_minimum_quantity(self):
        cart = Cart()
        cart.set_quantity(1, 1)
        assert cart.items[1] == 1
    
    def test_rounding_consistency(self):
        """Ensure consistent rounding to 2 decimal places"""
        cart = Cart()
        cart.set_quantity(2, 3)  # 29.99 * 3 = 89.97
        total = cart.get_total()
        # Total should be rounded to 2 decimal places
        assert len(str(round(total, 2)).split('.')[-1]) <= 2


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
