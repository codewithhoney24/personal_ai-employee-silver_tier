@echo off
REM start_orchestrator.bat - AI Employee Task Orchestrator
REM Processes tasks from Needs_Action, Approved folders every 10 seconds

echo ============================================================
echo AI Employee - Orchestrator (Silver Tier)
echo ============================================================
echo.
echo Starting Task Orchestrator...
echo.
echo Configuration:
echo   - Check Interval: 10 seconds
echo   - Vault: AI_Employee_Vault
echo   - Monitors: Needs_Action/, Approved/, Pending_Approval/
echo   - Auto-Updates: Dashboard.md
echo.
echo What it does:
echo   1. Watches Needs_Action/ for new tasks
echo   2. Processes Approved/ actions automatically
echo   3. Manages Pending_Approval/ workflow
echo   4. Moves completed tasks to Done/
echo   5. Logs all activity to Logs/ folder
echo   6. Updates Dashboard.md with recent activity
echo.
echo Workflow:
echo   Inbox → Needs_Action → In_Progress → Pending_Approval → Approved → Done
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

REM Start Orchestrator
echo [STARTING] Orchestrator...
echo.

python scripts\orchestrator.py AI_Employee_Vault 10

if errorlevel 1 (
    echo.
    echo [ERROR] Orchestrator stopped with error!
    echo Please check the error message above.
    pause
)
