@echo off
REM linkedin_auto_post.bat - Post + Approve/Reject + Auto Post
REM 
REM Usage: linkedin_auto_post.bat "your post topic"
REM Example: linkedin_auto_post.bat "business sales"

echo ======================================================================
echo LinkedIn Auto Post + Approve/Reject
echo ======================================================================
echo.
echo Yeh script karegi:
echo   1. Post generate karegi (AI se)
echo   2. Post content dikhega
echo   3. Option select karo: 1=Approve, 2=Reject
echo   4. If Approve: Auto-login + Auto-post to LinkedIn
echo.
echo ======================================================================

REM Check if topic provided
if "%~1"=="" (
    echo.
    echo [ERROR] Topic provide karo!
    echo.
    echo Usage: linkedin_auto_post.bat "your post topic"
    echo.
    echo Examples:
    echo   linkedin_auto_post.bat "business sales"
    echo   linkedin_auto_post.bat "AI automation"
    echo   linkedin_auto_post.bat "technology trends"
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
echo [OK] Starting LinkedIn auto post...
echo.

REM Run the script
python scripts\linkedin_auto_post.py %*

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
