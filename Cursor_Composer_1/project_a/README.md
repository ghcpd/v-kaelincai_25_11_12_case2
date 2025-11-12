# Project A - Pre-Improvement Shopping Cart

## Overview

This is the baseline implementation of a shopping cart that requires manual refresh to update totals. It demonstrates the "before" state of the UI/UX improvement.

## Features

- Basic cart functionality
- Increment/decrement buttons
- Manual quantity input
- **Manual refresh required** to update totals

## Running the Application

### Start the Server

```bash
python app.py
```

The application will be available at http://localhost:3000

### Run Tests

```bash
bash run_tests.sh
```

Or manually:

```bash
# Unit tests
python -m pytest tests/test_calculations.py -v

# E2E tests (requires server running)
python tests/test_e2e.py
```

## Design Decisions

1. **Server-side calculation**: Totals are calculated on the server to ensure accuracy
2. **Explicit refresh**: User must click "Refresh Totals" to see updated prices
3. **Simple validation**: Relies on browser's built-in number input validation

## Limitations

- Totals don't update automatically
- No inline validation feedback
- No error handling UI
- Requires user action to see price changes

## Test Plan

See `shared/test_data.json` for canonical test cases.

Test scenarios:
1. Basic increment/decrement
2. Manual quantity input
3. Invalid input handling
4. Multiple quantity changes

