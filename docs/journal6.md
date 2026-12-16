# Journal 6: Session 6, Wed 16 Dec 2026

Project: SO101 leader arm teleoperating an ABB GoFa (architecture in B.MasterManual.md, plan in A.ResearchPlan.md).
Type of session: simulation & imitation learning (`gym-hil` MuJoCo environment, Dareu H106 Pro Bluetooth setup, batch launchers).

## Session recap
Set up and verified the Hugging Face LeRobot `il_sim` pipeline (`gym-hil` + MuJoCo Franka Panda pick-cube environment) on Windows (`C:\Users\Nate Ven\lerobot_env`) using a Dareu H106 Pro gamepad over Bluetooth, and organized all mission configs and `.bat` launchers under `sim_il_missions/`.

## Goal for the day
1. Analyze the LeRobot `il_sim` workflow and install the required simulation/dataset packages in `lerobot_env`.
2. Connect and verify the Dareu H106 Pro controller over Bluetooth on Windows.
3. Build convenient `.bat` launchers and JSON configs for practicing, recording, visualizing, training (ACT), uploading, and evaluating in MuJoCo.

## Done
- **Environment & Dependencies (`lerobot_env`, Python 3.12.13, `lerobot 0.7.0`):**
  - Installed `gym-hil==0.1.14` (`mujoco==3.8.1`, `pygame==2.6.1`, `hidapi==0.16.0`, `imageio-ffmpeg`) and `lerobot[dataset]` (`datasets==5.2.0`, `pyarrow`, `torchcodec`, `av`, `pandas`).
  - Noted that `lerobot[hilserl]`'s `placo`/`cmeel-qhull` dependency fails to build from source on Windows; installing `gym-hil` + `lerobot[dataset]` directly avoids the build failure while supporting the full `il_sim` workflow.
  - Verified `main.py --selftest` still passes all 9/9 checks.
- **Mission Folder & Batch Launchers (`sim_il_missions/`):**
  - Created `sim_il_missions/check_controller.bat` to verify gamepad connection before every practice/record launch.
  - Created `sim_il_missions/run_practice.bat` + `env_config_practice.json` (`"mode": null`, `"device": "cpu"`, `SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS=1`) for untimed practice without saving data to disk.
  - Created `sim_il_missions/run_record.bat` + `env_config_record.json` (`"mode": "record"`, `30` episodes, `"push_to_hub": false`).
  - Created `sim_il_missions/run_visualize.bat`, `run_train_act.bat`, `run_upload_hub.bat`, `run_eval.bat`, and `eval_config_gym_hil.json` (adapted to `lerobot 0.7.0` schema).
- **Windows Controller Troubleshooting (`Xbox One S Controller` over Bluetooth):**
  - Identified that `lerobot 0.7.0` `HILSerlRobotEnvConfig` does not accept `"type": "gym_manipulator"` inside `"env"` (unlike the `main` branch docs).
  - Identified and resolved three Windows/Bluetooth issues in `lerobot_env`'s `gym_hil`:
    1. Added `SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS=1` so `pygame` receives controller events while the MuJoCo GLFW window has focus.
    2. Added `pygame.event.pump()` and moved the `RB` check outside `for event in pygame.event.get()`, plus mapped analog `LT`/`RT` triggers (axes `4`/`5`) in `intervention_utils.py` and added `"Xbox One S Controller"` to `controller_config.json` with friendly Xbox button labels.
    3. Registered `gym_hil/PandaPickCubeGamepadPractice-v0` with `max_episode_steps=None` so practice sessions do not reset every 10 seconds on a timer (only resetting on `success`, `exceeded_bounds`, or `Y`/`A`/`X`).

## Open items
- Complete 30 clean demonstration episodes via `sim_il_missions/run_record.bat`.
- Train the ACT policy (either on Google Colab or locally after installing CUDA PyTorch for the RTX A1000 4 GB GPU).
- Evaluate the trained ACT checkpoint via `sim_il_missions/run_eval.bat`.
- Return to GoFa teleop: wire SCHUNK Co-act EGP-C 64 gripper I/O and add optional absolute-pose sync on reconnect in `Software_codes_n_firmware/src/`.
