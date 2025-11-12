#!/bin/bash

# Run tests for Project B
echo "========================================="
echo "Running tests for Project B (Post-Improvement)"
echo "========================================="

# Create results directory
mkdir -p results

# Run unit tests
echo ""
echo "Running unit tests..."
python -m pytest tests/test_calculations.py -v > results/log_post.txt 2>&1
UNIT_TEST_EXIT=$?

# Run E2E tests
echo ""
echo "Running E2E tests..."
python tests/test_e2e.py >> results/log_post.txt 2>&1
E2E_TEST_EXIT=$?

# Summary
echo ""
echo "========================================="
echo "Test Summary"
echo "========================================="
echo "Unit tests exit code: $UNIT_TEST_EXIT"
echo "E2E tests exit code: $E2E_TEST_EXIT"
echo ""
echo "Results saved to results/results_post.json"
echo "Logs saved to results/log_post.txt"
echo "Screenshots saved to results/screenshot_post_*.png"

if [ $UNIT_TEST_EXIT -eq 0 ] && [ $E2E_TEST_EXIT -eq 0 ]; then
    echo "All tests passed!"
    exit 0
else
    echo "Some tests failed. Check logs for details."
    exit 1
fi

