@echo off
title LinkedIn Silver Tier - Orchestrator
echo.
echo ======================================================================
echo           LINKEDIN SILVER TIER - COMPLETE SYSTEM
echo           Employee.md Compliant - Silver Tier
echo ======================================================================
echo.
echo Starting Orchestrator...
echo.

cd /d "%~dp0"
python linkedin_orchestrator.py

pause
