@echo off
REM start_gmail_system.bat - Gmail Watcher + Dashboard Auto-Update System
REM Silver Tier - Complete Email Monitoring System

echo ============================================================
echo AI Employee - Gmail System Starter
echo ============================================================
echo.
echo Starting components:
echo   1. Gmail Watcher (Checks email every 120 seconds)
echo   2. Dashboard Auto-Updater (Updates every 10 seconds)
echo   3. Orchestrator (Processes tasks)
echo.
echo Vault: AI_Employee_Vault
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
    echo.
    echo First-time setup required:
    echo   1. Run: authorize_gmail.bat
    echo   2. Or download credentials.json from Google Cloud Console
    echo.
    echo Starting in test mode anyway...
    echo.
)

REM Start Gmail Watcher in background
echo [1/3] Starting Gmail Watcher...
start "Gmail Watcher" cmd /k "python scripts/gmail_watcher.py AI_Employee_Vault 120"
timeout /t 3 /nobreak >nul

REM Start Dashboard Updater in background
echo [2/3] Starting Dashboard Auto-Updater...
start "Dashboard Updater" cmd /k "python scripts/auto_update_dashboard.py"
timeout /t 3 /nobreak >nul

REM Start Orchestrator in background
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
echo To check status:
echo   - View Dashboard: type AI_Employee_Vault\Dashboard.md
echo   - View Logs: type AI_Employee_Vault\Logs\*.json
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
