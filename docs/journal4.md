# Journal 4: Session 4, Sun 29 - Mon 30 Nov 2026

Project: SO101 leader arm teleoperating an ABB GoFa (architecture in B.MasterManual.md, plan in A.ResearchPlan).
Type of session: learning (LeRobot integration, compute), software (task 3 first draft), setup (LeRobot install), hardware (camera tower, camera holder on the clamp).

## Session recap
Learned how a custom robot plugs into LeRobot and what compute policies need; installed LeRobot on the laptop and calibrated the SO101 leader; wrote and tested leader_to_gofa.py (J4 held, relative mapping, safety limits). **The leader moved the simulated GoFa in RobotStudio** (reported by Big Daddy, 30 Nov evening). Hardware moved forward too: clamp on the gripper, camera tower on the table, a friend's camera holder for the clamp. Supervisor's plan for the next weeks received. First big commit (journals, scripts, hardware, rename commits) pushed at the end of the session.

## Goal for the day
1. Understand how a custom robot plugs into LeRobot (Robot / Teleoperator classes) and which compute is needed.
2. Start task 3: SO101 leader driving the GoFa over EGM, in simulation first.
3. Get the physical camera setup closer to done (clamp, camera tower).

## Inputs
- LeRobot docs: Bring your own hardware, Teleoperator, Compute HW guide; a real-time chunking (RTC) text about holding a target while a policy is slow.
- keyboard_joint_jog.py and EGM_Joint.mod (working EGM loop from sessions 1-3), flange_clamp_v3.
- Supervisor's plan (30 Nov), see "Roadmap" below.
- Photo of the workspace: GoFa with gripper and printed clamp, camera tower, board, tube rack.

## Done (by Big Daddy)
- 3D printed the parts for the camera tower and a set of other parts; the tower is fixed to the table rail with the camera on top (workspace photo, 30 Nov).
- A friend designed a camera holder that attaches to my flange clamp (files in Hardware_specs_n_drawings\CoACT_Camera_Mount, V3 and V4). The printed clamp is on the gripper (workspace photo).
- Tube holder design added (Hardware_specs_n_drawings\Tube_Holder_CAD, 3MF); the yellow rack with tubes in the workspace photo appears to be it.
- Calibrated the SO101 leader with LeRobot (leader on COM8, id my_leader). Evidence: run_leader.bat got past connecting to the leader and the calibration check.
- Plugged in the leader, ran the helper scripts (check_setup, setup_lerobot, calibrate_leader, run_leader).
- Ran leader_to_gofa.py with RobotStudio: **the leader moved the simulated GoFa** (task 3 in simulation). Final signs and scales were not written down yet.

## Done (with Claude)
- Recap of the LeRobot guides. Decisions: write a `lerobot_robot_gofa` plugin later (get_observation, send_action over EGM in a background thread at 4 ms, calibrate no-op); SO101 leader is already a teleoperator; position hold (supports_position_hold) matches the EGM "keep re-sending the last target" behaviour.
- Compute: the Hardware guide is for training only (ACT about 2-6 GB VRAM; pi0 / pi0.5 about 24-40 GB, A100 40 GB or better). For rollout, pi0.5 needs about a 24 GB GPU (an RTX 3090/4090 class card); ACT should run on a modest GPU (not measured).
- Calibration answers: leader needs calibration once; GoFa needs none (absolute encoders), only a home pose and limits. Mapping is relative to a reference pose, so rest poses need not match.
- Decision (Big Daddy): hold J4 (forearm roll) so 5 GoFa joints match the 5 SO101 joints: pan->J1, lift->J2, elbow->J3, wrist flex->J5, wrist roll->J6. (First said J5, then corrected to J4.)
- Wrote gofa_teleop\leader_to_gofa.py: relative mapping, per-joint signs and scales, engage/pause (ENTER/SPACE), +/-30 deg soft range around home, 30 deg/s speed cap, leader read in its own thread, holds the last target if the leader fails, refuses an uncalibrated leader, friendly error if UDP 6510 is taken. Offline self-test with a fake robot and leader: 9 checks pass.
- Found that this laptop had no LeRobot; installed LeRobot 0.7.0 (feetech extra), ABBRobotEGM and pynput into C:\Users\dungt\lerobot_env (Python 3.12). Verified: SO101Leader is in lerobot.teleoperators.so_leader; config fields port, use_degrees, id; get_action keys are "<joint>.pos".
- Helper scripts in gofa_teleop: check_setup, setup_lerobot, calibrate_leader, run_leader (.bat and .ps1; logs are git-ignored).
- Opened RobotStudio project ABB_teleop_rw7, confirmed EGM_Joint is loaded, set the program pointer to Main.
- Photo review of the workspace: loose camera USB cable to tie down; mark tower and board positions so the camera view is repeatable; check the gripper cable near the clamp ear.

## Problems and fixes
- My second save to the laptop used a stale copy (files still the old J5 version). Found by comparing file sizes; re-saved with force and verified.
- First run_leader failed with WinError 10048: UDP port 6510 already in use by an older Python (keyboard script or earlier run). Fix: close other Python windows / end python.exe; the script now prints a clear message.
- Terminals and File Explorer are click-only for Claude, so it cannot type commands; batch files that the user double-clicks are used instead.
- Self-made mistake: first "J5 locked" default would have left J4 and J6 axes aligned (wrist singularity) in the wrong place; kept as the optional profile j5locked with a startup check.

## Outputs
- gofa_teleop\leader_to_gofa.py, check_setup / setup_lerobot / calibrate_leader / run_leader helpers.
- C:\Users\dungt\lerobot_env (not in the repo).
- B.MasterManual.md: section 9 (task 3), paths, roadmap; this journal.
- Hardware_specs_n_drawings: flange_clamp_v3, CoACT_Camera_Mount (friend's camera holder), Tube_Holder_CAD.
- First big commit to GitHub (journals 0-4, manual, scripts, current hardware).

## Tasks achieved
- Leader calibrated, LeRobot installed and verified on the laptop.
- Task 3 in simulation: leader_to_gofa.py written, tested offline, and the leader moved the simulated GoFa.
- Clamp printed and on the gripper; camera tower built; camera holder from a friend designed for the clamp.

## Not yet verified
- Final signs and scales per joint (and any jerkiness or lag) were not recorded; run_leader.bat still has the defaults (all +1, scale 1).
- Nothing has run on the real GoFa yet.
- Field of view of the OV9732 over the full reach; gripper cable clearance at the clamp.

## Roadmap from the supervisor (30 Nov)
This week: (1) make the robot move through its full range of motion, (2) make robot control, ABB RobotStudio and MuJoCo work together, (3) finish the hardware setup, (4) smoke test: one real ABB actuator running.
Next week: design a GELLO leader that matches the ABB link lengths and DOF.
Week after: use StanfordASL/oscbf to determine the ABB workspace (needs a URDF; tested on Python 3.10/3.11 on Ubuntu 22.04; JAX 0.4.30).

## Open items
- Write down the signs and scales that worked, put them in run_leader.bat and the manual; keep a screen recording of the leader moving the sim GoFa as evidence.
- Decide what "fully in the range of motion" means (full GoFa joint range vs leader range) and remove the +/-30 deg limit accordingly.
- Get or build a GoFa URDF and a MuJoCo model (reused later by OSCBF).
- Smoke test plan for the real GoFa: lab slot, controller IP / EGM port, EGM option, enabling device; move one joint only (add an --enable-joints option).
- Gripper digital I/O and the SCHUNK ABB add-in.
- Tie down the camera cable, mark tower and board positions.
- Superseded design folders (camera_mount, camera_mount_v2, camera_mount_v3, flange_clamp_v1, flange_clamp_v2) are already in the repo history from the earlier rename commits; remove them from the repo later if wanted (git rm).
- Check the OV9732 reference part inside CoACT_V4_chamfer_assembly.step is not the manufacturer model before committing that file (currently git-ignored).

## Next session
Record the working signs and scales, decide the full-range-of-motion limits, then URDF + MuJoCo twin; message the lecturer about the real-GoFa slot.
