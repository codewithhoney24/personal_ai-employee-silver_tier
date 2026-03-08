@echo off
title LinkedIn Auto Post
color 0A

cls
echo ======================================================================
echo           LINKEDIN AUTO POST - SIMPLE
echo ======================================================================
echo.
echo FLOW:
echo   1. Topic do
echo   2. Login page (FORCE - har baar)
echo   3. Login karo
echo   4. Feed load
echo   5. Post type auto
echo.
echo USAGE:
echo   linkedin_post_auto.bat "your topic"
echo.
echo EXAMPLE:
echo   linkedin_post_auto.bat "AI trends"
echo.
echo ======================================================================
echo.

if "%~1"=="" (
    echo ERROR: Topic zaroori hai!
    echo.
    echo Example:
    echo   linkedin_post_auto.bat "AI trends"
    echo.
    pause
    exit /b 1
)

python scripts/linkedin_post_auto.py %*

pause
