@echo off
echo Installing LeRobot into %USERPROFILE%\lerobot_env - this takes several minutes. Do not close this window.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup_lerobot.ps1"
echo.
echo Finished. Tell Claude "done". (Log: setup_lerobot_log.txt)
pause
