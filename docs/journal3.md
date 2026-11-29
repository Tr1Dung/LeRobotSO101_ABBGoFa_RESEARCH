# Journal 3: Session 3, Sat 28 Nov 2026 (ended 01:00 Sun 29 Nov)

Project: SO101 leader arm teleoperating an ABB GoFa (architecture in B.MasterManual.md, plan in A.ResearchPlan).
Type of session: hands-on (keyboard control, lab build, 3D printing) and mechanical design (gripper camera mount and flange clamp).

## Goal for the day
1. Run the GoFa keyboard control myself, from scratch, without Claude doing it.
2. Build the physical lab setup for the robots.
3. Find the GoFa gripper's CAD model and design a way to mount a camera on it.

## Inputs
- keyboard_joint_jog.py, EGM_Joint.mod, RobotStudio 2026 (project ABB_teleop_rw7).
- Photos of the new light box, the 3 camera positions and the planned leader-arm table.
- SCHUNK CAD download for Co-act EGP-C 64-N-N-GoFa (ID 1468551), SOLIDWORKS format, from PARTcommunity (licence CC BY-ND 4.0).
- OV9732 camera: "Kamerahead-angepasst v2" STL (Autodarts housing) and an OV9732 STEP model.
- My hand sketch of a two-piece clamp around the gripper flange with a mounting pad.

## Done (by Big Daddy)
- Ran the GoFa keyboard control from scratch following Claude's step-by-step guide and got familiar with it (pip, ABBRobotEGM / pynput / numpy, T_ROB1, Check Program, how to change speed were explained).
- Built the new home for LeRobot: light box (LED strips still to add), 3 cameras planned for the ABB setup, leader arm to sit behind the robot in the same orientation, side table planned for the leader arm.
- 3D printed: gripper clamp, LeRobot add-ins and other parts.
- Got the SCHUNK CAD model and learned how the Co-act gripper works.

## Done (with Claude)
- Lab setup feedback: 3 cameras (2 fixed + 1 wrist/gripper) are worth it for ACT/pi0.5 mainly for the gripper view; the hard part is a wrist camera cable that moves with the robot.
- Gripper facts found: Co-act EGP-C 64-N-N-GoFa, 10 mm stroke per jaw, 65-230 N, 24 V, 2 x M8 connectors, 125.5 x 86.4 x 146.7 mm. **It is controlled by digital I/O, not by EGM**; SCHUNK has an ABB software add-in. (Closes the open item "which gripper and how is it controlled".)
- Exported the SCHUNK assembly to STEP in SOLIDWORKS (Downloads\PARTserver...\SOLIDWORKS\...STEP). SOLIDWORKS warned of low memory; closing other apps fixed it.
- Measured the gripper from the STEP: robot flange ISO 50 (4x M6 on a 50 mm circle), wide base about 126 x 87 mm, 4 corner pockets d6.45 at (+-47.5, +-26) mm with an M3 hole at the bottom.
- Confirmed the camera board: **OV9732, 38 x 38 mm** (from the OV9732 STEP; my Kamerahead pocket agrees), holes on a 28 x 28 mm square, lens d14.
- Camera boom designs v1, v2, v3, v3.1 (hardware\camera_mount*): rejected in favour of my own approach (clamp + my own arm).
- **Flange clamp** following my sketch: two halves around the wide base, 4 lugs into the corner pockets, pad with 2 M4 insert holes on the SCHUNK-logo face. Final version v3 (hardware\flange_clamp_v3) with STEP, STL, 2D drawings (3 A3 sheets, 1:1) and a fastener list.

## Problems and fixes
- Clamp v1 was broken: Claude made the band overlap the gripper, then subtracted the gripper, which carved grooves and left the lugs on little pedestals. Its "no clash" check was meaningless. Fixed in v2.
- Clamp v2 only touched the gripper along one edge (the base tapers ~1.5 mm per side). Fixed in v3: inner wall follows the gripper in 1 mm slices; measured gap ~0.35 mm all round.
- Careful review of v3 found more: spigots under the lugs made the clamp impossible to fit (removed; slide-on now simulated and clear), counterbore left only 1.5 mm under the M3 heads (removed), nut traps too tight (7.0 -> 7.3 AF), clamp bolts too long (M4 x 25 -> x 18).
- Lesson: check a design by simulating how it is assembled and by measuring real gaps, not only "does it overlap".
- Claude first under-estimated the camera boom weight (said 40-90 g; v3.1 was about 120-180 g).

## Outputs
- hardware\flange_clamp_v3\ : clamp_front_with_pad.stl, clamp_back.stl, CAD\*.step, flange_clamp_v3_drawings.pdf, FASTENERS.md, README.md, flange_clamp_v3.py
- Fasteners: 4x M4 x 18 SHCS (ISO 4762) + 4x M4 nut (ISO 4032), 4x M3 x 16 button head (ISO 7380-1, no washer), 2x M4 heat-set insert (L 8.1, 5.6 hole).
- .gitignore added so the third-party CAD (SCHUNK, OV9732) is never pushed to GitHub.
- This journal; B.MasterManual.md section 11 (gripper and mounts).

## Tasks achieved
- Keyboard control run by myself from scratch.
- Lab hardware built (light box, camera positions).
- Gripper identified and its control method known.
- Flange clamp designed, documented and ready to print.

## Open items
- Print and fit flange_clamp_v3; check what screws are in the gripper's corner pockets and how deep the M3 thread is.
- Check hex-key access to the corner screws with the gripper on the GoFa, and that the gripper cable does not run under the +X ear.
- Design my own camera arm onto the clamp pad (2x M4, 20 mm apart, pad face Y = 58.4, centre 18 mm from the robot face).
- Delete superseded folders: hardware\camera_mount (v1), camera_mount_v2, camera_mount_v3, flange_clamp_v1, flange_clamp_v2.
- Gripper control: wire / configure the digital I/O and the SCHUNK ABB add-in.
- Still open from session 2: teleop jerkiness test on the SO-101; task 3 (SO101 leader -> GoFa); test that GitHub Desktop pushes to both repos; RobotStudio licence (trial ends 23 Dec 2026).

## Next session
Fit the clamp on the real gripper, then design the camera arm; or continue task 3 (SO101 leader teleop of the GoFa).
