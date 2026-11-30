# v3.1 CAD (STEP AP214, mm)

- camera_mount_v3_1_assembly.step: the 4 printed parts in place, in the SCHUNK gripper STEP coordinates
  (Z = gripper axis, robot flange at Z = -149.2, fingers open along X, camera on +Y). Insert the SCHUNK STEP at the origin to match.
- parts/: one STEP per child part, each in its own frame (edit or print these).
  01 collar front + arm + ears, 02 collar back, 03 camera head (front face at z = 0, lens toward -z), 04 lid, 05 fit-test ring.
- reference_DO_NOT_COMMIT/: same assembly plus the SCHUNK gripper and the OV9732 camera models. These are third-party CAD
  (the SCHUNK file is CC BY-ND 4.0), so keep this folder out of GitHub (add it to .gitignore).

Mates are not stored in STEP. In SOLIDWORKS: open the assembly STEP (it imports as an assembly with these parts), then Save As .sldasm to get .sldprt children.
The source of truth is camera_mount_v3_1.py; edit parameters there and re-export.
