# Camera boom v2 for SCHUNK Co-act EGP-C 64-N-N-GoFa (UNTESTED)

Changes vs v1: camera higher (50 deg looking down, was 35), head tilts +-30 deg and locks with a screw,
collar moved from the wide base to the straight upper body so the whole part is 170 mm tall (was 236).

## Parts (PLA)
| File | What |
|---|---|
| fit_test_ring_6mm.stl | **Print first**: slide over the upper body to check the fit (should be snug, not tight) |
| collar_front_with_arm.stl | collar half + arm + yoke (170 x 135 x 128 mm, lay flat, supports) |
| collar_back.stl | other collar half |
| camera_head.stl | camera housing (print lens side down) |
| camera_lid.stl | lid that clamps the board |

Hardware: 2x M4 x 30 + nuts (collar), 2x M4 x 16 (pivot, one per side, into the head walls), 2x M3 x 12 (tilt lock in the arc slot),
4x M2.5 self-tapping (lid), zip ties. Check screw sizes against the 3.4 / 2.6 mm pilot holes.

## Check before printing
- Board size is a guess (32 x 32, `BOARD_W`). Measure; change; rerun.
- Collar sits at Z -58..-38 on the upper body. The LED strip, service flaps and type plate positions were not checked, so hold the ring against the real gripper first.
- Collar friction only. The upper body is nearly straight, so nothing stops it sliding toward the fingers: add a rubber/tape wrap, tighten well, and watch it on the first slow moves.
- Camera is on the +Y (type-plate) side. Confirm it is the Co-act name side.
- Not tested on the robot: check GoFa wrist clearance and the tool weight setting (about 40-60 g printed).

Rebuild: `pip install build123d`, `SCHUNK_STEP=<path to STEP>`, `python camera_mount_v2.py`. Do not commit the SCHUNK CAD (CC BY-ND 4.0).
