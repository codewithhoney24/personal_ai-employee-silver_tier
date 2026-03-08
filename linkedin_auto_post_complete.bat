@echo off
title LinkedIn Auto Post - Complete
color 0A

cls
echo ======================================================================
echo           LINKEDIN AUTO POST - COMPLETE
echo           Login + AI Post + Preview + Approve
echo ======================================================================
echo.
echo ONE COMMAND MEIN SAB KUCH:
echo.
echo   1. Login (if needed)
echo   2. AI se post likhwao
echo   3. Browser mein preview
echo   4. Approve/Reject
echo   5. Automatically save
echo.
echo ======================================================================
echo.

python scripts/linkedin_auto_post_complete.py %*

pause
