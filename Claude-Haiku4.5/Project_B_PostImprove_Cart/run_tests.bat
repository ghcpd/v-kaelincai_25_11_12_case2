@echo off
REM Project B - Post-Improvement Run Tests Script (Windows)
REM Starts server, runs tests, captures screenshots, and generates results

setlocal enabledelayedexpansion

set PROJECT_DIR=%~dp0
set SERVER_SCRIPT=%PROJECT_DIR%server\server_post.py
set VENV_DIR=%PROJECT_DIR%.venv
set RESULTS_DIR=%PROJECT_DIR%results
set LOGS_DIR=%PROJECT_DIR%logs
set SCREENSHOTS_DIR=%PROJECT_DIR%screenshots

REM Create directories
if not exist "%RESULTS_DIR%" mkdir "%RESULTS_DIR%"
if not exist "%LOGS_DIR%" mkdir "%LOGS_DIR%"
if not exist "%SCREENSHOTS_DIR%" mkdir "%SCREENSHOTS_DIR%"

echo ========================================
echo Project B: Post-Improvement Cart Tests
echo ========================================

REM Create virtual environment if needed
if not exist "%VENV_DIR%" (
    echo Creating virtual environment...
    python -m venv "%VENV_DIR%"
)

REM Activate virtual environment
echo Activating virtual environment...
call "%VENV_DIR%\Scripts\activate.bat"

REM Install dependencies
echo Installing dependencies...
pip install -q -r "%PROJECT_DIR%requirements.txt"

REM Install Playwright browsers
echo Installing Playwright browsers...
playwright install chromium

REM Start server
echo Starting Flask server...
start "Flask Server" python "%SERVER_SCRIPT%" > "%LOGS_DIR%\server.log" 2>&1

REM Wait for server to be ready
timeout /t 3 /nobreak

REM Run tests
echo Running E2E tests...
python -m pytest "%PROJECT_DIR%tests\test_post_cart.py" -v -s --tb=short > "%LOGS_DIR%\test_results.log" 2>&1
if errorlevel 1 echo Test execution had warnings or failures

REM Run unit tests
echo Running unit tests for price calculations...
python -m pytest "..\shared_artifacts\test_calculations.py" -v > "%LOGS_DIR%\unit_tests.log" 2>&1
if errorlevel 1 echo Unit test execution had warnings or failures

REM Generate summary
echo ========================================
echo Test Results Summary
echo ========================================
echo Results saved to: %RESULTS_DIR%
echo Screenshots saved to: %SCREENSHOTS_DIR%
echo Logs saved to: %LOGS_DIR%

REM Show results if available
if exist "%RESULTS_DIR%\results_post.json" (
    echo.
    echo Test Execution Results:
    type "%RESULTS_DIR%\results_post.json" | more
)

echo.
echo ========================================
echo Test Execution Complete
echo ========================================

pause
