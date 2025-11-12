# Project A — Pre-Improvement (Stale Totals)

Run demo and tests:

1. Set up environment: `./setup.sh`
2. Run tests: `./run_tests.sh`

Artifacts: screenshots and results are in `results/`.

Design notes: The UI does not update subtotals/totals upon quantity change; only the server refresh updates totals.

Server behaviour:
- GET /cart returns current cart
- POST /cart/update accepts JSON {item_id, quantity} and updates server state but the client does not perform immediate UI updates.
- You can simulate failure or delay: append `?fail=true` or `?delay=500` to `/cart/update` in a POST.
