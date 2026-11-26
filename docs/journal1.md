# Journal 1: Day 1, Mon 23 Nov 2026

Project: SO101 leader arm teleoperating an ABB GoFa (see engineering_notes.md for the architecture).

## Goal for the day
Understand the architecture, get the repo's EGM approach running in simulation, and have keyboard control of each joint (lecturer tasks 1 and 2).

## Done
- Compared the two reference repos: ABB-EGM-Python is the one to reproduce; yumi_realtime needs a YuMi robot and ROS, so reference only.
- Wrote keyboard_joint_jog.py and EGM_Joint.mod; tested the Python control loop against a simulated robot (keys move only their own joint; +/-30 deg limit works).
- Installed Python 3.14, ABBRobotEGM, pynput, numpy; fixed the `python` vs `py` problem (`python` was the MSYS2 install without pip).
- Installed RobotStudio 2026 (30-day trial) and RobotWare 7.21.6.
- First controller (RobotWare 8.2.2) had no EGM option; enabled option 3124-1 and UCdevice appeared. Then built a clean controller on 7.21.6 with EGM (project ABB_teleop_rw7).
- Loaded EGM_Joint.mod; RAPID check passed after deleting the empty default Module1 (it had a second `main`).
- Program ran to EGMRunJoint (waiting for Python) with no errors.
- Wrote the manual and the engineering note; moved the work into Documents\SO101_GOFA_RESEARCH.

## Result
Big Daddy reported the day's task finished. Accuracy note: Claude did not see the terminal output, so "Connected" and visible joint motion are reported by the user, not independently checked.

## Lessons / gotchas
- The UDP device is not created by hand; it appears once EGM option 3124-1 is enabled.
- Python must be waiting before pressing Start in RobotStudio.
- Stay on RobotWare 7.21.6 to match the repo.
- EGM_Joint.mod was written by Claude, not taken from ABB's example; compare it with the repo's RAPID if it misbehaves.

## Next session
Record a screen capture of the keyboard jogging, then start task 3 (SO101 leader).
