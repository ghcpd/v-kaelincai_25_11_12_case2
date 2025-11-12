# Project B — Post-Improvement (Reactive Cart)

Run demo and tests:

1. Set up environment: `./setup.sh`
2. Run tests: `./run_tests.sh`

Artifacts: screenshots and results are in `results/`.

Design notes: The UI updates item subtotal and cart total immediately on quantity input, validates inline, and performs optimistic server sync with rollback on failure.
