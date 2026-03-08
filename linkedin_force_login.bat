@echo off
REM linkedin_force_login.bat - Force Login + Auto Post with Approval
REM 
REM Usage: linkedin_force_login.bat

echo ======================================================================
echo LinkedIn Force Login + Auto Post
echo ======================================================================
echo.
echo Yeh script karegi:
echo   1. Topic puuchega
echo   2. AI post generate karegi
echo   3. FRESH browser (no session)
echo   4. LOGIN PAGE force hoga
echo   5. Post box khulega + content type hoga
echo   6. END mein: 1=Approve, 2=Reject (terminal)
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
python scripts\linkedin_force_login.py %*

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
