@echo off
REM linkedin_auto_notifications.bat - LinkedIn Notifications Auto Watcher
REM Silver Tier Feature - Background mein chalta rahega

echo.
echo ======================================================================
echo       🔔 LINKEDIN NOTIFICATIONS - AUTO WATCHER
echo       Background mein notifications check karega
echo ======================================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found! Install Python first.
    pause
    exit /b 1
)

REM Run the notification watcher in continuous mode
echo 🔄 Starting continuous monitoring...
echo    Check interval: 5 minutes (300 seconds)
echo    Press Ctrl+C to stop
echo.

python scripts\linkedin_auto_complete.py --watch 300

pause
