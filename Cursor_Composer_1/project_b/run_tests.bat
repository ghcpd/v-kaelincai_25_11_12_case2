@echo off
REM Run tests for Project B (Windows)

echo =========================================
echo Running tests for Project B (Post-Improvement)
echo =========================================

REM Create results directory
if not exist results mkdir results

REM Run unit tests
echo.
echo Running unit tests...
python -m pytest tests/test_calculations.py -v > results\log_post.txt 2>&1
set UNIT_TEST_EXIT=%ERRORLEVEL%

REM Run E2E tests
echo.
echo Running E2E tests...
python tests/test_e2e.py >> results\log_post.txt 2>&1
set E2E_TEST_EXIT=%ERRORLEVEL%

REM Summary
echo.
echo =========================================
echo Test Summary
echo =========================================
echo Unit tests exit code: %UNIT_TEST_EXIT%
echo E2E tests exit code: %E2E_TEST_EXIT%
echo.
echo Results saved to results\results_post.json
echo Logs saved to results\log_post.txt
echo Screenshots saved to results\screenshot_post_*.png

if %UNIT_TEST_EXIT% EQU 0 if %E2E_TEST_EXIT% EQU 0 (
    echo All tests passed!
    exit /b 0
) else (
    echo Some tests failed. Check logs for details.
    exit /b 1
)

