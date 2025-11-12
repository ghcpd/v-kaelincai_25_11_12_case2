#!/bin/bash
# Project B - Post-Improvement Run Tests Script
# Starts server, runs tests, captures screenshots, and generates results

set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVER_SCRIPT="$PROJECT_DIR/server/server_post.py"
VENV_DIR="$PROJECT_DIR/.venv"
RESULTS_DIR="$PROJECT_DIR/results"
LOGS_DIR="$PROJECT_DIR/logs"
SCREENSHOTS_DIR="$PROJECT_DIR/screenshots"

# Create directories
mkdir -p "$RESULTS_DIR" "$LOGS_DIR" "$SCREENSHOTS_DIR"

echo "========================================"
echo "Project B: Post-Improvement Cart Tests"
echo "========================================"

# Create virtual environment if needed
if [ ! -d "$VENV_DIR" ]; then
    echo "Creating virtual environment..."
    python -m venv "$VENV_DIR"
fi

# Activate virtual environment
echo "Activating virtual environment..."
source "$VENV_DIR/bin/activate"

# Install dependencies
echo "Installing dependencies..."
pip install -q -r "$PROJECT_DIR/requirements.txt"

# Install Playwright browsers
echo "Installing Playwright browsers..."
playwright install chromium

# Start server
echo "Starting Flask server..."
python "$SERVER_SCRIPT" > "$LOGS_DIR/server.log" 2>&1 &
SERVER_PID=$!
echo "Server started with PID: $SERVER_PID"

# Wait for server to be ready
sleep 3

# Run tests
echo "Running E2E tests..."
python -m pytest "$PROJECT_DIR/tests/test_post_cart.py" -v -s --tb=short \
    > "$LOGS_DIR/test_results.log" 2>&1 || true

# Copy shared test calculations
echo "Running unit tests for price calculations..."
python -m pytest "$(dirname "$PROJECT_DIR")/shared_artifacts/test_calculations.py" -v \
    > "$LOGS_DIR/unit_tests.log" 2>&1 || true

# Stop server
echo "Stopping server..."
kill $SERVER_PID 2>/dev/null || true
wait $SERVER_PID 2>/dev/null || true

# Generate summary
echo "========================================"
echo "Test Results Summary"
echo "========================================"
echo "Results saved to: $RESULTS_DIR/"
echo "Screenshots saved to: $SCREENSHOTS_DIR/"
echo "Logs saved to: $LOGS_DIR/"

# Show results if available
if [ -f "$RESULTS_DIR/results_post.json" ]; then
    echo ""
    echo "Test Execution Results:"
    cat "$RESULTS_DIR/results_post.json" | head -100
fi

echo ""
echo "========================================"
echo "Test Execution Complete"
echo "========================================"
