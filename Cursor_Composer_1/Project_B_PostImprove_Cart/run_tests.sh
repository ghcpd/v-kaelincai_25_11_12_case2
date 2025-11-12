#!/bin/bash
# Run tests for Project B - Post-Improvement Cart

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "=========================================="
echo "Project B: Post-Improvement Cart Tests"
echo "=========================================="

# Activate virtual environment
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

# Create directories
mkdir -p results
mkdir -p screenshots
mkdir -p logs

# Start server in background
echo "Starting server..."
cd server
python server_post.py > ../logs/log_post.txt 2>&1 &
SERVER_PID=$!
cd ..

# Wait for server to start
echo "Waiting for server to start..."
sleep 3

# Check if server is running
if ! curl -s http://localhost:5001/health > /dev/null; then
    echo "ERROR: Server failed to start"
    kill $SERVER_PID 2>/dev/null || true
    exit 1
fi

echo "Server started (PID: $SERVER_PID)"

# Run tests
echo "Running tests..."
pytest tests/test_post_cart.py -v --tb=short > logs/test_output.txt 2>&1
TEST_EXIT_CODE=$?

# Stop server
echo "Stopping server..."
kill $SERVER_PID 2>/dev/null || true
wait $SERVER_PID 2>/dev/null || true

# Copy screenshots to results if they exist
if [ -d screenshots ]; then
    cp screenshots/*.png results/ 2>/dev/null || true
fi

# Display summary
echo ""
echo "=========================================="
echo "Test Summary"
echo "=========================================="
if [ -f results/results_post.json ]; then
    python -c "
import json
with open('results/results_post.json') as f:
    data = json.load(f)
    summary = data.get('summary', {})
    print(f\"Total tests: {summary.get('total_tests', 0)}\")
    print(f\"Passed: {summary.get('passed', 0)}\")
    print(f\"Failed: {summary.get('failed', 0)}\")
    print(f\"Avg latency: {summary.get('avg_latency_ms', 0):.2f}ms\")
"
fi

echo ""
echo "Results saved to: results/results_post.json"
echo "Logs saved to: logs/log_post.txt"
echo "Screenshots saved to: screenshots/"

if [ $TEST_EXIT_CODE -eq 0 ]; then
    echo "All tests completed successfully!"
    exit 0
else
    echo "Some tests failed. Check logs for details."
    exit 1
fi

