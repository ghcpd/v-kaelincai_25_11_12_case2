Project B — Post-Improvement (reactive cart)

Run in PowerShell (Windows):
- .\\run_tests.ps1

What this project contains:
- A Flask mock server at server/server_post.py that supports simulation of latency and server failures.
- A reactive frontend at src/index.html and src/static/cart.reactive.js that recalculates subtotals and cart total on quantity changes, validates input (1–99), and does optimistic server sync with rollback if server rejects.
- E2E tests (Playwright) in tests/test_post_cart.py that cover the expected behaviors, edge cases and rollback on server failure.

Additions and details: Screenshots and results saved to the screenshots/ and results/ directories.
