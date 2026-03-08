@echo off
REM start_gmail_watcher.bat - Complete Gmail Monitoring System
REM Monitors Gmail every 120 seconds and creates action files

echo ============================================================
echo AI Employee - Gmail Watcher (Silver Tier)
echo ============================================================
echo.
echo Starting Gmail Watcher...
echo.
echo Configuration:
echo   - Check Interval: 120 seconds (2 minutes)
echo   - Vault: AI_Employee_Vault
echo   - Action Folder: Needs_Action/
echo   - Credentials: scripts/credentials.json
echo   - Token: scripts/token.json
echo.
echo What it does:
echo   1. Checks Gmail for unread emails every 2 minutes
echo   2. Creates action files in Needs_Action/ folder
echo   3. Logs all activity to Logs/ folder
echo   4. Updates Dashboard.md automatically
echo.
echo Requirements:
echo   - Google API credentials (credentials.json)
echo   - First-time authorization required
echo.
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
    echo Please run 'authorize_gmail.bat' first OR
    echo download credentials.json from Google Cloud Console.
    echo.
    echo Starting in test mode anyway...
    echo.
    timeout /t 3 /nobreak >nul
)

REM Start Gmail Watcher
echo [STARTING] Gmail Watcher...
echo.

python scripts\gmail_watcher.py AI_Employee_Vault 120

if errorlevel 1 (
    echo.
    echo [ERROR] Gmail Watcher stopped with error!
    echo Please check the error message above.
    echo.
    echo Common issues:
    echo   1. Missing credentials.json - Run authorize_gmail.bat
    echo   2. Token expired - Delete scripts\token.json and re-authorize
    echo   3. Gmail API not enabled - Check Google Cloud Console
    pause
)
