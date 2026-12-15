# Journal 5: Session 5, Wed 3 Dec - Tue 15 Dec 2026

Project: SO101 leader arm teleoperating an ABB GoFa (architecture in B.MasterManual.md, plan in A.ResearchPlan.md).
Type of session: software (MuJoCo standalone & parallel digital twin integration, COM9 configuration, stability fix).

## Session recap
Integrated MuJoCo (`gofa_coact.xml`) into the refactored `Software_codes_n_firmware/src/` architecture so the SO101 leader (`COM9`) can drive:
1. ABB RobotStudio alone (`tools/run_leader.bat`),
2. MuJoCo alone (`tools/run_mujoco_only.bat`, `--mujoco-only`), and
3. RobotStudio + MuJoCo in parallel (`tools/run_twin.bat`, `--mujoco`).

Diagnosed and resolved severe MuJoCo jitter caused by `QACC` numerical instability at DOF 3 (`joint_4`) when stepping `gofa_coact.xml` with `mj_step`.

## Goal for the day
1. Continue from Journal 4: run SO101 -> RobotStudio, SO101 -> MuJoCo, and SO101 -> RobotStudio + MuJoCo in parallel.
2. Keep the modular `Software_codes_n_firmware/src/` structure (`main.py`, `mapping.py`, `safety.py`, `leader.py`, `fakes.py`) intact.
3. Fix the MuJoCo simulation instability observed during `--mujoco-only` testing.

## Done
- **COM8 vs COM9 separation:** Kept `Software_codes_n_firmware/tools/run_leader.bat` and `calibrate_leader.bat` on `COM8` (matching `main`) and documented `COM8` vs `COM9` in `Software_codes_n_firmware/README.md`.
- **Modular MuJoCo integration:**
  - Added `Software_codes_n_firmware/src/mujoco_twin.py` containing:
    - `MujocoTwin`: passive MuJoCo viewer (`60 Hz` sync) driven kinematically (`mj_forward`) from RobotStudio's measured joint angles so it never blocks the `4 ms` EGM loop.
    - `MujocoEGM`: duck-typed drop-in replacement for `ABBRobotEGM.EGM` for `--mujoco-only` mode, starting from the `home` keyframe (`[0, 0, 0, 0, 90, 0]` deg).
  - Updated `Software_codes_n_firmware/src/main.py` with `--mujoco <XML>` and `--mujoco-only` flags, reusing `LeaderThread`, `mapping.py`, `safety.py`, and `KeyState` unchanged.
  - Added `Software_codes_n_firmware/tools/run_twin.bat` and `Software_codes_n_firmware/tools/run_mujoco_only.bat` configured for `COM9`, `my_leader`, `--signs=-1,1,1,1,1,1`, and `gofa_coact.xml`.
- **Stability fix (`QACC` explosion):**
  - Screen recording of `--mujoco-only` showed `WARNING: Nan, Inf or huge value in QACC at DOF 3` with `meas` blowing up to `10^4 - 10^5 deg` because `gofa_coact.xml` uses placeholder inertias (`diaginertia="0.02"`), high PD gains (`kp="500"`, `kv="50"`), and overlapping link collision meshes.
  - Switched `MujocoEGM` from `mj_step` to smooth kinematic servo tracking (`lag_s=0.02`) + `mj_forward`, eliminating `QACC` explosions and viewer jitter.
- **Verification:** Confirmed `lerobot`, `ABBRobotEGM`, `pynput`, and `mujoco 3.14.0` in `lerobot_env`; `main.py --selftest` passed all 9 offline checks.

## Open items
- Finalize full-range-of-motion limits (`--soft-range`) and record verified `--signs` / `--scales` for all 5 driven joints.
- Wire SCHUNK Co-act EGP-C 64 gripper digital I/O (currently a log stub in `main.py`).
- Prepare real GoFa smoke test (`--enable-joints` option, controller IP/port, RobotStudio Education licence before 23 Dec 2026).
- Clean up legacy untracked `gofa_teleop/` folder locally once no longer needed.
