# Shopping Cart UX Improvement — Pre and Post Projects

This workspace contains two self-contained Python projects that simulate a shopping cart UI with a pre-improvement baseline (stale totals requiring page refresh) and a post-improvement version with reactive UI updates, inline validation, and optimistic server sync with rollback.

Use `run_all.sh` to run the full test suite for both projects, generate results, and produce the comparison report.

Requirements: Python 3.10+, Bash or WSL for `run_all.sh`, or use the provided PowerShell scripts.

Project A: Project_A_PreImprove_Cart — Stale totals require refresh
Project B: Project_B_PostImprove_Cart — Reactive immediate updates, validation, server sync

See `data/test_data.json` for the canonical set of test cases.

To run each project separately:
- Windows PowerShell:
  - `cd Project_A_PreImprove_Cart; .\run_tests.ps1`
  - `cd Project_B_PostImprove_Cart; .\run_tests.ps1`

- Unix / Git Bash:
  - `cd Project_A_PreImprove_Cart; ./run_tests.sh`
  - `cd Project_B_PostImprove_Cart; ./run_tests.sh`

To run the full workflow:
- `./run_all.sh` (or the equivalent in PowerShell `.



Artifacts are saved in each project's `results/`, `logs/`, and `screenshots/`. After `run_all.sh`, aggregated artifacts are available in `results/` and a compare report `results/compare_report.md`.un_all.ps1` — not included by default.)