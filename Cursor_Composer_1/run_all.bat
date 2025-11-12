@echo off
REM Master script for Windows to run both Project A and Project B tests

echo ==========================================
echo Shopping Cart UX Improvement Evaluation
echo ==========================================
echo.

REM Create results directory
if not exist results mkdir results

REM Run Project A tests
echo ==========================================
echo Running Project A (Pre-Improvement)
echo ==========================================
cd Project_A_PreImprove_Cart
call run_tests.bat
cd ..

REM Copy Project A results
if exist Project_A_PreImprove_Cart\results\results_pre.json (
    copy Project_A_PreImprove_Cart\results\results_pre.json results\
)
if exist Project_A_PreImprove_Cart\screenshots (
    xcopy /Y Project_A_PreImprove_Cart\screenshots\*.png results\ 2>nul
)

echo.
echo ==========================================
echo Running Project B (Post-Improvement)
echo ==========================================
cd Project_B_PostImprove_Cart
call run_tests.bat
cd ..

REM Copy Project B results
if exist Project_B_PostImprove_Cart\results\results_post.json (
    copy Project_B_PostImprove_Cart\results\results_post.json results\
)
if exist Project_B_PostImprove_Cart\screenshots (
    xcopy /Y Project_B_PostImprove_Cart\screenshots\*.png results\ 2>nul
)

REM Generate comparison report
echo.
echo ==========================================
echo Generating Comparison Report
echo ==========================================
python generate_compare_report.py

echo.
echo ==========================================
echo Evaluation Complete!
echo ==========================================
echo.
echo Results saved to: results\
echo   - results_pre.json: Project A test results
echo   - results_post.json: Project B test results
echo   - compare_report.md: Comparison report with screenshots
echo.
pause

