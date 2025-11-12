#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT_DIR"

# ensure tests run
./run_tests.sh

# create compare report from results
python3 python/compare_results.py

echo "All done. See compare_report.md and results/ directory."