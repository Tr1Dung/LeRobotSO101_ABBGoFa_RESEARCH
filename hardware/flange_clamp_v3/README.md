# Flange clamp v3 for SCHUNK Co-act EGP-C 64-N-N-GoFa (CAD-checked, not yet printed)

Two-piece band around the gripper's wide base (robot end), 4 lugs on the corner pockets, pad on the SCHUNK-logo face (+Y).
Supersedes v1 (broken) and v2 (band only touched along one edge). Delete those folders.

## Fixed in v3
1. Band follows the taper of the base: the inside is built from 1 mm slices of the real gripper (envelope of each slice + 0.4 mm).
   Measured gap to the gripper is about 0.35 mm at every height and all the way round (v2: up to 1.9 mm at the robot end).
2. Removed the spigots under the lugs: they stuck into the corner pockets and made it impossible to slide the halves on.
3. No counterbore under the lug screws: the head now bears on the full 3 mm plate (v2 left only 1.5 mm).
4. Nut traps 7.3 mm across flats (a 7.0 mm hex printed at 7.0 is too tight for an M4 nut).

## Checks (in CAD)
- No overlap with the whole gripper model (no boolean with the gripper anywhere in the script).
- Each half slides straight on along Y with no contact along the whole path.
- Both halves are valid single solids; STEP files re-import cleanly. Nut traps and pad holes are open.
- Nothing crosses the robot mating face (Z -149.2). Lugs end at Z -147.

## Interface for your arm
- Pad 40 x 24 mm on the logo face. Outer face at Y = 58.4, centre at X = 0, Z = -131 (18 mm from the robot flange face).
- 2 holes, 20 mm apart, horizontal, 5.6 mm x 9 mm deep for M4 heat-set inserts.

## Hardware
- 4x M4 x 18 socket head + 4x M4 nuts (x20 also works, it sticks out about 3 mm)
- 4x M3 x 16 **button head** (ISO 7380) through the lugs into the corner pockets. A normal socket head is too tall: it would
  reach past the robot mating face. Check the screw currently in each pocket first; use the same thread, about 10 mm longer.
- 2x M4 heat-set inserts in the pad

## Fitting order
1. Remove the 4 corner screws (one at a time if they hold the cover).
2. Slide both halves on from the sides, put in the 4 M3 button heads loosely.
3. Tighten the 4 M4 clamp bolts evenly, then the M3s.
If the gripper is on the robot, check you can reach the corner screws with a hex key past the wrist; if not, fit the clamp first.

## Print
Lug side down on the bed, no supports. PETG preferred (PLA creeps under bolt load; re-tighten after a few days if PLA).
4 walls, 30%+ infill.

## Still not checked (needs the real robot)
- What is really in the corner pockets (CAD shows an M3 hole at the bottom, about 7.5 mm down).
- Hex-key access to the corner screws with the gripper mounted on the GoFa.
- Gripper cable routing past the +X ear.

Do not commit the SCHUNK CAD (CC BY-ND 4.0).
