@echo off
set "PY=%USERPROFILE%\lerobot_env\Scripts\python.exe"
set "SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS=1"

"%PY%" -c "import pygame, sys; pygame.init(); pygame.joystick.init(); n=pygame.joystick.get_count(); print('[OK] Controller detected:', pygame.joystick.Joystick(0).get_name()) if n>0 else print('[ERROR] No controller detected! Pair Dareu H106 Pro via Bluetooth or plug in USB-C.'); sys.exit(0 if n>0 else 1)"
exit /b %ERRORLEVEL%
