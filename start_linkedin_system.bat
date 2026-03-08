@echo off
title LinkedIn System - Watcher + Orchestrator
color 0B

cls
echo ======================================================================
echo           LINKEDIN SYSTEM - Watcher + Orchestrator
echo           (Like Gmail Watcher + Orchestrator)
echo ======================================================================
echo.
echo Starting services in order:
echo.
echo   1. LinkedIn Watcher (FIRST - monitors notifications)
echo   2. Orchestrator (SECOND - processes action files)
echo   3. Auto Dashboard (THIRD - updates stats)
echo.
echo ======================================================================
echo.
echo IMPORTANT: First time setup:
echo   1. Run: python scripts/linkedin_login_final.py
echo   2. Login to LinkedIn
echo   3. Then run this script
echo.
echo ======================================================================
echo.
pause

echo.
echo Starting LinkedIn System...
echo.

python scripts/start_linkedin_system.py

pause
