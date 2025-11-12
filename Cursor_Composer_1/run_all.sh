#!/bin/bash

# Master script to run both projects and generate comparison report
echo "========================================="
echo "Running Complete Experiment"
echo "========================================="

START_TIME=$(date +%s)
START_TIME_READABLE=$(date)

# Create shared results directory
mkdir -p results
mkdir -p project_a/results
mkdir -p project_b/results

# Function to check if server is running
check_server() {
    local port=$1
    if curl -s http://localhost:$port > /dev/null 2>&1; then
        return 0
    else
        return 1
    fi
}

# Start Project A server in background
echo ""
echo "Starting Project A server on port 3000..."
cd project_a
python app.py > ../results/server_a.log 2>&1 &
SERVER_A_PID=$!
cd ..

# Wait for server to start
sleep 3
if check_server 3000; then
    echo "Project A server started successfully"
else
    echo "ERROR: Project A server failed to start"
    kill $SERVER_A_PID 2>/dev/null
    exit 1
fi

# Run Project A tests
echo ""
echo "Running Project A tests..."
cd project_a
bash run_tests.sh
cd ..

# Start Project B server in background
echo ""
echo "Starting Project B server on port 3001..."
cd project_b
python app.py > ../results/server_b.log 2>&1 &
SERVER_B_PID=$!
cd ..

# Wait for server to start
sleep 3
if check_server 3001; then
    echo "Project B server started successfully"
else
    echo "ERROR: Project B server failed to start"
    kill $SERVER_A_PID $SERVER_B_PID 2>/dev/null
    exit 1
fi

# Run Project B tests
echo ""
echo "Running Project B tests..."
cd project_b
bash run_tests.sh
cd ..

# Stop servers
echo ""
echo "Stopping servers..."
kill $SERVER_A_PID $SERVER_B_PID 2>/dev/null
sleep 2

# Generate comparison report
echo ""
echo "Generating comparison report..."
python generate_report.py

END_TIME=$(date +%s)
END_TIME_READABLE=$(date)
DURATION=$((END_TIME - START_TIME))

echo ""
echo "========================================="
echo "Experiment Complete"
echo "========================================="
echo "Start Time: $START_TIME_READABLE"
echo "End Time: $END_TIME_READABLE"
echo "Duration: ${DURATION} seconds"
echo ""
echo "Results available in:"
echo "  - results/compare_report.md"
echo "  - project_a/results/"
echo "  - project_b/results/"

