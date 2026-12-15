This folder contains code that lets an SO101 leader arm (or the keyboard) move an ABB GoFa over EGM (ABB's real-time UDP joint interface).

Folders:
- rapid/: EGM_Joint.mod, the RAPID program that runs on the robot controller
- src/: Python code
- tools/: double-click helpers

Files in src/:
- main.py: the program you start (control loop, clutch, --selftest)
- mapping.py: which leader joint moves which GoFa joint
- safety.py: limits (+/-30 deg from home, 30 deg/s max, stop on stale data)
- leader.py: reads the SO101 leader arm
- mujoco_twin.py: MuJoCo viewer & standalone backend (--mujoco, --mujoco-only)
- fakes.py: pretend leader and robot, used only by --selftest
- keyboard_joint_jog.py: moves GoFa joints from the keyboard

Files in tools/:
- run_leader.bat: start leader -> RobotStudio (every session, default COM8)
- run_twin.bat: start leader -> RobotStudio + MuJoCo in parallel (default COM9; pass `--leader-port COM8` if needed)
- run_mujoco_only.bat: start leader -> MuJoCo only, no RobotStudio (default COM9; pass `--leader-port COM8` if needed)
- calibrate_leader.bat: calibrate the leader (once, default COM8)
- setup_lerobot.\*: install LeRobot (once per computer)
- check_setup.\*: read-only report when something breaks

Run: start RobotStudio, double-click tools\run_leader.bat, press ENTER to engage (ESC quits).

Test with no hardware: py src\main.py --selftest (expect 9 PASS)
