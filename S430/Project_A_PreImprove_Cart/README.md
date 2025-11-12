Project A — Pre-Improvement (stale totals)

Run in PowerShell (Windows):
- .\\run_tests.ps1

What this project contains:
- A minimal Flask mock backend at server/server_pre.py that stores a simple in-memory cart.
- A static frontend at src/index.html and src/static/cart.js that increments/decrements quantities but does NOT update subtotals in place; requires clicking "Refresh Totals" to fetch server-canonical totals.
- E2E tests (Playwright) in tests/test_pre_cart.py that simulate the broken behavior and save screenshots to screenshots/.

Notes: To make tests reproducible, use the provided requirements.txt and run the powershell setup script. Screenshots and results are saved to snapshots and results directories.
