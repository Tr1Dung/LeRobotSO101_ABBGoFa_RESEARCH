@echo off
rem SO101 leader -> GoFa (RobotStudio). Start RobotStudio's EGM program AFTER this prints "Waiting for robot".
rem ENTER = engage/pause, ESC = quit. Edit COM8 / my_leader if they changed.
"%USERPROFILE%\lerobot_env\Scripts\python.exe" "%~dp0leader_to_gofa.py" --leader-port COM8 --leader-id my_leader %*
echo.
pause
