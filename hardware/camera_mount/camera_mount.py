"""SO101+GoFa: camera boom for SCHUNK Co-act EGP-C 64-N-N-GoFa (ID 1468551).
Frame = SCHUNK STEP frame: Z = gripper axis, robot flange at Z=-149.2, fingertips ~Z=+16,
fingers open along X, +Y = side with the Co-act type plate.  All units mm."""
import glob, math
from build123d import *

# ---------- PARAMETERS (change here, rerun) ----------
CAM_DIST   = 110.0   # camera front -> fingertip target distance
CAM_ELEV   = 35.0    # view angle above horizontal (deg), camera on +Y side
TARGET_Z   = 8.0     # point the camera looks at (between fingertips)
BOARD_W    = 32.0    # OV9732 board width/height  (32 or 38 - MEASURE YOURS)
BOARD_CLR  = 0.6     # pocket clearance
POCKET_D   = 7.0     # pocket depth (board + components behind it)
LENS_D     = 14.0    # opening for lens barrel
WALL       = 7.0     # collar wall
CLR        = 0.35    # collar clearance around cover
COL_Z0, COL_Z1 = -139.0, -115.0     # collar height range on the cover base
ARM_W      = 26.0    # arm width (X)
# -----------------------------------------------------
import os
# Path to the SCHUNK STEP export (NOT stored in git: CC BY-ND licence). Set env var or edit.
f = os.environ.get('SCHUNK_STEP') or glob.glob('/mnt/user-data/uploads/PARTserver*/SOLIDWORKS/*.STEP')[0]
grip = import_step(f); cover = grip.solids()[0]

# collar profile from real cover section (widest part of the base)
slab = Compound(cover.intersect(Box(300,300,0.2).moved(Location((0,0,-115.0)))))

face = [x for x in slab.faces() if x.area>9000][0]
ow = face.outer_wire()
inner_w = ow.offset_2d(CLR); outer_w = ow.offset_2d(CLR+WALL)
h = COL_Z1-COL_Z0
def prism(w, z0, hh):
    s = extrude(Face(w).moved(Location((0,0,-(-115.0)))), amount=hh)   # to z=0
    return s.moved(Location((0,0,z0)))
col_out = prism(outer_w, COL_Z0, h); col_in = prism(inner_w, COL_Z0, h)
xmax = face.bounding_box().max.X + CLR + WALL
# ears with the clamp bolt (along Y)
zc = (COL_Z0+COL_Z1)/2; ear_x0, ear_x1 = xmax-4, xmax+12; bx=(ear_x0+ear_x1)/2
collar = col_out
for sx in (1,-1):
    collar += Box(ear_x1-ear_x0, 24, h).moved(Location((sx*bx, 0, zc)))
collar -= col_in
GAP=0.8
for sx in (1,-1):
    collar -= Cylinder(2.2, 60, rotation=(90,0,0)).moved(Location((sx*bx,0,zc)))
collar -= Box(400, 2*GAP, 100).moved(Location((0,0,zc)))          # split gap
# camera head (local frame: origin = front wall centre, +Z pointing away from target)
el = math.radians(CAM_ELEV)
T = Vector(0, 0, TARGET_Z)
C = T + Vector(0, CAM_DIST*math.cos(el), CAM_DIST*math.sin(el))
back = (C-T).normalized()                    # local +Z (away from target)
xdir = Vector(1,0,0)
head_pl = Plane(origin=C, x_dir=xdir, z_dir=back)
HS = BOARD_W+14      # head outside size
FRONT, LID = 2.5, 3.0
head = Box(HS, HS, FRONT+POCKET_D+LID, align=(Align.CENTER,Align.CENTER,Align.MIN))
head -= Cylinder(LENS_D/2, FRONT+1, align=(Align.CENTER,Align.CENTER,Align.MIN)).moved(Location((0,0,-0.5)))
pk = BOARD_W+BOARD_CLR
head -= Box(pk, pk, POCKET_D+LID, align=(Align.CENTER,Align.CENTER,Align.MIN)).moved(Location((0,0,FRONT)))
head -= Box(10, HS/2+0.2, 6, align=(Align.CENTER,Align.MIN,Align.MIN)).moved(Location((0,0,FRONT)))  # cable exit (local +Y = down)
sc = BOARD_W/2+4.5
for sx in (1,-1):
    for sy in (1,-1):
        head -= Cylinder(1.1, 10, align=(Align.CENTER,Align.CENTER,Align.MIN)).moved(Location((sx*sc,sy*sc,FRONT+POCKET_D)))
head_w = head.moved(Location(head_pl))
lid = Box(HS, HS, LID, align=(Align.CENTER,Align.CENTER,Align.MIN))
lid += Box(BOARD_W-4, BOARD_W-4, 1.0, align=(Align.CENTER,Align.CENTER,Align.MAX))
for sx in (1,-1):
    for sy in (1,-1):
        lid -= Cylinder(1.4, 10, align=(Align.CENTER,Align.CENTER,Align.CENTER)).moved(Location((sx*sc,sy*sc,0)))
# ---- arm: post + gusset + diagonal to head ----
Y_in = 45.0
def yz(pts, w):
    return extrude(Plane.YZ * Polygon(*pts, align=None), amount=w/2, both=True)
post   = yz([(Y_in,COL_Z0),(Y_in+14,COL_Z0),(Y_in+14,24),(Y_in,24)], ARM_W)
gusset = yz([(Y_in+14,COL_Z0),(Y_in+40,COL_Z0),(Y_in+14,COL_Z0+36)], ARM_W)
A = Vector(0, Y_in+7, 14)
B = head_pl.from_local_coords(Vector(0, HS/2-5, FRONT+POCKET_D+LID-3))
print('A',A,'B',B)
dvec = B-A; L = dvec.length
bar = Box(ARM_W, 9, L+10, align=(Align.CENTER,Align.CENTER,Align.CENTER))
bar = bar.moved(Location(Plane(origin=(A+B)*0.5, x_dir=(1,0,0), z_dir=dvec.normalized())))
arm = post + gusset + bar
arm = arm + head_w
arm -= col_in
# cable channel along the back of the post (zip-tie slots)
for zz in range(-120, 30, 28):
    arm -= Box(ARM_W-8, 14, 3).moved(Location((0, Y_in+7, zz)))
# re-cut head openings after union
arm -= head_w.moved(Location((0,0,0))) if False else Compound([])

front_half = (collar & Box(400,200,100).moved(Location((0,100+GAP,zc))))
back_half  = (collar & Box(400,200,100).moved(Location((0,-100-GAP,zc))))
front_half = front_half + arm
front_half -= col_in
# M4 bolt: nut pocket (hex 7 AF, 3.4 deep) in back half, head counterbore (d8, 4 deep) in front half
EAR_Y = 12.0
for sx in (1,-1):
    nut = extrude(Plane.XZ * RegularPolygon(4.04, 6), amount=-3.4)      # XZ normal is -Y, so negative = +Y
    nut = nut.moved(Location((sx*bx, -EAR_Y+0.0, zc)))
    back_half -= nut
    front_half -= Cylinder(4.2, 4.0, rotation=(90,0,0)).moved(Location((sx*bx, EAR_Y-2.0, zc)))
test_ring = (prism(outer_w, COL_Z0, 6.0) - prism(inner_w, COL_Z0, 6.0))
parts = {"fit_test_ring_6mm": test_ring, "collar_front_with_arm": front_half, "collar_back": back_half, "camera_lid": lid}
def vol(x):
    if x is None: return 0.0
    try: return round(x.volume,2)
    except Exception: return round(sum(s.volume for s in x),2) if len(x) else 0.0
if __name__ == "__main__":
    import os
    os.makedirs("out", exist_ok=True)
    for n,p in parts.items():
        export_stl(p, f"out/{n}.stl")
        print(n, "vol cm3", round(p.volume/1000,1), "bbox", [round(v,1) for v in p.bounding_box().size])
    print("camera centre", C, "dir->target", (T-C).normalized())
    # --- checks vs gripper (excluding nothing) ---
    cl = front_half.intersect(grip)
    print("overlap front_half/gripper vol:", vol(cl))
    cl2 = back_half.intersect(grip)
    print("overlap back_half/gripper vol:", vol(cl2))
    # sight-line cone: rays from camera to fingertip region corners
    blocked = 0
    for tx in (-20,-10,0,10,20):
        for tz in (0,8,16):
            p = Vector(tx, 0, tz)
            d = (p - C); 
            ray = Cylinder(4.0, d.length-14, align=(Align.CENTER,Align.CENTER,Align.MIN))
            ray = ray.moved(Location(Plane(origin=C + d.normalized()*4, x_dir=(1,0,0) if abs(d.normalized().X)<0.9 else (0,1,0), z_dir=d.normalized())))
            hit = ray.intersect(front_half)
            v = vol(hit)
            if v>0.5: blocked += 1; print("blocked ray to", (tx,tz), round(v,1))
    print("blocked rays:", blocked)
