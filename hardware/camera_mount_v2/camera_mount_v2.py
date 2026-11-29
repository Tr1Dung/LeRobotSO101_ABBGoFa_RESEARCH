"""Camera boom v2 for SCHUNK Co-act EGP-C 64-N-N-GoFa (ID 1468551).  Frame = SCHUNK STEP frame:
Z = gripper axis (robot flange Z=-149.2, fingertips ~Z=+16), fingers open along X, +Y = type-plate side. mm."""
import glob, math, os
from build123d import *

# ---------------- PARAMETERS ----------------
CAM_DIST  = 110.0     # camera front -> fingertip target (nominal)
CAM_ELEV  = 50.0      # nominal view angle above horizontal (deg); head can be re-tilted +-TILT_RANGE
TILT_RANGE= 30.0
TARGET_Z  = 8.0
BOARD_W   = 32.0      # OV9732 board size -> MEASURE (32 or 38)
BOARD_CLR = 0.6; POCKET_D = 7.0; LENS_D = 14.0
WALL      = 7.0; CLR = 0.2
COL_Z0, COL_Z1 = -58.0, -38.0     # collar on the straight UPPER body (was the wide base in v1)
PROFILE_Z = -58.0
GAP       = 1.2       # split gap (each side of Y=0) so the collar can be cinched
ARM_W     = 26.0
# --------------------------------------------
STEP = os.environ.get('SCHUNK_STEP') or glob.glob('/mnt/user-data/uploads/PARTserver*/SOLIDWORKS/*.STEP')[0]
grip = import_step(STEP); cover = grip.solids()[0]

slab = Compound(cover.intersect(Box(300,300,0.2).moved(Location((0,0,PROFILE_Z)))))
face = [x for x in slab.faces() if x.area>1500][0]
import numpy as np
_pts = []
for e in face.outer_wire().edges():
    for t in np.linspace(0,1,40):
        p = e.position_at(t); _pts.append((round(p.X,3), round(p.Y,3)))
def _hull(P):
    P = sorted(set(P))
    def cr(o,a,b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lo=[]; 
    for p in P:
        while len(lo)>=2 and cr(lo[-2],lo[-1],p)<=0: lo.pop()
        lo.append(p)
    up=[]
    for p in reversed(P):
        while len(up)>=2 and cr(up[-2],up[-1],p)<=0: up.pop()
        up.append(p)
    return lo[:-1]+up[:-1]
hull = _hull(_pts)
# thin the hull (keep points >1.2 mm apart) so the offset is robust
thin=[hull[0]]
for p in hull[1:]:
    if math.dist(p,thin[-1])>1.2: thin.append(p)
base_poly = Polygon(*thin, align=None)
ow = base_poly.faces()[0].outer_wire()
inner_w = ow.offset_2d(CLR, kind=Kind.INTERSECTION); outer_w = ow.offset_2d(CLR+WALL, kind=Kind.ARC)
face = base_poly.faces()[0]; _zface = 0.0
h = COL_Z1-COL_Z0
def prism(w, z0, hh):
    return extrude(Face(w), amount=hh).moved(Location((0,0,z0)))
col_out = prism(outer_w, COL_Z0, h); col_in = prism(inner_w, COL_Z0, h)
xmax = max(p[0] for p in thin) + CLR + WALL
zc = (COL_Z0+COL_Z1)/2; ear_x0, ear_x1 = xmax-4, xmax+12; bx=(ear_x0+ear_x1)/2; EAR_Y=12.0
collar = col_out
for sx in (1,-1): collar += Box(ear_x1-ear_x0, 2*EAR_Y, h).moved(Location((sx*bx,0,zc)))
collar -= col_in
for sx in (1,-1): collar -= Cylinder(2.2, 60, rotation=(90,0,0)).moved(Location((sx*bx,0,zc)))
collar -= Box(400, 2*GAP, 100).moved(Location((0,0,zc)))

# ---- camera geometry ----
el = math.radians(CAM_ELEV)
T = Vector(0,0,TARGET_Z)
C = T + Vector(0, CAM_DIST*math.cos(el), CAM_DIST*math.sin(el))
back = (C-T).normalized()
HS = BOARD_W+14; FRONT, LID = 2.5, 3.0; DEPTH = FRONT+POCKET_D+LID
PVZ = 6.0                                   # pivot depth inside head (local z)
pl = Plane(origin=C, x_dir=(1,0,0), z_dir=back)      # local +Y points DOWN/away from gripper
Pv = pl.from_local_coords(Vector(0,0,PVZ))

head = Box(HS, HS, DEPTH, align=(Align.CENTER,Align.CENTER,Align.MIN))
head -= Cylinder(LENS_D/2, FRONT+1, align=(Align.CENTER,Align.CENTER,Align.MIN)).moved(Location((0,0,-0.5)))
pk = BOARD_W+BOARD_CLR
head -= Box(pk, pk, POCKET_D+LID, align=(Align.CENTER,Align.CENTER,Align.MIN)).moved(Location((0,0,FRONT)))
head -= Box(10, HS/2+0.2, 6, align=(Align.CENTER,Align.MIN,Align.MIN)).moved(Location((0,0,FRONT)))   # cable exit (down)
sc = BOARD_W/2+4.5
for sx in (1,-1):
    for sy in (1,-1):
        head -= Cylinder(1.1, 10, align=(Align.CENTER,Align.CENTER,Align.MIN)).moved(Location((sx*sc,sy*sc,FRONT+POCKET_D)))
# pivot + lock screws go into the side walls (x beyond the pocket): M4 pivot at (0,0,PVZ), M3 lock at (0,+LOCK_R,PVZ)
LOCK_R = 17.0
for sx in (1,-1):
    head -= Cylinder(1.7, 12, rotation=(0,90,0)).moved(Location((sx*(pk/2+3.0), 0, PVZ)))          # M4 tap (d3.4)
    head -= Cylinder(1.3, 12, rotation=(0,90,0)).moved(Location((sx*(pk/2+3.0), LOCK_R, PVZ)))      # M3 tap (d2.6)
head_local = head
lid = Box(HS, HS, LID, align=(Align.CENTER,Align.CENTER,Align.MIN))
lid += Box(BOARD_W-4, BOARD_W-4, 1.0, align=(Align.CENTER,Align.CENTER,Align.MAX))
for sx in (1,-1):
    for sy in (1,-1): lid -= Cylinder(1.4, 10).moved(Location((sx*sc,sy*sc,0)))

# ---- yoke: two ears either side of the head + arc slot, joined by a cross bar ----
EAR_T = 5.0; ear_x = HS/2 + 0.6 + EAR_T/2
STEM = 46.0
def ear_local():
    # in head-local coords (x along X, plane YZ-local), build a plate with pivot hole + arc slot
    e = Box(EAR_T, 50, 30).moved(Location((0, STEM/2 - 4, PVZ)))                        # stem from pivot toward +Y(local)
    e += Cylinder(15, EAR_T, rotation=(0,90,0)).moved(Location((0,0,PVZ)))
    e -= Cylinder(2.2, EAR_T+2, rotation=(0,90,0)).moved(Location((0,0,PVZ)))          # pivot hole d4.4
    for a in range(-35, 36, 5):                                                         # arc slot r=LOCK_R, +-35 deg
        yy = LOCK_R*math.cos(math.radians(a)); zz = PVZ + LOCK_R*math.sin(math.radians(a))
        e -= Cylinder(1.7, EAR_T+2, rotation=(0,90,0)).moved(Location((0,yy,zz)))
    return e
ears = Compound([ear_local().moved(Location((sx*ear_x,0,0))) for sx in (1,-1)])
S_local = Vector(0, STEM+14, PVZ)                                                       # end of stem
cross = Box(2*ear_x+EAR_T, 12, 22).moved(Location((0, STEM+10, PVZ)))
yoke_w = (ears + cross).moved(Location(pl))
S = pl.from_local_coords(Vector(0, STEM+10, PVZ))

# ---- arm: post + gusset + diagonal bar to the yoke ----
Y_in = 28.2 + CLR + WALL - 4              # overlap into collar wall
def yz(pts, w): return extrude(Plane.YZ * Polygon(*pts, align=None), amount=w/2, both=True)
post_top = COL_Z1 + 18
post   = yz([(Y_in,COL_Z0),(Y_in+14,COL_Z0),(Y_in+14,post_top),(Y_in,post_top)], ARM_W)
A = Vector(0, Y_in+7, post_top-8)
dvec = S-A; L = dvec.length
bar = Box(ARM_W, 9, L+8).moved(Location(Plane(origin=(A+S)*0.5, x_dir=(1,0,0), z_dir=dvec.normalized())))
arm = post + bar
cable = []
for zz in range(int(COL_Z0)+8, int(post_top)-6, 22): arm -= Box(ARM_W-8, 14, 3).moved(Location((0, Y_in+7, zz)))
front_half = (collar & Box(400,200,100).moved(Location((0,100+GAP,zc)))) + arm + yoke_w
front_half -= col_in
back_half  = (collar & Box(400,200,100).moved(Location((0,-100-GAP,zc))))
for sx in (1,-1):
    back_half -= extrude(Plane.XZ * RegularPolygon(4.04, 6), amount=-3.4).moved(Location((sx*bx, -EAR_Y, zc)))
    front_half -= Cylinder(4.2, 4.0, rotation=(90,0,0)).moved(Location((sx*bx, EAR_Y-2.0, zc)))
test_ring = prism(outer_w, COL_Z0, 6.0) - prism(inner_w, COL_Z0, 6.0)
head_w = head_local.moved(Location(pl))
parts = {"fit_test_ring_6mm": test_ring, "collar_front_with_arm": front_half, "collar_back": back_half,
         "camera_head": head_local, "camera_lid": lid}

def vol(x):
    if x is None: return 0.0
    try: return round(x.volume,2)
    except Exception: return round(sum(s.volume for s in x),2) if len(x) else 0.0
if __name__ == "__main__":
    os.makedirs("out2", exist_ok=True)
    for n,p in parts.items():
        export_stl(p, f"out2/{n}.stl"); print(n, "cm3", round(p.volume/1000,1), "bbox", [round(v,1) for v in p.bounding_box().size])
    print("camera", C, "pivot", Pv, "stem end", S)
    print("overlap with gripper:", vol(front_half.intersect(grip)), vol(back_half.intersect(grip)))
    # check head at nominal + tilt extremes: head vs arm/yoke clash, and view rays vs arm
    for tilt in (-TILT_RANGE, 0, TILT_RANGE):
        hw = head_w.moved(Location((0,0,0)))
        hw = hw.rotate(Axis(Pv, (1,0,0)), tilt)
        clash = vol(hw.intersect(front_half)); gclash = vol(hw.intersect(grip))
        # camera centre after tilt
        Cc = Pv + Rotation(tilt,0,0)*Vector(0,0,0) if False else None
        # rays from rotated camera front centre to fingertip points
        Cfront = pl.from_local_coords(Vector(0,0,0)); rel = Cfront-Pv
        ca, sa = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
        Ct = Pv + Vector(rel.X, rel.Y*ca - rel.Z*sa, rel.Y*sa + rel.Z*ca)
        blocked=0
        for tx in (-20,0,20):
            for tz in (0,16):
                p=Vector(tx,0,tz); d=p-Ct; dn=d.normalized()
                ray=Cylinder(4.0,d.length-14,align=(Align.CENTER,Align.CENTER,Align.MIN)).moved(Location(Plane(origin=Ct+dn*4,x_dir=(1,0,0) if abs(dn.X)<0.9 else (0,1,0),z_dir=dn)))
                if vol(ray.intersect(front_half))>0.5: blocked+=1
        print(f"tilt {tilt:+.0f}: head/arm clash {clash}, head/gripper clash {gclash}, blocked rays {blocked}")
