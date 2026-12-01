"""Flange clamp v2 for SCHUNK Co-act EGP-C 64-N-N-GoFa (ID 1468551). Clean rebuild:
inner profile = convex envelope of the real gripper sections over the band height (straight extrusion, no boolean with the gripper).
Frame = SCHUNK STEP frame: Z = gripper axis, robot flange face Z=-149.2, cover robot-side face Z=-144, +Y = SCHUNK-logo face. mm."""
import glob, math, os
import numpy as np
from build123d import *

# ---------------- PARAMETERS ----------------
Z_TOP, Z_BOT = -147.0, -115.0   # band runs from the lug top (robot side) to just below the base step
LUG_T   = 3.0                   # lug plates: Z -147 .. -144 (on the robot-side face)
CLR     = 0.4
WALL    = 5.0
GAP     = 0.8                   # split gap each side of Y=0
EAR_L, EAR_W = 14.0, 20.0
BOLT_D, NUT_AF, NUT_T = 4.4, 7.3, 3.6     # 7.3 AF: printed hex pocket for a 7.0 mm M4 nut
BOLT_Z  = (-138.0, -123.0)
POCKET  = (47.5, 26.0)          # corner pockets on the robot-side face (d6.45, M3 at the bottom)
SPIGOT_D, SPIGOT_H = 6.0, 5.0
LUG_W   = 14.0
PAD_W, PAD_H, PAD_T = 40.0, 24.0, 10.0
PAD_HOLES = [(-10.0, 0.0), (10.0, 0.0)]
PAD_HOLE_D, PAD_HOLE_DEPTH = 5.6, 9.0
# --------------------------------------------
STEP = os.environ.get('SCHUNK_STEP') or glob.glob('/mnt/user-data/uploads/PARTserver*/SOLIDWORKS/*.STEP')[0]
grip = import_step(STEP); cover = grip.solids()[0]

def hull2d(P):
    P = sorted(set(P))
    cr = lambda o,a,b: (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lo, up = [], []
    for p in P:
        while len(lo)>=2 and cr(lo[-2],lo[-1],p)<=0: lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up)>=2 and cr(up[-2],up[-1],p)<=0: up.pop()
        up.append(p)
    return lo[:-1]+up[:-1]
def section_pts(z0, z1, n=3):
    P = []
    for z in np.linspace(z0, z1, n):
        sl = cover.intersect(Box(300,300,0.05).moved(Location((0,0,z))))
        if sl is None: continue
        for e in Compound(sl).edges():
            for t in np.linspace(0,1,12):
                p = e.position_at(t); P.append((round(p.X,2), round(p.Y,2)))
    return P
def hull_wire(P, off):
    H = hull2d(P); thin = [H[0]]
    for p in H[1:]:
        if math.dist(p, thin[-1]) > 1.0: thin.append(p)
    return Polygon(*thin, align=None).faces()[0].outer_wire().offset_2d(off, kind=Kind.ARC)
SLICE = 1.0
hb = Z_BOT - Z_TOP
all_pts = []
inner = None
z = -144.0 + 0.05
slices = []
while z < Z_BOT - 1e-6:
    z1 = min(z + SLICE, Z_BOT)
    P = section_pts(z, z1); all_pts += P
    slices.append((z, z1, P)); z = z1
for (z0, z1, P) in slices:
    pr = extrude(Face(hull_wire(P, CLR)), amount=(z1-z0)+0.02).moved(Location((0,0,z0-0.01)))
    inner = pr if inner is None else inner + pr
# robot-side part of the band (Z_TOP..-144): same as the first slice
pr = extrude(Face(hull_wire(slices[0][2], CLR)), amount=(-144.0+0.06)-Z_TOP).moved(Location((0,0,Z_TOP)))
inner = inner + pr
env_all = hull_wire(all_pts, 0.0)
outer_w = env_all.offset_2d(CLR+WALL, kind=Kind.ARC)
def prism(w): return extrude(Face(w), amount=hb).moved(Location((0,0,Z_TOP)))
outer = prism(outer_w)
zc = (Z_TOP+Z_BOT)/2
bb = outer_w.bounding_box(); xo, yo = bb.max.X, bb.max.Y

body = outer
ex = xo - 4 + EAR_L/2
for sx in (1,-1):
    body += Box(EAR_L+4, EAR_W, hb).moved(Location((sx*ex, 0, zc)))
body += Box(PAD_W, PAD_T+2, PAD_H, align=(Align.CENTER,Align.MIN,Align.CENTER)).moved(Location((0, yo-2, zc)))
body -= inner
# lugs: flat plates in Z_TOP..Z_TOP+LUG_T, from the band wall inward over each corner pocket
for sx in (1,-1):
    for sy in (1,-1):
        px, py = sx*POCKET[0], sy*POCKET[1]
        # plate runs diagonally from the pocket outward to the band (corner direction)
        d = Vector(sx*1.0, sy*0.55, 0).normalized()
        L = 26.0
        plate = Box(L, LUG_W, LUG_T).moved(Location(Plane(origin=Vector(px,py,Z_TOP+LUG_T/2) + d*(L/2-LUG_W/2+2), x_dir=d, z_dir=(0,0,1))))
        plate += Cylinder(LUG_W/2, LUG_T).moved(Location((px, py, Z_TOP+LUG_T/2)))
        body += plate & outer          # trim the lug to the band's outer outline
        body -= Cylinder(1.7, 40).moved(Location((px, py, -140)))                                     # M3 clearance
# keep the lug plates out of the space above the robot-side face (nothing may pass Z_TOP)
for hx, hz in PAD_HOLES:
    body -= Cylinder(PAD_HOLE_D/2, PAD_HOLE_DEPTH*2, rotation=(90,0,0)).moved(Location((hx, yo+PAD_T, zc+hz)))
for sx in (1,-1):
    for bz in BOLT_Z:
        body -= Cylinder(BOLT_D/2, 60, rotation=(90,0,0)).moved(Location((sx*ex, 0, bz)))
body -= Box(400, 2*GAP, 200).moved(Location((0,0,zc)))
front = body & Box(400, 200, 200).moved(Location((0, 100+GAP, zc)))
back  = body & Box(400, 200, 200).moved(Location((0, -100-GAP, zc)))
for sx in (1,-1):
    for bz in BOLT_Z:
        back  -= Box(NUT_AF/math.cos(math.radians(30)), NUT_T+0.01, NUT_AF).moved(Location((sx*ex, -EAR_W/2 + NUT_T/2 - 0.005, bz))) if False else \
                 extrude(Plane(origin=(sx*ex, -EAR_W/2, bz), x_dir=(1,0,0), z_dir=(0,1,0)) * RegularPolygon(NUT_AF/math.sqrt(3), 6), amount=NUT_T)
        front -= Cylinder(4.2, 3.0, rotation=(90,0,0)).moved(Location((sx*ex, EAR_W/2 - 1.5, bz)))
parts = {"clamp_front_with_pad": front, "clamp_back": back}

def vol(x):
    if x is None: return 0.0
    try: return round(x.volume,3)
    except Exception: return round(sum(s.volume for s in x),3) if len(x) else 0.0
if __name__ == "__main__":
    out = "outC3"; os.makedirs(out, exist_ok=True)
    for n,p in parts.items():
        p.label = n
        export_stl(p, f"{out}/{n}.stl"); export_step(p, f"{out}/{n}.step")
        print(n, "cm3", round(p.volume/1000,1), "bbox", [round(v,1) for v in p.bounding_box().size], "solids", len(p.solids()))
    export_step(Compound(children=[front, back], label="flange_clamp_v3_assembly"), f"{out}/flange_clamp_v3_assembly.step")
    print("REAL clash with the whole gripper (no subtraction was done):", vol(front.intersect(grip)), vol(back.intersect(grip)))
    print("closest approach to robot face: part min Z", round(min(front.bounding_box().min.Z, back.bounding_box().min.Z),2), "(robot face -149.2)")
