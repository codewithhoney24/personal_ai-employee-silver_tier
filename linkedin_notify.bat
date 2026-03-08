@echo off
REM LinkedIn Notification Processor - Easy Batch File
REM Just double-click this file!

echo ============================================================
echo LINKEDIN NOTIFICATION PROCESSOR
echo ============================================================
echo.
echo Step 1: LinkedIn open karein
echo.
start https://www.linkedin.com/notifications/
echo.
echo LinkedIn open ho gaya!
echo.
echo Step 2: Notification copy karein
echo.
echo 1. LinkedIn par koi notification dhundein
echo 2. Text copy karein (Ctrl+C)
echo 3. Is window mein paste karein (Ctrl+V)
echo.
echo Notification paste karein:
set /p TEXT=

if "%TEXT%"=="" (
    echo.
    echo Kuch paste nahi kiya!
    pause
    exit /b
)

echo.
echo Processing...
python scripts/linkedin_notify_auto.py "%TEXT%"

echo.
echo ============================================================
echo COMPLETE!
echo ============================================================
echo.
pause
