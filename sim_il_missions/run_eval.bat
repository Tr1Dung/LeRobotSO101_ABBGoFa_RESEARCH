@echo off
setlocal
set "PY=%USERPROFILE%\lerobot_env\Scripts\python.exe"
set "CFG=%~dp0eval_config_gym_hil.json"

echo === Mission 6: Evaluate Trained ACT Policy in MuJoCo ===
"%PY%" -m lerobot.rl.eval_policy --config_path="%CFG%"
pause
