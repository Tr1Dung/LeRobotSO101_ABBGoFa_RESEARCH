@echo off
rem Interactive: follow the on-screen prompts (press Enter, move each joint through its full range).
rem Port COM8 = the leader as found on 30 Nov. If the COM number changed, edit it here.
"%USERPROFILE%\lerobot_env\Scripts\lerobot-calibrate.exe" --teleop.type=so101_leader --teleop.port=COM8 --teleop.id=my_leader
echo.
pause
