# Real-time Cart Pricing Experiment

This project demonstrates two shopping cart experiences: a stale cart (Project A) and a reactive cart (Project B).

Folders:
- /pre: Project A (stale cart)
- /post: Project B (reactive cart)
- /server: Flask backend simulation at port 5000
- /python/tests: Unit and E2E tests (using pytest and Playwright)
- /results: Test outputs, logs and screenshots

Quickstart (Linux/macOS):
1. ./run_tests.sh

Quickstart (Windows PowerShell):
1. ./run_tests.ps1

Outputs:
- results/results_pre.json, results_post.json
- results/*.png screenshots
- results/*.txt logs
- compare_report.md summarizing results

Design decisions:
- Static HTML frontends for simplicity and portability
- Flask backend to simulate latency and failures for testing rollback
- Playwright tests to validate UX behavior and capture screenshots

Contact the author for further extensions and CI integration.
