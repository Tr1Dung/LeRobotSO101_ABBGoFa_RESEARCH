@echo off
rem SO101 leader -> MuJoCo only (khong can RobotStudio).
rem ENTER = engage/pause, ESC = quit.
"%USERPROFILE%\lerobot_env\Scripts\python.exe" "%~dp0..\src\main.py" --leader-port COM9 --leader-id my_leader --signs=-1,1,1,1,1,1 --mujoco "D:\Adv Robotics\ros_industrial_abb_crb15000\abb_crb15000_support\gofa_coact.xml" --mujoco-only %*
echo.
pause
