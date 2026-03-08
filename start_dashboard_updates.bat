@echo off
REM start_dashboard_updates.bat - Continuous Dashboard Auto-Update
REM Updates Gmail Status + LinkedIn Status + Business Metrics every 10 seconds

echo ============================================================
echo AI Employee - Dashboard Auto-Updater
echo ============================================================
echo.
echo Starting continuous dashboard updates...
echo.
echo Updates every 10 seconds:
echo   ✓ Gmail Status (Pending, In Progress, Auto-Replied)
echo   ✓ LinkedIn Status (Posts, Last Post, Status)
echo   ✓ Business Metrics (Revenue, Tasks, Response Time)
echo   ✓ Quick Stats (Pending, Completed Today)
echo   ✓ Recent Activity Log
echo.
echo Vault: AI_Employee_Vault
echo Dashboard: AI_Employee_Vault\Dashboard.md
echo ============================================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found! Please install Python 3.8+
    pause
    exit /b 1
)

REM Check if vault exists
if not exist "AI_Employee_Vault" (
    echo [ERROR] AI_Employee_Vault folder not found!
    pause
    exit /b 1
)

echo [STARTING] Dashboard Auto-Updater...
echo.

REM Start the dashboard updater
python scripts/auto_update_dashboard.py

if errorlevel 1 (
    echo.
    echo [ERROR] Dashboard updater stopped with error!
    echo Please check the error message above.
    pause
)
