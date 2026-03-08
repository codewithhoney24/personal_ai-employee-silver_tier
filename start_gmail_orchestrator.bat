@echo off
REM start_gmail_orchestrator.bat - Complete Gmail Orchestrator with Email Sending
REM Watches for emails, creates draft responses, sends on approval

echo ============================================================
echo AI Employee - Gmail Orchestrator (Silver Tier)
echo ============================================================
echo.
echo Starting Gmail Orchestrator...
echo.
echo What it does:
echo   1. Watches Needs_Action/ for new email tasks
echo   2. Creates draft responses in Pending_Approval/
echo   3. Sends emails when approved (move to Approved/)
echo   4. Rejects emails when moved to Rejected/
echo   5. Logs all activity to Logs/
echo.
echo Workflow:
echo   Email Received → Needs_Action → Draft Created → Pending_Approval
echo      ↓
echo   Human Reviews → Move to Approved → Email Sent → Done
echo      ↓
echo   Human Rejects → Move to Rejected → Email NOT sent
echo.
echo Configuration:
echo   - Check Interval: 10 seconds
echo   - Vault: AI_Employee_Vault
echo   - Dry Run: Check .env file (DRY_RUN=true/false)
echo.
echo Requirements:
echo   - Gmail API credentials (scripts/credentials.json)
echo   - Gmail token (scripts/token.json)
echo   - Run 'authorize_gmail.bat' first time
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

REM Check if vault exists
if not exist "AI_Employee_Vault" (
    echo [ERROR] AI_Employee_Vault folder not found!
    pause
    exit /b 1
)

REM Check if credentials exist
if not exist "scripts\credentials.json" (
    echo [WARNING] credentials.json not found!
    echo Gmail Orchestrator will run in limited mode.
    echo Run 'authorize_gmail.bat' for full email sending.
    echo.
    timeout /t 3 /nobreak >nul
)

REM Start Gmail Orchestrator
echo [STARTING] Gmail Orchestrator...
echo.

python scripts\gmail_orchestrator.py AI_Employee_Vault 10

if errorlevel 1 (
    echo.
    echo [ERROR] Gmail Orchestrator stopped with error!
    echo Please check the error message above.
    echo.
    echo Common issues:
    echo   1. Missing credentials.json - Run authorize_gmail.bat
    echo   2. Token expired - Delete scripts\token.json and re-authorize
    echo   3. Gmail API not enabled - Check Google Cloud Console
    pause
)
