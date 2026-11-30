@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0check_setup.ps1"
echo Done. See setup_report.txt in this folder.
timeout /t 3 >nul
