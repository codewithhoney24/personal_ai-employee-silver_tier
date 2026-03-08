@echo off
REM update_status.bat - Continuous Gmail + LinkedIn Status Update
REM Updates every 10 seconds - Runs indefinitely

echo ============================================================
echo AI Employee - Status Updater
echo ============================================================
echo.
echo Updating every 10 seconds:
echo   ^> Gmail Status (Pending, In Progress, Approval, Auto-Replied)
echo   ^> LinkedIn Status (Posts Today, Last Post, Status)
echo   ^> Business Metrics (from Business_Goals.md)
echo.
echo Press Ctrl+C to stop
echo ============================================================
echo.

:loop
python -c "from scripts.auto_update_dashboard import AutoDashboardUpdater; u = AutoDashboardUpdater('AI_Employee_Vault'); u.update_dashboard()"
timeout /t 10 /nobreak >nul
goto loop
