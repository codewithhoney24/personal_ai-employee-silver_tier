@echo off
REM start_all_services.bat - Complete AI Employee System
REM Starts: Gmail Watcher + Dashboard Updater + Orchestrator

echo ============================================================
echo AI Employee - Complete System Starter (Silver Tier)
echo ============================================================
echo.
echo Starting all services...
echo.
echo Services:
echo   1. Gmail Watcher - Checks email every 120 seconds
echo   2. Dashboard Updater - Updates status every 10 seconds
echo      ✓ Gmail Status (Pending, Approval, Auto-Replied)
echo      ✓ LinkedIn Status (Posts, Last Post, Status)  
echo      ✓ Business Metrics (Revenue, Tasks, Response Time)
echo   3. Orchestrator - Processes tasks every 10 seconds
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

REM Check if credentials exist
if not exist "scripts\credentials.json" (
    echo [WARNING] credentials.json not found!
    echo Gmail Watcher will run in test mode.
    echo Run 'authorize_gmail.bat' for full Gmail integration.
    echo.
)

REM Start Gmail Watcher
echo [1/3] Starting Gmail Watcher...
start "Gmail Watcher" cmd /k "python scripts/gmail_watcher.py AI_Employee_Vault 120"
timeout /t 3 /nobreak >nul

REM Start Dashboard Updater
echo [2/3] Starting Dashboard Updater...
start "Dashboard Updater" cmd /k "python scripts/auto_update_dashboard.py"
timeout /t 3 /nobreak >nul

REM Start Orchestrator
echo [3/3] Starting Orchestrator...
start "Orchestrator" cmd /k "python scripts/orchestrator.py AI_Employee_Vault 10"
timeout /t 2 /nobreak >nul

echo.
echo ============================================================
echo [SUCCESS] All services started!
echo ============================================================
echo.
echo Running Windows:
echo   - Gmail Watcher (Checking email every 2 minutes)
echo   - Dashboard Updater (Updating every 10 seconds)
echo   - Orchestrator (Processing tasks)
echo.
echo Dashboard Updates:
echo   ✓ Gmail Status (Pending, In Progress, Approval, Auto-Replied)
echo   ✓ LinkedIn Status (Posts Today, Last Post, Status)
echo   ✓ Business Metrics (Revenue, Tasks/Week, Response Time)
echo   ✓ Quick Stats (Pending, Completed Today)
echo   ✓ Recent Activity (Live feed from logs)
echo.
echo To check status:
echo   - View Dashboard: AI_Employee_Vault\Dashboard.md
echo   - View Logs: AI_Employee_Vault\Logs\*.json
echo   - Check Action Files: dir AI_Employee_Vault\Needs_Action\*.md
echo.
echo To stop all services:
echo   - Close the 3 command windows OR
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

pause
