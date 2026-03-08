@echo off
chcp 65001 >nul
echo ======================================================================
echo    LINKEDIN NOTIFICATIONS WATCHER - LIVE
echo ======================================================================
echo.
echo Starting watcher...
echo.
echo Press Ctrl+C to stop
echo.
python scripts\linkedin_notifications_watcher.py
pause
