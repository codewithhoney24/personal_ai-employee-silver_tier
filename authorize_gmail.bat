@echo off
REM authorize_gmail.bat - First-time Gmail authorization

echo ============================================================
echo Gmail Watcher - First-Time Authorization
echo ============================================================
echo.
echo Starting authorization process...
echo A browser window will open automatically.
echo.
echo Steps:
echo   1. Sign in with your Google account
echo   2. Click "Allow" to grant Gmail access
echo   3. Browser will show "Success" or redirect
echo   4. token.json will be created automatically
echo.
echo ============================================================
echo.

python scripts/gmail_watcher.py AI_Employee_Vault

if errorlevel 1 (
    echo.
    echo [ERROR] Authorization failed or was cancelled
    echo Please try again or check the logs
) else (
    echo.
    echo [SUCCESS] Gmail authorized successfully!
    echo token.json created in scripts folder
)

echo ============================================================
pause
