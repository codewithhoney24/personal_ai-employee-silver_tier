@echo off
REM start_complete_system.bat - Full AI Employee System
REM Starts: Gmail Watcher + Orchestrator + Dashboard Updater + LinkedIn Watcher

echo ============================================================
echo AI Employee - Complete System (Silver Tier)
echo ============================================================
echo.
echo Starting ALL services...
echo.
echo Services:
echo   1. Gmail Watcher      - Checks email every 120 seconds
echo   2. Orchestrator       - Processes tasks every 10 seconds
echo   3. Dashboard Updater  - Updates status every 10 seconds
echo   4. LinkedIn Watcher   - Checks LinkedIn every 300 seconds
echo.
echo Vault: AI_Employee_Vault
echo Dashboard: AI_Employee_Vault\Dashboard.md
echo Logs: AI_Employee_Vault\Logs\
echo ============================================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found! Please install Python 3.8+
    pause
    exit /b 1
)

REM Check if credentials exist
if not exist "scripts\credentials.json" (
    echo [WARNING] credentials.json not found!
    echo Gmail Watcher will run in test mode.
    echo Run 'authorize_gmail.bat' for full Gmail integration.
    echo.
)

echo ============================================================
echo Starting Services...
echo ============================================================
echo.

REM Start Gmail Watcher
echo [1/4] Starting Gmail Watcher...
start "Gmail Watcher" cmd /k "python scripts\gmail_watcher.py AI_Employee_Vault 120"
timeout /t 3 /nobreak >nul

REM Start Orchestrator
echo [2/4] Starting Orchestrator...
start "Orchestrator" cmd /k "python scripts\orchestrator.py AI_Employee_Vault 10"
timeout /t 3 /nobreak >nul

REM Start Dashboard Updater
echo [3/4] Starting Dashboard Updater...
start "Dashboard Updater" cmd /k "python scripts\auto_update_dashboard.py"
timeout /t 3 /nobreak >nul

REM Start LinkedIn Watcher (Optional - Comment out if not needed)
echo [4/4] Starting LinkedIn + Gmail Watcher...
start "LinkedIn Watcher" cmd /k "python scripts\linkedin_notifications_watcher.py"
timeout /t 2 /nobreak >nul

echo.
echo ============================================================
echo [SUCCESS] All services started!
echo ============================================================
echo.
echo Running Windows:
echo   ✓ Gmail Watcher       (Checking email every 2 minutes)
echo   ✓ Orchestrator        (Processing tasks every 10 seconds)
echo   ✓ Dashboard Updater   (Updating every 10 seconds)
echo   ✓ LinkedIn Watcher    (Checking every 5 minutes)
echo.
echo Dashboard Shows:
echo   📧 Gmail Status       (Pending, In Progress, Approval)
echo   💼 LinkedIn Status    (Posts, Last Post, Status)
echo   🎯 Business Metrics   (Revenue from Business_Goals.md)
echo   📊 Quick Stats        (Pending, Completed Today)
echo   📋 Recent Activity    (Live feed from logs)
echo.
echo To check status:
echo   - View Dashboard: AI_Employee_Vault\Dashboard.md
echo   - View Logs: AI_Employee_Vault\Logs\*.json
echo   - Check Action Files: dir AI_Employee_Vault\Needs_Action\*.md
echo.
echo To stop all services:
echo   - Close the 4 command windows OR
echo   - Run: taskkill /F /IM python.exe
echo.
echo ============================================================
echo.
echo Opening Dashboard in 5 seconds...
timeout /t 5 /nobreak >nul

REM Open Dashboard in default editor
if exist "AI_Employee_Vault\Dashboard.md" (
    start "" "AI_Employee_Vault\Dashboard.md"
)

echo.
echo Press any key to exit this window...
pause >nul
