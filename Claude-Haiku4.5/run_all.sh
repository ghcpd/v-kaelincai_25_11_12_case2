#!/bin/bash
# Master Test Runner - Runs both Project A and Project B tests
# Aggregates results and generates comparison report

set -e

WORKSPACE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_A_DIR="$WORKSPACE_DIR/Project_A_PreImprove_Cart"
PROJECT_B_DIR="$WORKSPACE_DIR/Project_B_PostImprove_Cart"
SHARED_DIR="$WORKSPACE_DIR/shared_artifacts"
RESULTS_DIR="$SHARED_DIR/results"

# Create results directory
mkdir -p "$RESULTS_DIR"

echo "========================================"
echo "Master Test Suite - Cart UX Improvement"
echo "========================================"
echo ""
echo "Workspace: $WORKSPACE_DIR"
echo ""

# Run Project A tests
echo "Running Project A tests (Pre-Improvement)..."
echo "==========================================="
cd "$PROJECT_A_DIR"
bash run_tests.sh || echo "Project A tests completed with issues"

# Run Project B tests
echo ""
echo "Running Project B tests (Post-Improvement)..."
echo "=============================================="
cd "$PROJECT_B_DIR"
bash run_tests.sh || echo "Project B tests completed with issues"

# Copy results to shared results directory
echo ""
echo "Aggregating results..."
cp "$PROJECT_A_DIR/results/results_pre.json" "$RESULTS_DIR/" 2>/dev/null || true
cp "$PROJECT_B_DIR/results/results_post.json" "$RESULTS_DIR/" 2>/dev/null || true
cp "$PROJECT_A_DIR/logs/test_results.log" "$RESULTS_DIR/log_pre.txt" 2>/dev/null || true
cp "$PROJECT_B_DIR/logs/test_results.log" "$RESULTS_DIR/log_post.txt" 2>/dev/null || true

# Copy selected screenshots
mkdir -p "$RESULTS_DIR/screenshots"
cp "$PROJECT_A_DIR/screenshots/"*.png "$RESULTS_DIR/screenshots/" 2>/dev/null || true
cp "$PROJECT_B_DIR/screenshots/"*.png "$RESULTS_DIR/screenshots/" 2>/dev/null || true

# Generate comparison report
echo "Generating comparison report..."
python "$SHARED_DIR/generate_report.py" "$WORKSPACE_DIR" || echo "Report generation completed with issues"

echo ""
echo "========================================"
echo "Test Suite Complete"
echo "========================================"
echo ""
echo "Results location: $RESULTS_DIR/"
echo ""
echo "Files generated:"
echo "  - results_pre.json (Project A test results)"
echo "  - results_post.json (Project B test results)"
echo "  - log_pre.txt (Project A execution log)"
echo "  - log_post.txt (Project B execution log)"
echo "  - compare_report.md (Comparison report)"
echo "  - screenshots/ (Before and after screenshots)"
echo ""
