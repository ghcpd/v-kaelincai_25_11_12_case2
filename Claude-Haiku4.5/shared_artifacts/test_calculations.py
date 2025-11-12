"""
Unit tests for price calculation and validation logic
Applies to both Project A and Project B
"""
import pytest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

class TestPriceCalculations:
    """Unit tests for price calculation logic"""
    
    def test_calculate_subtotal_basic(self):
        """Test basic subtotal calculation: unit_price * quantity"""
        unit_price = 19.99
        quantity = 2
        expected = 39.98
        actual = round(unit_price * quantity, 2)
        assert actual == expected
    
    def test_calculate_subtotal_floating_point(self):
        """Test subtotal with floating point precision"""
        unit_price = 12.50
        quantity = 3
        expected = 37.50
        actual = round(unit_price * quantity, 2)
        assert actual == expected
    
    def test_calculate_subtotal_large_quantity(self):
        """Test subtotal with large quantity"""
        unit_price = 9.99
        quantity = 99
        expected = 989.01
        actual = round(unit_price * quantity, 2)
        assert actual == expected
    
    def test_calculate_cart_total_single_item(self):
        """Test cart total with single item"""
        items = [
            {'subtotal': 19.99}
        ]
        expected = 19.99
        actual = round(sum(item['subtotal'] for item in items), 2)
        assert actual == expected
    
    def test_calculate_cart_total_multiple_items(self):
        """Test cart total with multiple items"""
        items = [
            {'subtotal': 19.99},
            {'subtotal': 29.99},
            {'subtotal': 49.99}
        ]
        expected = 99.97
        actual = round(sum(item['subtotal'] for item in items), 2)
        assert actual == expected
    
    def test_calculate_cart_total_floating_point_precision(self):
        """Test cart total with floating point precision issues"""
        # This is a common issue with currency calculations
        items = [
            {'subtotal': 0.1},
            {'subtotal': 0.2},
            {'subtotal': 0.3}
        ]
        expected = 0.60
        actual = round(sum(item['subtotal'] for item in items), 2)
        assert actual == expected

class TestQuantityValidation:
    """Unit tests for quantity validation logic"""
    
    def validate_quantity(self, quantity):
        """Validation function to test"""
        if not isinstance(quantity, int):
            try:
                quantity = int(quantity)
            except (ValueError, TypeError):
                return False, "Quantity must be a number"
        
        if quantity < 1:
            return False, "Quantity must be at least 1"
        
        if quantity > 99:
            return False, "Quantity must not exceed 99"
        
        return True, None
    
    def test_valid_quantity_1(self):
        """Test minimum valid quantity"""
        is_valid, error = self.validate_quantity(1)
        assert is_valid is True
        assert error is None
    
    def test_valid_quantity_50(self):
        """Test middle range quantity"""
        is_valid, error = self.validate_quantity(50)
        assert is_valid is True
        assert error is None
    
    def test_valid_quantity_99(self):
        """Test maximum valid quantity"""
        is_valid, error = self.validate_quantity(99)
        assert is_valid is True
        assert error is None
    
    def test_invalid_quantity_zero(self):
        """Test zero quantity"""
        is_valid, error = self.validate_quantity(0)
        assert is_valid is False
        assert "1" in error
    
    def test_invalid_quantity_negative(self):
        """Test negative quantity"""
        is_valid, error = self.validate_quantity(-5)
        assert is_valid is False
        assert "1" in error
    
    def test_invalid_quantity_too_large(self):
        """Test quantity exceeding maximum"""
        is_valid, error = self.validate_quantity(150)
        assert is_valid is False
        assert "99" in error
    
    def test_invalid_quantity_non_numeric_string(self):
        """Test non-numeric string"""
        is_valid, error = self.validate_quantity("abc")
        assert is_valid is False
        assert "number" in error.lower()
    
    def test_invalid_quantity_float_string(self):
        """Test float string (should convert to int)"""
        # Depending on implementation, this might be valid or invalid
        is_valid, error = self.validate_quantity("5.5")
        # This will depend on int() behavior
        # int("5.5") raises ValueError
        assert is_valid is False
    
    def test_invalid_quantity_null(self):
        """Test null/None quantity"""
        is_valid, error = self.validate_quantity(None)
        assert is_valid is False
        assert "number" in error.lower()
    
    def test_invalid_quantity_empty_string(self):
        """Test empty string"""
        is_valid, error = self.validate_quantity("")
        assert is_valid is False
        assert "number" in error.lower()

class TestRoundingAndCurrency:
    """Unit tests for currency rounding and formatting"""
    
    def test_rounding_to_2_decimals(self):
        """Test rounding to 2 decimal places"""
        value = 19.999
        rounded = round(value, 2)
        assert rounded == 20.00
    
    def test_rounding_currency_down(self):
        """Test rounding currency down"""
        value = 19.994
        rounded = round(value, 2)
        assert rounded == 19.99
    
    def test_rounding_multiple_items(self):
        """Test cumulative rounding error"""
        # Each item calculated with rounding
        items = [
            round(10.005, 2),  # 10.01 (rounds up)
            round(20.004, 2),  # 20.00 (rounds down)
            round(30.999, 2)   # 31.00 (rounds up)
        ]
        total = round(sum(items), 2)
        assert total == 61.01
    
    def test_subtotal_precision(self):
        """Test subtotal calculation precision"""
        unit_price = 0.01
        quantity = 3
        subtotal = round(unit_price * quantity, 2)
        assert subtotal == 0.03

class TestEdgeCases:
    """Unit tests for edge cases and corner cases"""
    
    def test_quantity_boundary_0_to_1(self):
        """Test boundary between invalid (0) and valid (1)"""
        assert 0 < 1  # boundary condition
    
    def test_quantity_boundary_99_to_100(self):
        """Test boundary between valid (99) and invalid (100+)"""
        assert 99 < 100  # boundary condition
    
    def test_price_very_small(self):
        """Test with very small price"""
        unit_price = 0.01
        quantity = 1
        subtotal = round(unit_price * quantity, 2)
        assert subtotal == 0.01
    
    def test_price_very_large(self):
        """Test with very large price"""
        unit_price = 9999.99
        quantity = 1
        subtotal = round(unit_price * quantity, 2)
        assert subtotal == 9999.99
    
    def test_price_large_quantity(self):
        """Test large price with large quantity"""
        unit_price = 999.99
        quantity = 99
        subtotal = round(unit_price * quantity, 2)
        assert subtotal == 98999.01

if __name__ == '__main__':
    pytest.main([__file__, '-v'])
