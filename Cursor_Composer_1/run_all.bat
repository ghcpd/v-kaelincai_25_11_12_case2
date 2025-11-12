@echo off
REM Master script to run both projects and generate comparison report (Windows)

echo =========================================
echo Running Complete Experiment
echo =========================================

set START_TIME=%TIME%
echo Start Time: %DATE% %TIME%

REM Create shared results directory
if not exist results mkdir results
if not exist project_a\results mkdir project_a\results
if not exist project_b\results mkdir project_b\results

REM Start Project A server in background
echo.
echo Starting Project A server on port 3000...
cd project_a
start /B python app.py > ..\results\server_a.log 2>&1
cd ..
timeout /t 3 /nobreak >nul

REM Check if server started (basic check)
echo Project A server started (check results\server_a.log if issues occur)

REM Run Project A tests
echo.
echo Running Project A tests...
cd project_a
call run_tests.bat
cd ..

REM Start Project B server in background
echo.
echo Starting Project B server on port 3001...
cd project_b
start /B python app.py > ..\results\server_b.log 2>&1
cd ..
timeout /t 3 /nobreak >nul

REM Check if server started
echo Project B server started (check results\server_b.log if issues occur)

REM Run Project B tests
echo.
echo Running Project B tests...
cd project_b
call run_tests.bat
cd ..

REM Stop servers (kill Python processes on ports - manual cleanup may be needed)
echo.
echo Stopping servers...
REM Note: On Windows, you may need to manually stop servers using Task Manager
REM or: netstat -ano | findstr :3000 and taskkill /PID <PID> /F

REM Generate comparison report
echo.
echo Generating comparison report...
python generate_report.py

set END_TIME=%TIME%
echo.
echo =========================================
echo Experiment Complete
echo =========================================
echo Start Time: %START_TIME%
echo End Time: %END_TIME%
echo.
echo Results available in:
echo   - results\compare_report.md
echo   - project_a\results\
echo   - project_b\results\

pause

