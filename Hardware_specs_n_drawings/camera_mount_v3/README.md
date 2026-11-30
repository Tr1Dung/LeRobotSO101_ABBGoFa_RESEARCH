# Camera boom v3.1 for SCHUNK Co-act EGP-C 64-N-N-GoFa (UNTESTED)

v3 layout, made stronger, with the camera head rebuilt around the real OV9732 board.

## Changes from v3
- Diagonal bar 13 mm thick (was 9). Post 18 mm deep (was 14). Round knuckle + brace at the elbow (was a sharp corner).
- Tilt-joint ears 4.5 mm (was 3.5): still flex to clamp, less likely to crack.
- Head now fits a **38 x 38 mm** OV9732 board (from the OV9732 STEP; the Kamerahead model's ~40 mm pocket agrees).
  4 bosses (4 mm tall) on the 28 x 28 mm hole pattern with M2 pilot holes; 15 mm lens hole; lens sticks out 7.7 mm.
  Checked in CAD with the real camera model: no contact with head or lid, no clash with arm or gripper at -30/0/+30 deg.

## Assembly
- Board: lens toward the front wall, **USB connector toward the cable slot** (bottom of the head), 4x M2 x 6 thread-forming screws into the bosses.
- Tilt joint: 1x M4 x 80 bolt + nut + 2 washers. Loose = turns freely; tight = locks every 15 deg, +-30 deg.
- Collar: 2x M4 x 30 + nuts. Lid: 4x M2.5 self-tapping.

## Print (PETG or PLA+ preferred; PLA works)
- fit_test_ring_6mm.stl first.
- collar_front_with_arm.stl: stand it on the collar so layers lie in the bending plane; supports; 5 walls; 40%+ infill.
- Ears printed flat in that orientation; do not re-tighten hundreds of times.

## Still unchecked
- Camera side (+Y = type-plate side): confirm on the real gripper.
- GoFa wrist clearance, LED strip, service flaps.
- Weight: about 265 cm3 of solid volume, so roughly 120-180 g printed depending on infill. Enter it in the tool load data.

Rebuild: `pip install build123d`, `SCHUNK_STEP=<STEP path>`, `python camera_mount_v3_1.py`. Do not commit the SCHUNK CAD (CC BY-ND 4.0).
