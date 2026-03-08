@echo off
title LinkedIn Direct Post
color 0A

cls
echo ======================================================================
echo           LINKEDIN DIRECT POST - ONE COMMAND
echo ======================================================================
echo.
echo USAGE:
echo   linkedin_post_direct.bat "your topic"
echo.
echo EXAMPLE:
echo   linkedin_post_direct.bat "AI trends"
echo.
echo ======================================================================
echo.

if "%~1"=="" (
    echo ERROR: Topic zaroori hai!
    echo.
    echo Example:
    echo   linkedin_post_direct.bat "AI trends"
    echo.
    pause
    exit /b 1
)

python scripts/linkedin_post_direct.py %*

pause
