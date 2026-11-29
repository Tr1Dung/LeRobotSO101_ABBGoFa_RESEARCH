# Master manual: SO101 leader -> ABB GoFa teleoperation

One living reference file: architecture, how to run, controls, troubleshooting, next steps. Always kept up to date (not a log).
Daily history lives in journal1.md, journal2.md, ... (what we did, input, output, tasks achieved).

Project goal: teleoperate an ABB GoFa robot arm with an SO101 leader arm (move the leader by hand, the GoFa follows).
Owner: Big Daddy (Pham Tri Dung), RMIT Vietnam. Weekly tasks come from the lecturer: (1) reproduce ABB-EGM-Python, (2) keyboard jog per joint, (3) plug in the SO101 leader.

Status (29 Nov 2026, after session 3): simulation setup done; keyboard control run by Big Daddy from scratch (tasks 1 and 2). Lab hardware built (light box, camera positions). Gripper identified (SCHUNK Co-act EGP-C 64, digital I/O). Flange clamp v3 designed and documented, not yet fitted. Task 3 (SO101 leader) not started.

Working agreement: Big Daddy owns the pipeline understanding and decisions; Claude does the repetitive configuration and reports what it changed; Big Daddy runs the routine by hand now and then to keep the skill.

---

## 1. Architecture (current)

```
 YOUR WINDOWS PC
 +---------------------------------------------------------------+
 |                                                               |
 |  Keyboard (task 2)         SO101 leader arm (task 3, planned) |
 |        |                          |   USB (Feetech servos)    |
 |        v                          v                           |
 |  +---------------------------------------------+              |
 |  | keyboard_joint_jog.py   (Python 3.14, `py`) |              |
 |  |  library: ABBRobotEGM                       |              |
 |  |  decides TARGET joint angles each cycle     |              |
 |  +----------------------+----------------------+              |
 |                         ^ | UDP port 6510                     |
 |        measured joints  | | target joints   (every ~4 ms)     |
 |                         | v                                   |
 |  +---------------------------------------------+              |
 |  | RobotStudio 2026 -> virtual OmniCore        |              |
 |  |  RobotWare 7.21.6 + option 3124-1 EGM       |              |
 |  |  device UCdevice (UDPUC, 127.0.0.1:6510)    |              |
 |  |  RAPID program EGM_Joint.mod (EGMRunJoint)  |              |
 |  |  -> simulated GoFa CRB 15000, joints J1-J6  |              |
 |  +---------------------------------------------+              |
 +---------------------------------------------------------------+
                  (later) same Python -> real GoFa over Ethernet
```

Components (with plain-language explanations):
- RobotStudio (ABB's simulator; shows a 3D robot and runs a copy of the real controller software).
- Virtual controller (the robot's "brain" as a program on the PC; a real GoFa uses an OmniCore box).
- RobotWare (the controller's operating software; 7.21.6 here, matching ABB-EGM-Python).
- EGM, Externally Guided Motion, option 3124-1 (lets an outside program steer the robot in real time).
- UDP (fast, simple message protocol, no handshake; a few lost packets are fine).
- UCdevice (the named UDP connection inside the controller; pre-created when EGM is enabled).
- RAPID (ABB's robot language); EGM_Joint.mod is the small program that hands control to Python.
- ABBRobotEGM (Python library from github.com/FLo-ABB/ABB-EGM-Python; encodes/decodes EGM messages).
- keyboard_joint_jog.py (our script; held keys become target joint angles with limits).

Control cycle (every ~4 ms):
1. Robot sends measured joint angles to Python (the robot always speaks first).
2. Python computes a new target: previous target + (key direction x speed x elapsed time), clamped to limits.
3. Python sends the target back.
4. Controller moves toward it (smoothed and speed-limited by the controller).
5. If Python goes silent, the robot holds position.
Only step 2 changes between keyboard (task 2) and leader arm (task 3).

Safety limits built into the script: starts from the robot's current pose; each joint limited to +/-30 deg from its start; speed 5 deg/s default, 20 deg/s max.

## 2. Files and locations
Root: C:\Users\dungt\Documents\SO101_GOFA_RESEARCH\
- gofa_teleop\keyboard_joint_jog.py : keyboard jogging script
- gofa_teleop\EGM_Joint.mod : RAPID module (written by Claude, not from ABB)
- docs\A.ResearchPlan\research_plan.md : research plan (policy choice, dataset and evaluation rules)
- docs\B.MasterManual.md : this file
- docs\journal1.md, journal2.md, ... : daily journals
- hardware\flange_clamp_v3\ : gripper flange clamp (current); other hardware\ folders are superseded designs
- .gitignore : keeps third-party CAD (any folder named reference_DO_NOT_COMMIT) out of GitHub
RobotStudio projects: C:\Users\dungt\Documents\RobotStudio\Projects\ABB_teleop_rw7 (current, RobotWare 7.21.6) and ABB_teleop (older, RobotWare 8.2.2, kept).
Python: use `py`, NOT `python` (`python` in the terminal is MSYS2 with no pip). Installed in Python 3.14: ABBRobotEGM, pynput, numpy.

## 3. Every-time routine (order matters)
1. Open RobotStudio, open project ABB_teleop_rw7. Wait until Controller status (bottom right) is green and the Output shows Motors On / Automatic mode.
2. PowerShell:
   cd C:\Users\dungt\Documents\SO101_GOFA_RESEARCH\gofa_teleop
   py keyboard_joint_jog.py
   It prints "Waiting for robot on UDP 6510". Leave it open.
3. RobotStudio, RAPID tab > Program Pointer (small arrow) > Set Program Pointer to Main in all tasks (a bookmark telling the controller where to start). A yellow arrow appears at PROC main().
4. Press Start (RAPID tab, Test and Debug).
5. Terminal prints "Connected. Start joints: ...". Click the terminal and use the keys below.
6. Stop: Esc in the terminal, then Stop in RobotStudio.

If the module is missing: RAPID tab > right-click T_ROB1 > Load Module > pick EGM_Joint.mod. If "Global routine name main ambiguous": delete the empty default Module1.

## 4. Keyboard controls (hold the key)
J1 q/a, J2 w/s, J3 e/d, J4 r/f, J5 t/g, J6 y/h; + / - speed; space freeze; Esc quit.

## 5. What the RAPID code does (EGM_Joint.mod)
- EGMReset / EGMGetId: clear old EGM session, get a new ID.
- EGMSetupUC ROB_1, egmID1, "default", "UCdevice" \Joint : use UDP device UCdevice in joint mode.
- EGMActJoint ... \SampleRate:=4 \MaxSpeedDeviation:=20.0 : joint guidance, 4 ms packets, speed cap.
- EGMRunJoint ... \CondTime:=2000000 : follow Python targets; effectively never ends by itself.
- On exit the session is reset.

## 6. UDP device
Nothing to create. Enabling option 3124-1 makes Configuration > Communication > UDP Unicast Device appear with UCdevice preset: UDPUC, remote 127.0.0.1, remote port 6510, local port 6599. If Python runs on another PC, change the remote address to that PC's IP.

## 7. Troubleshooting (problems already hit)
- "No module named ABBRobotEGM" / "No module named pip": you used `python` (MSYS2). Use `py`.
- venv Activate.ps1 not found: skip the venv.
- No UDP Unicast Device in Communication, or RAPID error "Unknown type name egmident": controller built without EGM. Controller tab > Change Options > tick 3124-1 > Apply > Apply and Reset.
- "Global routine name main ambiguous": delete the empty Module1.
- RobotStudio buttons not responding: click Apply/OK again once the dialog is in front; wait for the controller restart.
- Terminal stuck on "Waiting for robot": Python must be running BEFORE Start; allow Python through Windows Firewall (private network); check the Output log.
- RobotStudio trial expires about 23 Dec 2026: ask the lecturer about an Education licence.

## 8. Safety
- Always test in RobotStudio first.
- Real GoFa: hold the enabling device, one hand near the E-stop, reduced speed, nobody in the workspace.
- Real robot: set the UCdevice remote address to the PC's IP on the controller network and confirm the EGM port with the lab.

## 9. Next: SO101 leader teleop (task 3)
1. Plug in the leader, find its COM port (Device Manager > Ports).
2. Install LeRobot with Feetech support, preferably in a separate Python 3.12 environment (Python 3.14 support unverified).
3. Calibrate the leader, print its 6 values while moving it by hand.
4. Replace the keyboard part with: target[joint] = start[joint] + sign x scale x (leader[joint] - leader_zero[joint]), keeping the soft limits and speed cap.
5. Suggested mapping: pan->J1, shoulder lift->J2, elbow->J3, wrist flex->J5, wrist roll->J6, hold J4. Tune signs one joint at a time.

Open items: screen capture of keyboard jogging for the lecturer; ask lecturer about Education licence, real GoFa access and EGM port; decide whether to delete old project ABB_teleop (8.2.2).

## 10. Git and GitHub (two copies of the repo)
Two repos hold the same work; the laptop folder is the working copy.
- Main (personal): https://github.com/Tr1Dung/SO101_GOFA_RESEARCH (private), remote name `origin`.
- Second copy (organisation): https://github.com/AIR-research/SO101_GOFA_RESEARCH (private), remote name `org`.
- `origin` has two push URLs (personal + organisation), so one `git push` updates both. Check with `git remote -v`: `origin` shows one fetch URL and two push URLs.
- Normal routine: edit files on the laptop, commit in GitHub Desktop, Push. Then check both repos match: `git ls-remote origin main` and `git ls-remote org main` should show the same commit hash.
- If only one repo updated (GitHub Desktop pushes to `origin` only; not yet tested that it uses both push URLs), finish from PowerShell with `git push` or `git push org main`.
- Do not edit files on the GitHub website in either repo; it makes the two repos diverge and the next push fails.
- Do not change the remote URL in GitHub Desktop (Repository > Repository settings > Remote); it can overwrite the two push URLs. If that happens, re-run:
  `git remote set-url --add --push origin https://github.com/Tr1Dung/SO101_GOFA_RESEARCH.git`
  `git remote set-url --add --push origin https://github.com/AIR-research/SO101_GOFA_RESEARCH.git`
- Do not use the GitHub "Transfer ownership" button; it moves the repo and changes who owns it.
- Ownership: in the organisation repo, organisation owners have admin control (rename, delete, access). Your personal repo is the copy you fully control.
- `AIR-research/TriDungSpace` is an abandoned empty repo created by the organisation; do not use it.

## 11. Gripper and camera mounts
Gripper: SCHUNK Co-act EGP-C 64-N-N-GoFa (ID 1468551). 10 mm stroke per jaw, 65-230 N, 24 V, 2 x M8 connectors, 125.5 x 86.4 x 146.7 mm.
- Control: digital I/O (SCHUNK software add-in for ABB). EGM does not open or close it; teleop needs a separate I/O path.
- CAD: Downloads\PARTserver...\SOLIDWORKS (native) + exported STEP in the same folder. Licence CC BY-ND 4.0: never commit it to GitHub.
- Key geometry (STEP frame: Z = gripper axis, robot flange face Z = -149.2, +Y = SCHUNK-logo face): robot flange ISO 50 (4x M6 on 50 mm circle); wide base about 126 x 87 mm; 4 corner pockets d6.45 at (+-47.5, +-26) with M3 at the bottom.
- Do not cover the LED strip, service flaps or the collision protective cover.

Flange clamp v3 (hardware\flange_clamp_v3): two halves around the wide base, 4 lugs into the corner pockets, pad on the SCHUNK-logo face.
- Interface for a camera arm: 2x M4 heat-set inserts, 20 mm apart, pad face at Y = 58.4, centre 18 mm from the robot flange face.
- Fasteners: 4x M4 x 18 SHCS + nuts (about 1 Nm), 4x M3 x 16 button head, no washer (about 0.5 Nm; only 2.2 mm head room), 2x M4 inserts.
- Drawings: flange_clamp_v3_drawings.pdf (A3, 1:1). Source: flange_clamp_v3.py (build123d; set SCHUNK_STEP to the STEP path).
- Not yet verified on the robot: corner-pocket screws, hex-key access with the gripper mounted, cable routing past the +X ear.

Camera: OV9732 USB board, 38 x 38 x 1.6 mm, holes 28 x 28 mm (M2), lens d14 sticking out ~14.7 mm from the board, connector on the back.

## 12. Sources
- ABB-EGM-Python: https://github.com/FLo-ABB/ABB-EGM-Python
- yumi_realtime (reference only, needs a YuMi and ROS): https://github.com/uynitsuj/yumi_realtime
- SCHUNK Co-act EGP-C 64-N-N-GoFa: https://schunk.com/de/en/gripping-systems/parallel-gripper/co-act-egp-c/co-act-egp-c-64-n-n-gofa/p/000000000001468551
