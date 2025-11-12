#!/bin/bash
# Master script to run both Project A and Project B tests and generate comparison report

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "=========================================="
echo "Shopping Cart UX Improvement Evaluation"
echo "=========================================="
echo ""

# Create results directory
mkdir -p results

# Run Project A tests
echo "=========================================="
echo "Running Project A (Pre-Improvement)"
echo "=========================================="
cd Project_A_PreImprove_Cart
bash run_tests.sh
cd ..

# Copy Project A results
if [ -f Project_A_PreImprove_Cart/results/results_pre.json ]; then
    cp Project_A_PreImprove_Cart/results/results_pre.json results/
fi
if [ -d Project_A_PreImprove_Cart/screenshots ]; then
    cp Project_A_PreImprove_Cart/screenshots/*.png results/ 2>/dev/null || true
fi
if [ -f Project_A_PreImprove_Cart/logs/log_pre.txt ]; then
    cp Project_A_PreImprove_Cart/logs/log_pre.txt results/ 2>/dev/null || true
fi

echo ""
echo "=========================================="
echo "Running Project B (Post-Improvement)"
echo "=========================================="
cd Project_B_PostImprove_Cart
bash run_tests.sh
cd ..

# Copy Project B results
if [ -f Project_B_PostImprove_Cart/results/results_post.json ]; then
    cp Project_B_PostImprove_Cart/results/results_post.json results/
fi
if [ -d Project_B_PostImprove_Cart/screenshots ]; then
    cp Project_B_PostImprove_Cart/screenshots/*.png results/ 2>/dev/null || true
fi
if [ -f Project_B_PostImprove_Cart/logs/log_post.txt ]; then
    cp Project_B_PostImprove_Cart/logs/log_post.txt results/ 2>/dev/null || true
fi

# Generate comparison report
echo ""
echo "=========================================="
echo "Generating Comparison Report"
echo "=========================================="
python3 generate_compare_report.py

echo ""
echo "=========================================="
echo "Evaluation Complete!"
echo "=========================================="
echo ""
echo "Results saved to: results/"
echo "  - results_pre.json: Project A test results"
echo "  - results_post.json: Project B test results"
echo "  - compare_report.md: Comparison report with screenshots"
echo "  - Screenshots: screenshot_pre_*.png and screenshot_post_*.png"
echo ""
echo "View the comparison report:"
echo "  cat results/compare_report.md"
echo ""

