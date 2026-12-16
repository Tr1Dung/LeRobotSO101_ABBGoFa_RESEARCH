@echo off
setlocal
call "%~dp0check_controller.bat"
if errorlevel 1 (
    pause
    exit /b 1
)

set "SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS=1"
set "PY=%USERPROFILE%\lerobot_env\Scripts\python.exe"
set "CFG=%~dp0env_config_record.json"
set "DS=%USERPROFILE%\.cache\huggingface\lerobot\local\il_gym"

if exist "%DS%" (
    echo Removing previous local dataset at "%DS%" ...
    rmdir /s /q "%DS%"
)

echo === Record Mode (30 episodes) ===
echo Hold RB to move. Y = success, A = failure, X = rerecord, B = exit.
"%PY%" -m lerobot.rl.gym_manipulator --config_path "%CFG%"
pause
