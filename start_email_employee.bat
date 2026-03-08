@echo off
REM start_email_employee.bat - Complete Email Automation (All-in-One)
REM Single script: Gmail Watcher + Orchestrator + Email Sending + Approval

echo ============================================================
echo AI Employee - Email Employee (Complete System)
echo ============================================================
echo.
echo Starting Email Employee...
echo.
echo ONE SCRIPT - Complete Email Automation:
echo   1. Gmail Watcher - Checks email every 2 minutes
echo   2. Auto Action Files - Creates in Needs_Action/
echo   3. Auto Draft - Creates in Pending_Approval/
echo   4. Strict HITL - Waits for human approval
echo   5. Auto Send - When moved to Approved/
echo   6. Auto Archive - When moved to Rejected/
echo   7. Complete Logging - All actions logged
echo.
echo Configuration:
echo   - Check Interval: 120 seconds (2 minutes)
echo   - Vault: AI_Employee_Vault
echo   - Dry Run: Check .env file (DRY_RUN=true/false)
echo.
echo Workflow:
echo   Gmail → Needs_Action → In_Progress → Pending_Approval
echo                           ↓
echo              ┌────────────┴────────────┐
echo              ↓                         ↓
echo        Approved/ → SEND ✅      Rejected/ → NO ❌
echo              ↓                         ↓
echo           Done/                    Archived
echo.
echo Requirements:
echo   - Gmail API credentials (scripts/credentials.json)
echo   - Gmail token (scripts/token.json)
echo   - First time: Run 'authorize_gmail.bat'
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
    echo Email Employee will run in limited mode.
    echo Run 'authorize_gmail.bat' for full Gmail integration.
    echo.
    timeout /t 3 /nobreak >nul
)

REM Start Email Employee
echo [STARTING] Email Employee...
echo.

python scripts\email_employee.py AI_Employee_Vault 120

if errorlevel 1 (
    echo.
    echo [ERROR] Email Employee stopped with error!
    echo Please check the error message above.
    echo.
    echo Common issues:
    echo   1. Missing credentials.json - Run authorize_gmail.bat
    echo   2. Token expired - Delete scripts\token.json and re-authorize
    echo   3. Gmail API not enabled - Check Google Cloud Console
    pause
)
