@echo off
REM install_silver_tier.bat - Install all Silver Tier dependencies

echo ============================================================
echo Silver Tier - Dependency Installation
echo ============================================================
echo.

echo [1/3] Installing Python dependencies...
pip install -r requirements_silver.txt
if errorlevel 1 (
    echo [ERROR] Failed to install Python dependencies
    pause
    exit /b 1
)
echo [OK] Python dependencies installed
echo.

echo [2/3] Installing Playwright browsers (Chromium)...
echo This may take 5-10 minutes depending on your internet speed...
python -m playwright install chromium
if errorlevel 1 (
    echo [WARNING] Playwright installation may need to be re-run
)
echo [OK] Playwright browsers installed
echo.

echo [3/3] Verifying installation...
python scripts\verify_silver_tier.py
if errorlevel 1 (
    echo [WARNING] Some verification checks failed
    echo Please review the errors above
)
echo.

echo ============================================================
echo Installation Complete!
echo ============================================================
echo.
echo Next steps:
echo   1. Set up Google Cloud credentials for Gmail Watcher
echo      See: GMAIL_WATCHER_SETUP.md
echo.
echo   2. Run verification:
echo      python scripts\verify_silver_tier.py
echo.
echo   3. Start Silver Tier:
echo      python scripts\orchestrator.py AI_Employee_Vault
echo.
echo ============================================================
pause
