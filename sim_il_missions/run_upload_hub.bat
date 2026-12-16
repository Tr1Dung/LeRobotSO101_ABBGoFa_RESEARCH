@echo off
setlocal
set "HF=%USERPROFILE%\lerobot_env\Scripts\hf.exe"
set "CKPT=%~dp0outputs\train\il_sim_test\checkpoints\last\pretrained_model"

echo === Mission 5: Upload Trained Checkpoint to Hugging Face Hub ===
set /p HF_USER=Enter your Hugging Face username: 
if "%HF_USER%"=="" (
    echo Username cannot be empty.
    pause
    exit /b 1
)
"%HF%" upload %HF_USER%/il_sim_test "%CKPT%"
pause
