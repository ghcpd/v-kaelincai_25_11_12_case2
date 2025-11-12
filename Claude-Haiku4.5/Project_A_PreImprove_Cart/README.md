# Shopping Cart UX Improvement - Project A: Pre-Improvement Baseline

This is the **before** state of the shopping cart implementation that demonstrates the problem requiring improvement: stale cart totals that require manual page refresh.

## Project Overview

### What This Project Demonstrates
- ❌ **The Problem**: Quantity changes are sent to the server but UI totals remain stale
- ❌ Users must manually refresh the page to see updated subtotals and cart total
- ❌ No inline validation - errors shown via browser alerts
- ❌ Poor user experience with hidden state changes

### Key Files

```
Project_A_PreImprove_Cart/
├── src/
│   ├── index.html          # Cart UI (static)
│   └── cart.js             # Basic frontend (no real-time updates)
├── server/
│   ├── server_pre.py       # Flask backend API
│   └── app.py              # Flask app wrapper
├── data/
│   └── (shared test data)
├── tests/
│   └── test_pre_cart.py    # E2E tests for baseline
├── requirements.txt        # Python dependencies
├── run_tests.sh           # Test execution script (Linux/Mac)
└── run_tests.bat          # Test execution script (Windows)
```

## Architecture

### Frontend (cart.js)
- Loads cart from `/api/cart` endpoint
- Renders cart items with quantity inputs
- **Limitation**: Quantity changes sent to server but UI NOT updated
- Requires manual page refresh to see changes

### Backend (server_pre.py)
- Provides `/api/cart` GET endpoint
- Provides `/api/cart/item/<id>/quantity` PUT endpoint
- Updates server-side state on quantity change
- Returns success message (but frontend ignores it)

## Setup Instructions

### Prerequisites
- Python 3.8+
- pip or conda
- (Optional) Docker for reproducible environment

### Quick Start

#### Linux/Mac
```bash
cd Project_A_PreImprove_Cart

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run tests
bash run_tests.sh
```

#### Windows
```bash
cd Project_A_PreImprove_Cart

# Create virtual environment
python -m venv .venv
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run tests
run_tests.bat
```

### Manual Testing

```bash
# Terminal 1: Start the server
python server/server_pre.py

# Terminal 2: Open browser
# Navigate to http://127.0.0.1:5000
```

**To see the problem in action:**
1. Note the current cart total (e.g., $19.99)
2. Click the + button to increment quantity
3. Notice: Subtotal and cart total do NOT update
4. Click "Refresh Cart" button
5. Now you see the updated totals

## Test Data

See `test_data.json` in the shared_artifacts directory for test case definitions.

### Test Cases Included
- **TC001**: Increment quantity (demonstrates stale UI)
- **TC002**: Decrement quantity (demonstrates stale UI)
- **TC003**: Manual input (valid)
- **TC004**: Invalid input (zero) - shows browser alert
- **TC005**: Invalid input (negative)
- **TC006**: Invalid input (non-numeric)
- **TC007**: Maximum quantity exceeded
- **TC008**: Network error (not fully testable without improvement)

## Running Tests

### Via Script (Recommended)

**Linux/Mac**:
```bash
bash run_tests.sh
```

**Windows**:
```bash
run_tests.bat
```

This will:
1. Create/activate virtual environment
2. Install dependencies
3. Install Playwright browsers
4. Start Flask server
5. Run E2E tests with Playwright
6. Run unit tests
7. Capture screenshots
8. Generate results JSON

### Manual Test Execution

```bash
# Activate virtual environment first
source .venv/bin/activate  # or .venv\Scripts\activate on Windows

# Run specific test
pytest tests/test_pre_cart.py::TestPreImprovementCart::test_tc001_increment_quantity -v

# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=server
```

## Test Results

Results are saved to `results/results_pre.json` with structure:
```json
[
  {
    "test_id": "TC001_increment_quantity",
    "test_description": "...",
    "status": "PASS|FAIL",
    "ui_update_latency_ms": 2000,
    "messages": ["..."],
    "assertions": [...]
  }
]
```

## Screenshots

### Before (Pre-Improvement)
- `screenshot_pre_TC001_before_refresh.png` - Stale totals after clicking +
- `screenshot_pre_TC001_after_refresh.png` - Totals updated after page refresh
- Additional screenshots for each test case

Location: `screenshots/`

## Logs

### Test Logs
- `logs/test_results.log` - Pytest output
- `logs/unit_tests.log` - Unit test results
- `logs/server.log` - Flask server debug output

## Server Configuration

### Configuration Endpoint
```bash
# Get current config
curl http://127.0.0.1:5000/api/config

# Set config to simulate failure
curl -X POST http://127.0.0.1:5000/api/config \
  -H "Content-Type: application/json" \
  -d '{"sync_failure_mode": "server_error"}'
```

### Configuration Options
```python
{
    "sync_failure_mode": "success" | "server_error" | "delay",
    "sync_latency_ms": 300,
    "should_log": true,
    "validation_enabled": true
}
```

## API Endpoints

### GET /
Returns the shopping cart HTML page.

### GET /api/cart
Returns current cart state.

**Response**:
```json
{
  "items": [
    {
      "item_id": "SKU001",
      "name": "Widget A",
      "unit_price": 19.99,
      "quantity": 1,
      "subtotal": 19.99
    }
  ],
  "cart_total": 19.99
}
```

### PUT /api/cart/item/{item_id}/quantity
Updates item quantity.

**Request**:
```json
{
  "quantity": 2
}
```

**Response (Success)**:
```json
{
  "status": "ok",
  "item_subtotal": 39.98,
  "cart_total": 39.98,
  "message": "Quantity updated. Please refresh to see changes."
}
```

**Response (Error)**:
```json
{
  "status": "error",
  "message": "Quantity must be between 1 and 99"
}
```

## Common Issues

### Issue: "Module not found: playwright"
**Solution**: 
```bash
pip install -r requirements.txt
playwright install chromium
```

### Issue: Port 5000 already in use
**Solution**: 
```bash
# Kill process on port 5000
# Linux/Mac:
lsof -i :5000 | grep LISTEN | awk '{print $2}' | xargs kill

# Windows:
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

### Issue: Tests timeout
**Solution**: 
- Server may not have started
- Check `logs/server.log` for errors
- Increase timeout in test code
- Ensure port 5000 is available

## Performance Characteristics

### Baseline Metrics
- **UI Update Latency**: ~2000ms (requires full page reload)
- **Server Response Time**: ~300ms
- **Validation**: Server-side only
- **Error Feedback**: Browser alert popup
- **State Persistence**: Lost on page refresh (must reload cart)

## Known Limitations

1. **Stale Totals**: Primary issue this project demonstrates
2. **No Optimistic Updates**: Users see no feedback while request is in flight
3. **Poor Error UX**: Alert popups for validation errors
4. **Requires Manual Refresh**: No way to keep UI in sync without user action
5. **Single Page Load**: Cart state from initial page load only

## Database / Persistence

This project uses **in-memory storage** only. Cart data is:
- Loaded from hardcoded fixture on server start
- Stored in Python dictionary (`cart_storage`)
- Lost when server restarts
- Not persisted to disk

For production, replace with real database (SQL, NoSQL, etc.)

## Security Considerations

### Current Implementation (Pre-Improvement)
- ⚠️ No authentication/authorization
- ⚠️ No CSRF protection
- ⚠️ No input sanitization on user names
- ⚠️ No rate limiting
- ⚠️ Prices hardcoded in frontend (security risk)

### Recommendations
- Add user authentication
- Implement CSRF tokens
- Validate all inputs server-side
- Add rate limiting
- Never send prices to frontend without verification
- Sanitize HTML output

## Comparison with Project B

See `../shared_artifacts/compare_report.md` for detailed comparison.

**Quick Summary**:
| Aspect | Project A | Project B |
|--------|-----------|-----------|
| UI Update Delay | ~2000ms | <100ms |
| Error Feedback | Alert | Inline |
| Validation | Server-only | Client+Server |
| User Flow | Change→Refresh→See | Change→See |

## Next Steps

To see the **improved** version:
1. Navigate to `Project_B_PostImprove_Cart/`
2. Read its README
3. Compare the implementations

To run both projects:
1. Go to workspace root
2. Run `bash run_all.sh` (Linux/Mac) or `run_all.bat` (Windows)
3. Check `shared_artifacts/results/compare_report.md`

## Help & Documentation

- See `../README.md` for workspace-level documentation
- See `shared_artifacts/test_data.json` for all test case definitions
- Check individual test files in `tests/` for detailed test logic
- Review `server/server_pre.py` for backend implementation

## Contact & Support

For issues with this project:
1. Check the logs: `logs/test_results.log`
2. Review known issues above
3. Check browser console for JavaScript errors (F12)
4. Verify Flask server is running: `curl http://127.0.0.1:5000/`

---

**This is the baseline (pre-improvement) version. See Project B for the solution.**
