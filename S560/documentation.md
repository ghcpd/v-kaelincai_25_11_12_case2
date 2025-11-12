# Task: Evaluation of Models on UI/UX Improvement — Real-time Cart Pricing

This workspace implements two demo projects to evaluate a UX improvement: making the item subtotal and cart total update immediately when the user changes quantities, with inline validation and optimistic server sync.

- Project A: Pre Improve (stale totals)
- Project B: Post Improve (reactive immediate updates, validation and rollback)

Test scenario, acceptance criteria, test data, and evaluation metrics are included. Use `run_all.sh` to run both demo projects and generate the compare report.

Key files:
- data/test_data.json — canonical test cases (>=5)
- run_all.sh / run_all.ps1 — run the whole evaluation and produce compare_report.md in results/
- Project_X_PreImprove_Cart and Project_B_PostImprove_Cart — the project code, tests, and results

Manual checks recommended after automated tests: cross-browser testing, device emulation, screen reader support, and currency-formatting validations.

Limitations: Browser headless mode may differ slightly from real user environments; timing and network conditions simulated with fixed sleeps return approximate latency measurements.

Start/end/duration will be populated by running `run_all.sh` which writes timestamps into the compare report.
