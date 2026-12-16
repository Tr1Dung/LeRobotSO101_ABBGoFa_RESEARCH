@echo off
setlocal
set "VIZ=%USERPROFILE%\lerobot_env\Scripts\lerobot-dataset-viz.exe"

echo === Mission 3: Visualize Local Dataset (local/il_gym, Episode 0) ===
"%VIZ%" --repo-id local/il_gym --episode-index 0
pause
