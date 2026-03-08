@echo off
chcp 65001 >nul
echo ======================================================================
echo    LINKEDIN NOTIFICATIONS WATCHER
echo ======================================================================
echo.
echo Starting watcher...
echo.
python scripts\linkedin_notifications_watcher.py
pause
