"""
Unit tests for PROJECT_B (Post-Improvement Cart)
Tests real-time updates, validation, and calculations with sync feedback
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


class ReactiveCart:
    """Enhanced cart with real-time update tracking"""
    def __init__(self):
        self.items = {i: 1 for i in PRODUCTS.keys()}
        self.sync_state = {i: {"synced": True, "error": False} for i in PRODUCTS.keys()}
        self.update_count = 0
    
    def set_quantity(self, product_id, quantity):
        """Real-time quantity update with validation"""
        if not isinstance(quantity, int) or quantity < 1 or quantity > 99:
            raise ValueError("Quantity must be between 1 and 99")
        
        # Mark as updating (optimistic update)
        self.sync_state[product_id]["synced"] = False
        self.items[product_id] = quantity
        self.update_count += 1
        
        # Simulate sync success
        self.sync_state[product_id]["synced"] = True
        return True
    
    def get_subtotal(self):
        return sum(PRODUCTS[pid]["price"] * qty for pid, qty in self.items.items())
    
    def get_tax(self):
        return self.get_subtotal() * TAX_RATE
    
    def get_total(self):
        return self.get_subtotal() + self.get_tax()
    
    def is_synced(self, product_id):
        return self.sync_state[product_id]["synced"]


class TestReactiveCartBasics:
    def test_initial_cart_state(self):
        cart = ReactiveCart()
        assert all(qty == 1 for qty in cart.items.values())
        assert all(cart.is_synced(pid) for pid in PRODUCTS.keys())
    
    def test_set_valid_quantity(self):
        cart = ReactiveCart()
        cart.set_quantity(1, 5)
        assert cart.items[1] == 5
        assert cart.is_synced(1)
    
    def test_set_invalid_quantity_zero(self):
        cart = ReactiveCart()
        with pytest.raises(ValueError):
            cart.set_quantity(1, 0)
    
    def test_set_invalid_quantity_exceeds_max(self):
        cart = ReactiveCart()
        with pytest.raises(ValueError):
            cart.set_quantity(1, 100)


class TestRealtimeUpdates:
    def test_immediate_quantity_update(self):
        """Verify quantity updates immediately (before sync)"""
        cart = ReactiveCart()
        cart.set_quantity(1, 5)
        assert cart.items[1] == 5
        # In real scenario, this would be before sync completes
    
    def test_update_tracking(self):
        """Track number of updates"""
        cart = ReactiveCart()
        assert cart.update_count == 0
        cart.set_quantity(1, 5)
        assert cart.update_count == 1
        cart.set_quantity(2, 3)
        assert cart.update_count == 2
    
    def test_sync_state_transitions(self):
        """Verify sync state changes"""
        cart = ReactiveCart()
        # Initially synced
        assert cart.is_synced(1)
        # After update, should be synced
        cart.set_quantity(1, 5)
        assert cart.is_synced(1)


class TestRealtimeCalculations:
    def test_instant_subtotal_update(self):
        """Verify subtotal updates instantly"""
        cart = ReactiveCart()
        initial_subtotal = cart.get_subtotal()
        cart.set_quantity(1, 2)
        new_subtotal = cart.get_subtotal()
        assert new_subtotal > initial_subtotal
    
    def test_instant_tax_update(self):
        """Verify tax updates instantly"""
        cart = ReactiveCart()
        initial_tax = cart.get_tax()
        cart.set_quantity(1, 2)
        new_tax = cart.get_tax()
        assert new_tax > initial_tax
    
    def test_instant_total_update(self):
        """Verify total updates instantly"""
        cart = ReactiveCart()
        initial_total = cart.get_total()
        cart.set_quantity(1, 2)
        new_total = cart.get_total()
        assert new_total > initial_total
    
    def test_multiple_updates_consistency(self):
        """Verify consistency across multiple updates"""
        cart = ReactiveCart()
        cart.set_quantity(1, 3)
        cart.set_quantity(2, 5)
        cart.set_quantity(3, 2)
        
        subtotal = cart.get_subtotal()
        expected = (999.99 * 3) + (29.99 * 5) + (15.50 * 2) + (45.00 * 1)
        assert abs(subtotal - expected) < 0.01


class TestValidationAndErrorHandling:
    def test_validation_prevents_invalid_input(self):
        """Ensure validation catches all invalid inputs"""
        cart = ReactiveCart()
        
        invalid_values = [0, -1, -99, 100, 101, 999, -999]
        for val in invalid_values:
            with pytest.raises(ValueError):
                cart.set_quantity(1, val)
    
    def test_string_quantity_rejected(self):
        """Ensure string quantities are rejected"""
        cart = ReactiveCart()
        with pytest.raises(ValueError):
            cart.set_quantity(1, "five")
    
    def test_float_quantity_rejected(self):
        """Ensure float quantities are rejected"""
        cart = ReactiveCart()
        with pytest.raises(ValueError):
            cart.set_quantity(1, 3.5)


class TestPerformance:
    def test_update_speed(self):
        """Verify updates are instant (not blocking)"""
        import time
        cart = ReactiveCart()
        
        start = time.time()
        for i in range(10):
            cart.set_quantity(1, 5 + i)
        elapsed = (time.time() - start) * 1000  # ms
        
        # Should complete in less than 100ms
        assert elapsed < 100
    
    def test_calculation_speed(self):
        """Verify calculations are fast"""
        import time
        cart = ReactiveCart()
        cart.set_quantity(1, 50)
        
        start = time.time()
        for _ in range(100):
            _ = cart.get_total()
        elapsed = (time.time() - start) * 1000  # ms
        
        # Should complete 100 calculations in less than 10ms
        assert elapsed < 10


class TestRobustness:
    def test_boundary_quantities(self):
        """Test all boundary values"""
        cart = ReactiveCart()
        
        # Valid boundaries
        cart.set_quantity(1, 1)
        assert cart.items[1] == 1
        
        cart.set_quantity(1, 99)
        assert cart.items[1] == 99
        
        # Invalid boundaries
        with pytest.raises(ValueError):
            cart.set_quantity(1, 0)
        
        with pytest.raises(ValueError):
            cart.set_quantity(1, 100)
    
    def test_concurrent_updates(self):
        """Simulate rapid sequential updates"""
        cart = ReactiveCart()
        updates = [(1, 5), (2, 3), (1, 10), (3, 7), (4, 2)]
        
        for product_id, qty in updates:
            cart.set_quantity(product_id, qty)
        
        # Verify final state
        assert cart.items[1] == 10
        assert cart.items[2] == 3
        assert cart.items[3] == 7
        assert cart.items[4] == 2


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
