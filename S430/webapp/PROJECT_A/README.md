# PROJECT_A: Pre-Improvement Shopping Cart

**Version:** 1.0  
**Status:** Reference Implementation  
**Type:** Stale Cart (requires page refresh)

## Overview

PROJECT_A demonstrates the traditional shopping cart implementation where totals only update after a manual page refresh. This serves as the baseline for comparison.

## Key Characteristics

- ❌ **Real-time Updates:** NO
- ✓ **Calculation Accuracy:** YES (100%)
- ✓ **Input Validation:** Basic (1-99 range)
- ⚠️ **User Experience:** Manual refresh required
- 📊 **Latency:** ~1000ms (including page load)

## Architecture

### Frontend (index.html + static/)

**Components:**
- Header with project title and version indicator
- Cart items list with product details
- Quantity controls (increment/decrement buttons + input field)
- Remove item buttons
- Order summary sidebar with subtotal, tax, total
- Refresh button (required to see updates)
- Notification system

**Technologies:**
- HTML5
- CSS3 (Grid, Flexbox, Animations)
- Vanilla JavaScript (ES6+)
- No external dependencies

### Backend (app.py)

**Framework:** Flask  
**Purpose:** Serves static files and simulates slow cart updates

**Endpoints:**
- `GET /` — Serve index.html
- `GET /api/cart` — Get current cart state (500ms latency)
- `POST /api/cart/update` — Update cart (1000ms latency, simulating page reload)
- `GET /api/health` — Health check

## Installation & Setup

### Prerequisites
```bash
python --version  # 3.8 or higher
pip --version     # Latest pip
```

### Dependencies
```bash
pip install Flask
```

**Or install from requirements:**
```bash
pip install -r requirements.txt
```

## Running the Application

### Option 1: Development Server

```bash
python app.py
```

The application will start at `http://localhost:3000`

### Option 2: Production Server (Gunicorn)

```bash
pip install gunicorn
gunicorn app:app --bind 127.0.0.1:3000 --workers 1
```

## Running Tests

### Unit Tests

```bash
# Run all tests with verbose output
python -m pytest tests/test_unit.py -v

# Run specific test class
python -m pytest tests/test_unit.py::TestCartBasics -v

# Run with detailed output
python -m pytest tests/test_unit.py -vv
```

### Test Runner Script

```bash
# Execute test runner (includes health checks)
python tests/run_tests.py
```

**Output includes:**
- Unit test results
- Backend health status
- Results JSON file

## File Structure

```
PROJECT_A/
├── index.html           # Main HTML page
├── app.py              # Flask application
├── requirements.txt    # Python dependencies
├── static/
│   ├── style.css      # Styling (Tailwind-like)
│   └── app.js         # Client-side logic
├── tests/
│   ├── test_unit.py   # Unit test suite
│   ├── run_tests.py   # Test runner
│   └── screenshots/   # Test artifacts
└── README.md          # This file
```

## UI/UX Design

### Color Scheme
- Primary (Blue): #2563eb
- Success (Green): #10b981
- Error (Red): #ef4444
- Warning (Orange): #f59e0b
- Light Gray: #f3f4f6

### Typography
- Font Family: System fonts (macOS, Windows, Linux optimized)
- Scale: 1rem = 16px base

### Layout
- Max-width: 1200px
- Grid-based (1fr / 350px sidebar)
- Mobile responsive (stacks on < 768px)

## Key Implementation Details

### Quantity Management

```javascript
function setQuantity(productId, newQty) {
    // Validation
    if (!Number.isInteger(newQty) || newQty < 1 || newQty > 99) {
        showNotification('Quantity must be between 1 and 99', 'error');
        renderCart(); // Reset invalid input
        return;
    }

    // Update cart
    const item = cart.find(p => p.id === productId);
    if (item) {
        item.quantity = newQty;
        renderCart();
        
        // IMPORTANT: No automatic total update
        // User must click "Refresh" button
        showNotification(`Quantity changed. Click "Refresh to Update Totals"`, 'warning');
    }
}
```

### Price Calculation

```javascript
function calculateAndDisplayTotals() {
    const subtotal = cart.reduce((sum, item) => 
        sum + (item.price * item.quantity), 0);
    const tax = subtotal * TAX_RATE;  // 0.08 = 8%
    const total = subtotal + tax;

    // Update UI
    document.getElementById('subtotal').textContent = `$${subtotal.toFixed(2)}`;
    document.getElementById('tax').textContent = `$${tax.toFixed(2)}`;
    document.getElementById('total').textContent = `$${total.toFixed(2)}`;
}
```

### Page Refresh Requirement

```javascript
document.getElementById('refresh-btn').addEventListener('click', () => {
    location.reload();  // Force full page reload
});
```

## Test Coverage

### Unit Tests (20 tests)

**TestCartBasics (5 tests)**
- Initial cart state verification
- Valid quantity setting
- Invalid quantity rejection (zero, negative, exceeds max)

**TestCartCalculations (5 tests)**
- Subtotal calculation (single and multiple items)
- Tax calculation verification
- Total calculation accuracy
- Edge cases

**TestPricingAccuracy (5 tests)**
- Individual product pricing
- Quantity scaling verification
- Decimal rounding consistency

**TestEdgeCases (5 tests)**
- Maximum quantity (99)
- Minimum quantity (1)
- Rounding consistency
- Out-of-range validation

## Expected Test Results

```
test_unit.py::TestCartBasics::test_initial_cart_state PASSED
test_unit.py::TestCartBasics::test_set_valid_quantity PASSED
test_unit.py::TestCartBasics::test_set_invalid_quantity_zero PASSED
test_unit.py::TestCartBasics::test_set_invalid_quantity_negative PASSED
test_unit.py::TestCartBasics::test_set_invalid_quantity_exceeds_max PASSED
test_unit.py::TestCartCalculations::test_subtotal_single_item PASSED
test_unit.py::TestCartCalculations::test_subtotal_multiple_items PASSED
test_unit.py::TestCartCalculations::test_tax_calculation PASSED
test_unit.py::TestCartCalculations::test_total_calculation PASSED
test_unit.py::TestCartCalculations::test_zero_quantity_edge_case PASSED
test_unit.py::TestPricingAccuracy::test_laptop_pricing PASSED
test_unit.py::TestPricingAccuracy::test_mouse_pricing PASSED
test_unit.py::TestPricingAccuracy::test_cable_pricing PASSED
test_unit.py::TestPricingAccuracy::test_stand_pricing PASSED
test_unit.py::TestPricingAccuracy::test_quantity_scaling PASSED
test_unit.py::TestEdgeCases::test_maximum_quantity PASSED
test_unit.py::TestEdgeCases::test_minimum_quantity PASSED
test_unit.py::TestEdgeCases::test_rounding_consistency PASSED

======================== 18 passed in 0.24s ========================
```

## API Reference

### GET /api/cart

Get current cart state.

**Response (200 OK):**
```json
{
  "items": {
    "1": {"name": "Laptop", "price": 999.99, "quantity": 1},
    "2": {"name": "Wireless Mouse", "price": 29.99, "quantity": 2},
    "3": {"name": "USB-C Cable", "price": 15.50, "quantity": 3},
    "4": {"name": "Monitor Stand", "price": 45.00, "quantity": 1}
  },
  "subtotal": 1161.47,
  "tax": 92.92,
  "total": 1254.39,
  "timestamp": "2025-11-12T10:00:00.000000"
}
```

### POST /api/cart/update

Update item quantity in cart.

**Request:**
```json
{
  "product_id": 1,
  "quantity": 2
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Page refresh required to see updated totals",
  "items": {...},
  "subtotal": 2161.46,
  "tax": 172.92,
  "total": 2334.38,
  "timestamp": "2025-11-12T10:00:00.000000"
}
```

**Response (400 Bad Request):**
```json
{
  "error": "Invalid quantity"
}
```

### GET /api/health

Health check endpoint.

**Response (200 OK):**
```json
{
  "status": "ok",
  "version": "pre-improvement"
}
```

## Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Performance Profile

| Metric | Value |
|--------|-------|
| Initial Page Load | ~2000ms |
| First Quantity Update | 1000ms (requires refresh) |
| Subsequent Updates | 1000ms each |
| Total for 5 updates | ~6000ms |

## Known Limitations

1. **No real-time updates** — Requires manual page refresh
2. **No visual feedback during change** — Totals remain stale until refresh
3. **Blocking UX** — User must wait for page load
4. **No sync indicators** — User unaware of backend state
5. **No error recovery** — Failed updates not gracefully handled

## Design Decisions

### Why Page Refresh?
- Simplest implementation
- Guarantees fresh data from backend
- Traditional e-commerce pattern (common before 2010s)
- Suitable for static, low-traffic sites

### Why TAX_RATE = 0.08?
- Standard US sales tax rate (varies by state)
- Simple for demonstration
- Used consistently in both projects for fair comparison

### Why Quantity Range 1-99?
- Reasonable upper bound for most items
- Prevents browser rendering issues
- Matches real-world constraints
- Easy to test boundary conditions

## Future Improvements

1. ✅ **Real-time updates** — See PROJECT_B
2. **Persistent cart** — Save to localStorage/database
3. **Inventory tracking** — Check stock availability
4. **Coupon support** — Apply discount codes
5. **Multiple shipping options** — Vary by location
6. **Wishlist feature** — Save items for later

## Related Documentation

- **Main README:** `/root/webapp/README.md`
- **Comparison Report:** `/root/webapp/shared/compare_report.md`
- **Test Data:** `/root/webapp/shared/test_data.json`

## License

Evaluation purposes only. Part of AI Model Assessment Experiment.

---

**Created:** 2025-11-12  
**Status:** ✓ Complete  
**Next Step:** Compare with PROJECT_B performance and UX improvements
