# Camera boom for SCHUNK Co-act EGP-C 64-N-N-GoFa (v1, UNTESTED)

Clamp collar on the gripper's wide base + arm + head for an OV9732 USB board.
Camera sits ~110 mm from the fingertips, 35 deg above horizontal, on the +Y side (side with the type plate).

## Parts (print in PLA)
| File | What | Notes |
|---|---|---|
| fit_test_ring_6mm.stl | 6 mm slice of the collar | **Print this first.** Slide it over the gripper base to check the fit. |
| collar_front_with_arm.stl | collar half + arm + camera head | 236 x 164 x 114 mm: lay it on its side, supports needed, 4+ walls |
| collar_back.stl | other collar half | |
| camera_lid.stl | lid that clamps the board | |

Hardware: 2x M4 bolt (about 30 mm) + nuts for the collar, 4x M2.5 self-tapping screws for the lid, zip ties for the cable.

## Assumptions to check (v1)
- Board is 32 x 32 mm (`BOARD_W`). Retailer listings also show 38 x 38. Measure yours, change `BOARD_W`, rerun.
- Collar profile comes from the real STEP section at the base (about 126 x 86 mm). Gap 0.35 mm; a thin rubber/tape layer helps grip.
- "+Y = type-plate side" is taken from the nameplate position in the CAD. Confirm on the real gripper.
- The collar sits 5 mm above the robot flange. Not checked against GoFa wrist clearance, the LED strip or service flaps.
- Not stress-tested. Check the tool-centre-point and payload (the whole mount is roughly 60-90 g printed).

## Rebuild
`pip install build123d`, set `SCHUNK_STEP` to the STEP export, run `python camera_mount.py`.
Do not commit the SCHUNK CAD (CC BY-ND 4.0, CADENAS/SCHUNK).
