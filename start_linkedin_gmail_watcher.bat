@echo off
REM start_linkedin_gmail_watcher.bat - LinkedIn + Gmail Status Updater
REM Updates Dashboard every 5 minutes with LinkedIn notifications + Gmail status

echo ============================================================
echo AI Employee - LinkedIn + Gmail Watcher
echo ============================================================
echo.
echo Updating Dashboard every 5 minutes with:
echo   ^> LinkedIn Notifications (Count, Recent activity)
echo   ^> Gmail Status (Pending, In Progress, Approval, Completed)
echo.
echo Dashboard: AI_Employee_Vault\Dashboard.md
echo Logs: AI_Employee_Vault\Logs\
echo.
echo Press Ctrl+C to stop
echo ============================================================
echo.

python scripts\linkedin_notifications_watcher.py

if errorlevel 1 (
    echo.
    echo [ERROR] Watcher stopped!
    pause
)
