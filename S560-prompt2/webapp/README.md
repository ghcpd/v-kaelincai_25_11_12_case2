# Real-time Cart Pricing Demo — Pre/Post Improvement

This workspace contains two projects to demonstrate a UI/UX improvement for real-time cart pricing:

- Project A (pre-improvement): a stale cart where totals only update after a refresh
- Project B (post-improvement): a reactive cart with immediate updates, inline validation, optimistic updates, and graceful rollback

Setup & Run
1. Ensure Python 3.10+ is installed and your shell / environment can run Python commands.
2. Install Python requirements for both projects: `pip install -r project_a/requirements.txt` and `pip install -r project_b/requirements.txt`.

Linux/macOS/Bash users:
- Run static server: `python -m http.server 3000` from the workspace root.
- Start API servers: `python project_a/server.py` and `python project_b/server.py`.
- Open `http://localhost:3000` in a browser to view the UI.

Windows/PowerShell users:
- Use `python -m http.server 3000 --directory <path-to-workspace>`, or run `.
un_all.sh` via WSL (`bash run_all.sh`) or manually start servers in separate terminals.

Automated tests
- Each project includes: unit tests and Playwright E2E tests in `project_x/tests/`.
- To run unit tests: `python -m unittest project_a.tests.test_calc` (and similar for project_b).
- To run Playwright E2E tests, you must install Playwright browsers:
  - `python -m playwright install chromium`.
- Use the helper script for convenience in *nix workflows: `bash project_a/run_tests.sh` and `bash project_b/run_tests.sh`.
- On Windows, run the equivalent commands within PowerShell or WSL.

Aggregate report & artifacts
- Use `bash run_all.sh` in a Unix-like environment or run the steps manually on Windows to generate `results/` items and `compare_report.md` which includes visual (screenshots), metrics (latency), and correctness summary.

Notes
- Playwright tests may not run correctly if the static server isn't reachable or if CORS issues occur (e.g. loading file:/// paths while contacting http:// backends). For reliable E2E results, run a proper `http` front-end server and ensure the APIs are reachable under the same-origin rules or configure CORS accordingly.
- Use `results/` to review `results_pre.json`, `results_post.json`, `log_pre.txt`, `log_post.txt`, the artifacts (screenshots), and `compare_report.md` for a summary view.

Artifacts
- `results/results_pre.json`, `results/screenshot_pre_after_click.png`, `results/log_pre.txt`
- `results/results_post.json`, `results/screenshot_post_after_click.png`, `results/log_post.txt`
- `compare_report.md` summarizing results and comparisons

Design notes
- Project A's UI intentionally does not recalc totals on client changes; totals are refreshed only via a `Refresh totals` button which triggers a server call.
- Project B's UI computes totals on the client instantly and attempts to sync with server for final validation. If the server rejects or fails (simulated), the client reverts the optimistic update and shows inline error.

Evaluation metrics
- Latency: measured in ms for server operations.
- Correctness: subtotals and totals reflect quantities correctly.
- Error handling: rollback behavior and user-visible errors are validated.
- Visual proof: screenshots for each test case.
