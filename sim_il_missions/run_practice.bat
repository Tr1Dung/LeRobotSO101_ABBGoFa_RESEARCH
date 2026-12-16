@echo off
setlocal
call "%~dp0check_controller.bat"
if errorlevel 1 (
    pause
    exit /b 1
)

set "SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS=1"
set "PY=%USERPROFILE%\lerobot_env\Scripts\python.exe"
set "CFG=%~dp0env_config_practice.json"

echo === Practice Mode (no recording) ===
echo Hold RB to move the robot. Press B (or close window) to exit.
"%PY%" -m lerobot.rl.gym_manipulator --config_path "%CFG%"
pause
