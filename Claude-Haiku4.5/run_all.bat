@echo off
REM Master Test Runner - Runs both Project A and Project B tests (Windows)
REM Aggregates results and generates comparison report

setlocal enabledelayedexpansion

set WORKSPACE_DIR=%~dp0
set PROJECT_A_DIR=%WORKSPACE_DIR%Project_A_PreImprove_Cart
set PROJECT_B_DIR=%WORKSPACE_DIR%Project_B_PostImprove_Cart
set SHARED_DIR=%WORKSPACE_DIR%shared_artifacts
set RESULTS_DIR=%SHARED_DIR%\results

REM Create results directory
if not exist "%RESULTS_DIR%" mkdir "%RESULTS_DIR%"

echo ========================================
echo Master Test Suite - Cart UX Improvement
echo ========================================
echo.
echo Workspace: %WORKSPACE_DIR%
echo.

REM Run Project A tests
echo Running Project A tests (Pre-Improvement)...
echo ===========================================
cd /d "%PROJECT_A_DIR%"
call run_tests.bat

REM Run Project B tests
echo.
echo Running Project B tests (Post-Improvement)...
echo ==============================================
cd /d "%PROJECT_B_DIR%"
call run_tests.bat

REM Copy results to shared results directory
echo.
echo Aggregating results...
if exist "%PROJECT_A_DIR%\results\results_pre.json" (
    copy "%PROJECT_A_DIR%\results\results_pre.json" "%RESULTS_DIR%\results_pre.json"
)
if exist "%PROJECT_B_DIR%\results\results_post.json" (
    copy "%PROJECT_B_DIR%\results\results_post.json" "%RESULTS_DIR%\results_post.json"
)
if exist "%PROJECT_A_DIR%\logs\test_results.log" (
    copy "%PROJECT_A_DIR%\logs\test_results.log" "%RESULTS_DIR%\log_pre.txt"
)
if exist "%PROJECT_B_DIR%\logs\test_results.log" (
    copy "%PROJECT_B_DIR%\logs\test_results.log" "%RESULTS_DIR%\log_post.txt"
)

REM Copy screenshots
if not exist "%RESULTS_DIR%\screenshots" mkdir "%RESULTS_DIR%\screenshots"
xcopy "%PROJECT_A_DIR%\screenshots\*.png" "%RESULTS_DIR%\screenshots\" /Y /Q >nul 2>&1 || echo No pre-improvement screenshots
xcopy "%PROJECT_B_DIR%\screenshots\*.png" "%RESULTS_DIR%\screenshots\" /Y /Q >nul 2>&1 || echo No post-improvement screenshots

REM Generate comparison report
echo Generating comparison report...
cd /d "%WORKSPACE_DIR%"
python "%SHARED_DIR%\generate_report.py" "%WORKSPACE_DIR%" || echo Report generation completed with issues

echo.
echo ========================================
echo Test Suite Complete
echo ========================================
echo.
echo Results location: %RESULTS_DIR%
echo.
echo Files generated:
echo   - results_pre.json (Project A test results)
echo   - results_post.json (Project B test results)
echo   - log_pre.txt (Project A execution log)
echo   - log_post.txt (Project B execution log)
echo   - compare_report.md (Comparison report)
echo   - screenshots (Before and after screenshots)
echo.

pause
