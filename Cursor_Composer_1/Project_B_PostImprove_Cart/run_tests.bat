@echo off
REM Run tests for Project B - Post-Improvement Cart (Windows)

cd /d %~dp0

echo ==========================================
echo Project B: Post-Improvement Cart Tests
echo ==========================================

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Create directories
if not exist results mkdir results
if not exist screenshots mkdir screenshots
if not exist logs mkdir logs

REM Start server in background
echo Starting server...
cd server
start /B python server_post.py > ..\logs\log_post.txt 2>&1
cd ..

REM Wait for server to start
echo Waiting for server to start...
timeout /t 3 /nobreak >nul

REM Check if server is running
curl -s http://localhost:5001/health >nul 2>&1
if errorlevel 1 (
    echo ERROR: Server failed to start
    exit /b 1
)

echo Server started

REM Run tests
echo Running tests...
pytest tests\test_post_cart.py -v --tb=short > logs\test_output.txt 2>&1
set TEST_EXIT_CODE=%ERRORLEVEL%

REM Copy screenshots to results
if exist screenshots\*.png (
    copy screenshots\*.png results\ >nul 2>&1
)

REM Display summary
echo.
echo ==========================================
echo Test Summary
echo ==========================================
if exist results\results_post.json (
    python -c "import json; f=open('results/results_post.json'); d=json.load(f); s=d.get('summary',{}); print('Total tests:', s.get('total_tests',0)); print('Passed:', s.get('passed',0)); print('Failed:', s.get('failed',0)); print('Avg latency:', s.get('avg_latency_ms',0), 'ms')"
)

echo.
echo Results saved to: results\results_post.json
echo Logs saved to: logs\log_post.txt
echo Screenshots saved to: screenshots\

if %TEST_EXIT_CODE%==0 (
    echo All tests completed successfully!
    exit /b 0
) else (
    echo Some tests failed. Check logs for details.
    exit /b 1
)

