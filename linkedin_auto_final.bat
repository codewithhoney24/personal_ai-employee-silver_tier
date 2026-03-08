@echo off
REM linkedin_auto_final.bat - LinkedIn Auto Post with Approval
REM 
REM Usage: linkedin_auto_final.bat "your topic"
REM Example: linkedin_auto_final.bat "business sales"

echo ======================================================================
echo LinkedIn Auto Post - Final Version
echo ======================================================================
echo.
echo Features:
echo   ^✅ Force login page (hamesha khulega)
echo   ^✅ Terminal mein approval/rejection (1/2 option)
echo   ^✅ Auto-post after approval
echo   ^✅ Persistent session (login ONCE)
echo.
echo Flow:
echo   1. Topic puuchega
echo   2. AI post generate
echo   3. LOGIN PAGE force hoga
echo   4. Email/Password enter karo
echo   5. Post type hoga
echo   6. TERMINAL mein: 1=Approve, 2=Reject
echo   7. Auto-post after approval
echo.
echo ======================================================================

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found!
    pause
    exit /b 1
)

REM Check Playwright
python -c "from playwright.sync_api import sync_playwright" >nul 2>&1
if errorlevel 1 (
    echo [WARNING] Playwright not installed!
    echo Installing...
    pip install playwright
    playwright install chromium
    echo.
)

echo.
echo [OK] Starting LinkedIn auto post...
echo.

REM Run the script
python scripts\linkedin_auto_final.py %*

if errorlevel 1 (
    echo.
    echo ======================================================================
    echo [ERROR] Operation failed!
    echo ======================================================================
    echo.
    pause
) else (
    echo.
    echo ======================================================================
    echo [SUCCESS] Operation completed!
    echo ======================================================================
    echo.
    pause
)
