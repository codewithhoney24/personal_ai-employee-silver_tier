@echo off
REM LinkedIn Auto-Commenter - Silver Tier
REM Finds relevant posts and posts AI-generated comments

echo.
echo ================================================================
echo    LINKEDIN AUTO-COMMENT SYSTEM
echo    Silver Tier | v1.0
echo ================================================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found! Install Python 3.8+
    pause
    exit /b 1
)

REM Check dependencies
echo Checking dependencies...
python -c "import playwright" >nul 2>&1
if errorlevel 1 (
    echo Installing Playwright...
    pip install playwright
    playwright install chromium
)

python -c "import google.genai" >nul 2>&1
if errorlevel 1 (
    echo Installing Google GenAI...
    pip install google-genai
)

python -c "import dotenv" >nul 2>&1
if errorlevel 1 (
    echo Installing python-dotenv...
    pip install python-dotenv
)

echo.
echo Starting LinkedIn Auto-Commenter...
echo.

REM Run script
python scripts/linkedin_auto_commenter.py %*

echo.
echo ================================================================
echo    Done!
echo ================================================================
echo.
pause
