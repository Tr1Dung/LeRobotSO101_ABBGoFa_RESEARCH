# Flange clamp v2 for SCHUNK Co-act EGP-C 64-N-N-GoFa (UNTESTED)

Replaces flange_clamp_v1, which was broken: its band overlapped the gripper, and subtracting the gripper from it carved grooves and
left the lugs on little pedestals. Delete the v1 folder.

## What changed
- Inner shape = outer envelope of the real gripper over the whole band height (convex hull of sections every 1 mm), offset 0.4 mm.
  Straight extrusion, no boolean with the gripper.
- Band runs from the robot-side face (Z -147) down to Z -115 (32 mm tall), so the lugs are part of the band, not stuck on top.
- Lugs are trimmed to the band's outer outline (nothing sticks out).
- Checked: zero overlap with the whole gripper model, both halves are single valid solids, nut traps and pad holes open.

## Files
- clamp_front_with_pad.stl, clamp_back.stl: print files
- CAD/clamp_front_with_pad.step, CAD/clamp_back.step: child parts. CAD/flange_clamp_v2_assembly.step: both in place
  (SCHUNK gripper STEP coordinates: Z = gripper axis, robot flange face Z = -149.2, +Y = SCHUNK-logo face)
- flange_clamp_v2.py: source (sizes are parameters at the top)

## Interface for your arm (pad on the SCHUNK-logo face, +Y)
- Pad 40 x 24 mm, outer face at Y = 58.4, centre at X = 0, Z = -131 (18 mm from the robot flange face)
- 2 holes, 20 mm apart, horizontal, 5.6 mm x 9 mm deep for M4 heat-set inserts

## Hardware
- 4x M4 x 25 + nuts (2 per end; nut traps are on the back half)
- 4x M3 x 16 through the lugs into the corner pockets (remove whatever screw is in the pocket first; check its length)
- 2x M4 heat-set inserts in the pad

## Print
Robot side (lugs) down on the bed. No supports needed except the pad holes if your slicer wants them. 4 walls, 30%+ infill.

## Not checked
- GoFa wrist clearance at the corners (lugs reach about 60 mm from the axis, 2.2 mm below the robot mating face)
- That the corner pockets hold M3 screws (CAD only)

Do not commit the SCHUNK CAD (CC BY-ND 4.0).
