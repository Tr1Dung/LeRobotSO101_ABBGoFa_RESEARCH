@echo off
setlocal
set "TRAIN=%USERPROFILE%\lerobot_env\Scripts\lerobot-train.exe"
set "OUT=%~dp0outputs\train\il_sim_test"

echo === Mission 4: Train ACT Policy on local/il_gym ===
echo Note: policy.device is set to cpu (change to cuda if you install CUDA PyTorch, or train on Google Colab).
"%TRAIN%" ^
  --dataset.repo_id=local/il_gym ^
  --policy.type=act ^
  --output_dir="%OUT%" ^
  --job_name=il_sim_test ^
  --policy.device=cpu ^
  --wandb.enable=false
pause
