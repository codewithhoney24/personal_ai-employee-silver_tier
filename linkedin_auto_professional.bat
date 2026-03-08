@echo off
REM linkedin_auto_professional.bat - FULLY AUTOMATED LinkedIn Poster
REM 
REM Usage: linkedin_auto_professional.bat "your topic"
REM Example: linkedin_auto_professional.bat "business sales"

echo ======================================================================
echo LinkedIn Auto Post - Professional (FULLY AUTOMATED)
echo ======================================================================
echo.
echo Features:
echo   ^✅ Persistent session (login ONCE, use forever)
echo   ^✅ Auto-post (NO approval required)
echo   ^✅ Auto-login detection
echo   ^✅ Gemini AI (gemini-2.0-flash)
echo.
echo FIRST RUN:
echo   1. Manual login (ONE TIME ONLY)
echo   2. Session save ho jayegi
echo   3. Next runs: FULLY AUTO!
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
python scripts\linkedin_auto_professional.py %*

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
