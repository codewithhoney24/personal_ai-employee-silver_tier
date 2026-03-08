@echo off
REM linkedin_one_command_post.bat - Ek Command Mein LinkedIn Post!
REM 
REM Usage: linkedin_one_command_post.bat "your post topic"
REM Example: linkedin_one_command_post.bat "business sales"

echo ======================================================================
echo LinkedIn One Command Post
echo ======================================================================
echo.
echo Yeh script ek hi command mein:
echo   1. LinkedIn login karegi (agar needed)
echo   2. Post generate karegi (AI se)
echo   3. Auto-post karegi
echo.
echo ======================================================================

REM Check if topic provided
if "%~1"=="" (
    echo.
    echo [ERROR] Topic provide karo!
    echo.
    echo Usage: linkedin_one_command_post.bat "your post topic"
    echo.
    echo Examples:
    echo   linkedin_one_command_post.bat "business sales"
    echo   linkedin_one_command_post.bat "AI automation"
    echo   linkedin_one_command_post.bat "technology trends"
    echo.
    pause
    exit /b 1
)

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
echo [OK] Starting LinkedIn post...
echo.

REM Run the script
python scripts\linkedin_one_command_post.py %*

if errorlevel 1 (
    echo.
    echo ======================================================================
    echo [ERROR] Post publish nahi ho saka!
    echo ======================================================================
    echo.
    pause
) else (
    echo.
    echo ======================================================================
    echo [SUCCESS] Post published successfully!
    echo ======================================================================
    echo.
    pause
)
