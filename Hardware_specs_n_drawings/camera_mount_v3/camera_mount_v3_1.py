"""Camera boom v3 for SCHUNK Co-act EGP-C 64-N-N-GoFa (ID 1468551): v1 base collar + shorter shaft +
serrated, bolt-clamped tilt joint.  Frame = SCHUNK STEP frame (Z gripper axis, robot flange Z=-149.2, fingertips ~+16,
fingers open along X, +Y = type-plate side).  mm."""
import glob, math, os
from build123d import *

# ---------------- PARAMETERS ----------------
CAM_DIST  = 100.0      # camera front -> fingertips (nominal)
CAM_ELEV  = 28.0       # nominal view angle above horizontal (deg)
TILT_RANGE= 30.0       # head can be re-set by +-this, in 15 deg clicks (serrations)
TARGET_Z  = 8.0
BOARD_W   = 38.0       # OV9732 board 38 x 38 x 1.6 (from the OV9732 STEP; also fits the Kamerahead pocket)
BOARD_CLR = 0.6; POCKET_D = 12.0; LENS_D = 15.0
HOLE_PITCH = 28.0      # OV9732 board holes (measured from the Kamerahead model)
WALL = 7.0; CLR = 0.35; GAP = 0.8
COL_Z0, COL_Z1 = -139.0, -115.0   # collar on the wide base (as v1)
ARM_W = 26.0
BAR_T = 13.0           # diagonal bar thickness (was 9)
BRACE_L, BRACE_DROP = 30.0, 30.0
POST_TOP = 20.0
# tilt joint
SIDE = 10.0            # head side-wall thickness (holds the pivot bolt)
G = 1.0                # free gap between each ear and the head when the bolt is loose
EAR_T = 4.5            # ear thickness (flexes ~1 mm when the bolt is tightened)
RIB_H, GROOVE_D, N_RIB = 0.6, 0.9, 24
# --------------------------------------------
STEP = os.environ.get('SCHUNK_STEP') or glob.glob('/mnt/user-data/uploads/PARTserver*/SOLIDWORKS/*.STEP')[0]
grip = import_step(STEP); cover = grip.solids()[0]

slab = Compound(cover.intersect(Box(300,300,0.2).moved(Location((0,0,-115.0)))))
face = [x for x in slab.faces() if x.area>9000][0]
ow = face.outer_wire()
inner_w = ow.offset_2d(CLR); outer_w = ow.offset_2d(CLR+WALL)
h = COL_Z1-COL_Z0
def prism(w, z0, hh): return extrude(Face(w).moved(Location((0,0,115.0))), amount=hh).moved(Location((0,0,z0)))
col_out = prism(outer_w, COL_Z0, h); col_in = prism(inner_w, COL_Z0, h)
xmax = face.bounding_box().max.X + CLR + WALL
zc = (COL_Z0+COL_Z1)/2; ear_x0, ear_x1 = xmax-4, xmax+12; bx=(ear_x0+ear_x1)/2; EAR_Y=12.0
collar = col_out
for sx in (1,-1): collar += Box(ear_x1-ear_x0, 2*EAR_Y, h).moved(Location((sx*bx,0,zc)))
collar -= col_in
for sx in (1,-1): collar -= Cylinder(2.2, 60, rotation=(90,0,0)).moved(Location((sx*bx,0,zc)))
collar -= Box(400, 2*GAP, 100).moved(Location((0,0,zc)))

# ---- camera / head ----
el = math.radians(CAM_ELEV)
T = Vector(0,0,TARGET_Z)
C = T + Vector(0, CAM_DIST*math.cos(el), CAM_DIST*math.sin(el))
back = (C-T).normalized()
pk = BOARD_W+BOARD_CLR
HS = pk + 2*SIDE
FRONT, LID = 3.0, 3.0; DEPTH = FRONT+POCKET_D+LID
pl = Plane(origin=C, x_dir=(1,0,0), z_dir=back)       # local +Y = down / away from gripper
PY = -(pk/2 + SIDE/2); PZ = DEPTH/2                    # pivot axis (along X) in the top side-band
head = Box(HS, HS, DEPTH, align=(Align.CENTER,Align.CENTER,Align.MIN))
head -= Cylinder(LENS_D/2, FRONT+1, align=(Align.CENTER,Align.CENTER,Align.MIN)).moved(Location((0,0,-0.5)))
head -= Box(pk, pk, POCKET_D+LID, align=(Align.CENTER,Align.CENTER,Align.MIN)).moved(Location((0,0,FRONT)))
head -= Box(10, HS/2+0.2, 6, align=(Align.CENTER,Align.MIN,Align.MIN)).moved(Location((0,0,FRONT+POCKET_D-6)))   # cable exit (down, at the back)
BOSS_H = 4.0           # lens holder base is 3.7 mm tall -> 0.3 mm clearance to the front wall
for hx in (1,-1):
    for hy in (1,-1):
        bp = (hx*HOLE_PITCH/2, hy*HOLE_PITCH/2, FRONT)
        head += Cylinder(3.0, BOSS_H, align=(Align.CENTER,Align.CENTER,Align.MIN)).moved(Location(bp))
        head -= Cylinder(0.9, BOSS_H+1.0, align=(Align.CENTER,Align.CENTER,Align.MIN)).moved(Location(bp))   # M2 pilot d1.8
head -= Cylinder(LENS_D/2, FRONT+BOSS_H+1, align=(Align.CENTER,Align.CENTER,Align.MIN)).moved(Location((0,0,-0.5)))
sc = pk/2 + SIDE/2
for sx in (1,-1):
    for sy in (1,-1):
        if sy*sc > 0 or True:
            head -= Cylinder(1.1, 10, align=(Align.CENTER,Align.CENTER,Align.MIN)).moved(Location((sx*sc,sy*sc,FRONT+POCKET_D)))
head -= Cylinder(2.3, HS+2, rotation=(0,90,0)).moved(Location((0,PY,PZ)))     # pivot bolt hole d4.6
ear_in = HS/2 + G                       # inner face of ear (from centre)
def rib(angle, h, w, r0, r1, x, grow=0.0):
    b = Box(h+grow, w+grow, r1-r0)
    b = b.moved(Location((0, 0, (r0+r1)/2)))
    b = b.rotate(Axis.X, angle)
    return b.moved(Location((x, PY, PZ)))
for sx in (1,-1):                       # grooves in the head side faces
    for k in range(N_RIB):
        head -= rib(k*360/N_RIB, GROOVE_D*2, 2.5, 5.5, 11.0, sx*(HS/2))
head_local = head
lid = Box(HS, HS, LID, align=(Align.CENTER,Align.CENTER,Align.MIN))
for sx in (1,-1):
    for sy in (1,-1): lid -= Cylinder(1.4, 10).moved(Location((sx*sc,sy*sc,0)))

# ---- yoke (flexible ears) ----
YC = HS/2 + 14                          # cross bar centre (local y)
def ear(sx):
    xc = sx*(ear_in + EAR_T/2)
    e = Box(EAR_T, (YC+6)-(PY-12), 24).moved(Location((xc, ((YC+6)+(PY-12))/2, PZ)))
    e += Cylinder(12, EAR_T, rotation=(0,90,0)).moved(Location((xc,PY,PZ)))
    # outer boss for bolt head / nut
    e += Cylinder(8, 4.0, rotation=(0,90,0)).moved(Location((sx*(ear_in+EAR_T+2.0),PY,PZ)))
    e -= Cylinder(2.3, 20, rotation=(0,90,0)).moved(Location((xc,PY,PZ)))
    if sx == -1:
        e -= extrude(Plane.YZ.offset(0) * RegularPolygon(4.1, 6), amount=3.4).moved(Location((-(ear_in+EAR_T+4.0),PY,PZ)))  # nut trap (left boss)
    for k in range(N_RIB):              # ribs on the inner face, pointing toward the head
        e += rib(k*360/N_RIB, RIB_H*2, 2.0, 5.5, 11.0, sx*(ear_in + 0.0) - sx*0.0 + 0.0 - sx*RIB_H*0 ).moved(Location((0,0,0)))
    return e
ears = Compound([ear(1), ear(-1)])
cross = Box(2*(ear_in+EAR_T), 12, 24).moved(Location((0, YC, PZ)))
yoke_local = ears + cross
yoke_w = yoke_local.moved(Location(pl))
S = pl.from_local_coords(Vector(0, YC, PZ))

# ---- arm ----
Y_in = 45.0
def yz(pts, w): return extrude(Plane.YZ * Polygon(*pts, align=None), amount=w/2, both=True)
PD = 18.0
post   = yz([(Y_in,COL_Z0),(Y_in+PD,COL_Z0),(Y_in+PD,POST_TOP),(Y_in,POST_TOP)], ARM_W)
gusset = yz([(Y_in+PD,COL_Z0),(Y_in+PD+26,COL_Z0),(Y_in+PD,COL_Z0+36)], ARM_W)
A = Vector(0, Y_in+PD/2, POST_TOP-8)
dvec = S-A; L = dvec.length
bar = Box(ARM_W, BAR_T, L+8).moved(Location(Plane(origin=(A+S)*0.5, x_dir=(1,0,0), z_dir=dvec.normalized())))
ang = math.degrees(math.atan2(dvec.Z, dvec.Y))
# elbow: round knuckle + brace triangle under the bar (outside face of the post)
knuckle = Cylinder(PD/2+2, ARM_W, rotation=(0,90,0)).moved(Location(A))
u = Vector(0, dvec.Y, dvec.Z).normalized()
p_bar = A + u*BRACE_L
brace = yz([(Y_in+PD-1, A.Z-BRACE_DROP), (Y_in+PD-1, A.Z), (p_bar.Y, p_bar.Z - BAR_T/2/max(u.Y,0.3))], ARM_W)
arm = post + gusset + bar + knuckle + brace
for zz in range(-120, int(POST_TOP)-40, 28): arm -= Box(ARM_W-8, 14, 3).moved(Location((0, Y_in+PD/2, zz)))
front_half = (collar & Box(400,200,100).moved(Location((0,100+GAP,zc)))) + arm + yoke_w
front_half -= col_in
back_half  = (collar & Box(400,200,100).moved(Location((0,-100-GAP,zc))))
for sx in (1,-1):
    back_half -= extrude(Plane.XZ * RegularPolygon(4.04, 6), amount=-3.4).moved(Location((sx*bx, -EAR_Y, zc)))
    front_half -= Cylinder(4.2, 4.0, rotation=(90,0,0)).moved(Location((sx*bx, EAR_Y-2.0, zc)))
test_ring = prism(outer_w, COL_Z0, 6.0) - prism(inner_w, COL_Z0, 6.0)
head_w = head_local.moved(Location(pl))
lens_dummy = Cylinder(7.0, 9.0, align=(Align.CENTER,Align.CENTER,Align.MAX)).moved(Location((0,0,FRONT+BOSS_H-14.7+9.0)))
head_chk_w = (head_local + lens_dummy).moved(Location(pl))
parts = {"fit_test_ring_6mm": test_ring, "collar_front_with_arm": front_half, "collar_back": back_half,
         "camera_head": head_local, "camera_lid": lid}
def vol(x):
    if x is None: return 0.0
    try: return round(x.volume,2)
    except Exception: return round(sum(s.volume for s in x),2) if len(x) else 0.0
if __name__ == "__main__":
    os.makedirs("out31", exist_ok=True)
    print("HS", HS, "lens tip local z", FRONT+BOSS_H-14.7)
    for n,p in parts.items():
        export_stl(p, f"out31/{n}.stl"); print(n, "cm3", round(p.volume/1000,1), "bbox", [round(v,1) for v in p.bounding_box().size])
    print("camera", C, "S", S, "bar length", round(L,1))
    print("overlap with gripper:", vol(front_half.intersect(grip)), vol(back_half.intersect(grip)))
    Pv = pl.from_local_coords(Vector(0,PY,PZ)); Cf = pl.from_local_coords(Vector(0,0,0))
    for tilt in (-TILT_RANGE, 0, TILT_RANGE):
        hw = head_chk_w.rotate(Axis(Pv,(1,0,0)), tilt)
        ca, sa = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)); rel=Cf-Pv
        Ct = Pv + Vector(rel.X, rel.Y*ca-rel.Z*sa, rel.Y*sa+rel.Z*ca)
        blocked=0
        for tx in (-20,0,20):
            for tz in (0,16):
                p=Vector(tx,0,tz); d=p-Ct; dn=d.normalized()
                ray=Cylinder(4.0,d.length-14,align=(Align.CENTER,Align.CENTER,Align.MIN)).moved(Location(Plane(origin=Ct+dn*4,x_dir=(1,0,0) if abs(dn.X)<0.9 else (0,1,0),z_dir=dn)))
                if vol(ray.intersect(front_half))>0.5: blocked+=1
        print(f"tilt {tilt:+.0f}: head/arm {vol(hw.intersect(front_half-ears.moved(Location(pl)) if False else arm)) }, head/gripper {vol(hw.intersect(grip))}, blocked rays {blocked}, camera at Y={Ct.Y:.0f} Z={Ct.Z:.0f}")
