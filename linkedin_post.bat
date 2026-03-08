@echo off
echo.
echo ============================================================
echo           LINKEDIN AUTO POST
echo ============================================================
echo.
echo Usage:
echo   linkedin_post.bat "your topic"     - Create and post
echo   linkedin_post.bat --logout         - Clear session (re-login)
echo.

if "%~1"=="" (
    echo ERROR: Topic required!
    echo Example: linkedin_post.bat "business sales"
    echo.
    exit /b 1
)

if "%~1"=="--logout" (
    echo Clearing LinkedIn session...
    rmdir /s /q "scripts\linkedin_session" 2>nul
    echo Done! Next run will show login page.
    echo.
    exit /b 0
)

echo Closing Chrome...
taskkill /F /IM chrome.exe 2>nul
timeout /t 1 /nobreak >nul
echo.
echo Starting LinkedIn post...
python scripts\linkedin_auto_final.py %*
