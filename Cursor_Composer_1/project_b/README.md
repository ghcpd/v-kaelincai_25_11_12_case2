# Project B - Post-Improvement Shopping Cart

## Overview

This is the improved implementation with real-time cart pricing updates, inline validation, and error handling. It demonstrates the "after" state of the UI/UX improvement.

## Features

- ✅ **Real-time updates**: Totals update instantly on quantity changes
- ✅ **Inline validation**: Error messages for invalid inputs
- ✅ **Optimistic updates**: Immediate UI feedback with server sync
- ✅ **Error handling**: Graceful rollback on server failures
- ✅ **Smooth animations**: Visual feedback for price updates

## Running the Application

### Start the Server

```bash
python app.py
```

The application will be available at http://localhost:3001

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

1. **Optimistic updates**: UI updates immediately, then syncs with server
2. **Real-time synchronization**: API calls on every quantity change
3. **Inline validation**: Client-side validation with clear error messages
4. **Error resilience**: Rollback to last known good state on failures
5. **Visual feedback**: Animations and transitions for better UX

## Improvements Over Project A

1. **No manual refresh needed**: Totals update automatically
2. **Better validation**: Inline error messages guide users
3. **Error handling**: Graceful degradation on network issues
4. **Performance**: Optimistic updates reduce perceived latency
5. **User experience**: Smooth animations and immediate feedback

## Test Plan

See `shared/test_data.json` for canonical test cases.

Test scenarios:
1. Real-time increment/decrement
2. Real-time manual input
3. Invalid input validation
4. Multiple rapid updates
5. Error handling and rollback

