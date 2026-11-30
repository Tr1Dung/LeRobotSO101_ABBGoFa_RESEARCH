# Flange clamp v1 for SCHUNK Co-act EGP-C 64-N-N-GoFa (UNTESTED)

Two-piece band around the gripper's wide base (robot end), 4 lugs onto the corner pockets, and a pad on the SCHUNK-logo face
for your own camera arm.

## Files
- clamp_front_with_pad.stl / clamp_back.stl: print files
- CAD/clamp_front_with_pad.step, CAD/clamp_back.step: child parts; CAD/flange_clamp_assembly.step: both in place
  (SCHUNK gripper STEP coordinates: Z = gripper axis, robot flange face Z = -149.2, +Y = SCHUNK-logo face)
- flange_clamp.py: source (all sizes are parameters at the top)

## Interface for your arm (pad on +Y)
- Pad 40 x 24 mm, outer face at Y = 58.5, centre at Z = -128 (21 mm from the robot flange face)
- 2 holes, 20 mm apart, horizontal: 5.6 mm x 9 mm deep for M4 heat-set inserts. 5.3 mm of wall stays behind them.

## Hardware
- 4x M4 x 25 bolts + nuts (clamp halves; nuts sit in traps on the back half)
- 4x M3 screws through the lugs into the corner pockets. In the CAD the pockets are 6.45 mm wide with an M3 hole at the
  bottom, about 7.5 mm down. Check the real gripper: if there is an M3 screw in each pocket, replace it with one about 10 mm longer.
- 2x M4 heat-set inserts for the pad

## Checked in CAD
- No contact with the gripper. Band follows the real taper of the base (lofted between two real sections).
- Lugs are 3 mm thick and stop 2.2 mm short of the robot mating face.

## Not checked
- GoFa wrist: the lugs reach about 60 mm from the axis on the robot side. Make sure the wrist housing does not cover the corners.
- That the corner pockets really hold M3 screws (read from CAD only).
- Weight about 81 cm3 solid, so roughly 50-70 g printed.

Do not commit the SCHUNK CAD (CC BY-ND 4.0).
