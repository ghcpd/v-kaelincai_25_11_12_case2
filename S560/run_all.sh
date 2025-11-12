#!/usr/bin/env bash
set -e
ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"

# Run Project A tests
START_TIME=$(date -u +%Y-%m-%dT%H:%M:%SZ)
echo "Start: $START_TIME"

echo "Running Project A Pre-Improve tests..."
cd "$ROOT_DIR/Project_A_PreImprove_Cart"
./run_tests.sh

# Run Project B tests
echo "Running Project B Post-Improve tests..."
cd "$ROOT_DIR/Project_B_PostImprove_Cart"
./run_tests.sh

END_TIME=$(date -u +%Y-%m-%dT%H:%M:%SZ)
echo "End: $END_TIME"

# Aggregate results
mkdir -p "$ROOT_DIR/results"
cp Project_A_PreImprove_Cart/results/results_pre.json "$ROOT_DIR/results/results_pre.json" || true
cp Project_B_PostImprove_Cart/results/results_post.json "$ROOT_DIR/results/results_post.json" || true

# Copy screenshots
mkdir -p "$ROOT_DIR/results/screenshots"
cp Project_A_PreImprove_Cart/screenshots/* "$ROOT_DIR/results/screenshots/" || true
cp Project_B_PostImprove_Cart/screenshots/* "$ROOT_DIR/results/screenshots/" || true

# Simple compare: open results and produce markdown
python "$ROOT_DIR/scripts/generate_compare_report.py" "$START_TIME" "$END_TIME"

echo "Compare report generated at results/compare_report.md"
