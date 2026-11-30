"""Flange clamp for SCHUNK Co-act EGP-C 64-N-N-GoFa (ID 1468551) with a mounting pad on the SCHUNK-logo face (+Y).
Frame = SCHUNK STEP frame: Z = gripper axis, robot flange face Z=-149.2, cover top (robot-side) face Z=-144, +Y = logo face. mm."""
import glob, math, os
from build123d import *

# ---------------- PARAMETERS ----------------
Z0, Z1  = -142.0, -114.0     # band height on the wide base (cover top face is at -144)
CLR     = 0.3                # gap to the gripper
WALL    = 5.0
GAP     = 0.8                # split gap each side of Y=0 (lets the bolts squeeze the halves)
EAR_L, EAR_W = 14.0, 20.0    # ear length beyond the band (X), ear width (Y, both halves together)
BOLT_D, NUT_AF, NUT_T = 4.4, 7.0, 3.4      # 4x M4 clamp bolts + nuts
BOLT_Z  = (-135.0, -121.0)
LUG_T   = 3.0                # lugs on the robot-side face
POCKET  = (47.5, 26.0)       # corner pockets d6.45, M3 thread at the bottom (Z ~ -136.6)
SPIGOT_D, SPIGOT_H = 6.1, 6.5
PAD_W, PAD_H, PAD_T = 40.0, 24.0, 10.0     # pad on +Y face
PAD_HOLES = [(-10.0, 0.0), (10.0, 0.0)]    # 2 holes, 20 mm apart (x, z offset from pad centre)
PAD_HOLE_D, PAD_HOLE_DEPTH = 5.6, 9.0      # M4 heat-set insert
# --------------------------------------------
STEP = os.environ.get('SCHUNK_STEP') or glob.glob('/mnt/user-data/uploads/PARTserver*/SOLIDWORKS/*.STEP')[0]
grip = import_step(STEP); cover = grip.solids()[0]

def outline(z):
    sl = Compound(cover.intersect(Box(300,300,0.2).moved(Location((0,0,z)))))
    fa = max(sl.faces(), key=lambda f: f.area)
    return fa.outer_wire().moved(Location((0,0,-fa.center().Z)))
def ring(z0, z1):
    # loft between the real sections at both ends -> follows the slight taper of the base
    wa, wb = outline(z0+0.5), outline(z1-0.5)
    inner = loft([Face(wa.offset_2d(CLR)).moved(Location((0,0,z0))), Face(wb.offset_2d(CLR)).moved(Location((0,0,z1)))])
    outer = loft([Face(wa.offset_2d(CLR+WALL)).moved(Location((0,0,z0))), Face(wb.offset_2d(CLR+WALL)).moved(Location((0,0,z1)))])
    return outer, inner
outer, inner = ring(Z0, Z1)
h = Z1-Z0; zc = (Z0+Z1)/2
xo = outline(Z1-0.5).bounding_box().max.X + CLR + WALL
yo = outline(Z1-0.5).bounding_box().max.Y + CLR + WALL
band = outer
ex = xo - 3 + EAR_L/2
for sx in (1,-1):
    band += Box(EAR_L+3, EAR_W, h).moved(Location((sx*ex, 0, zc)))
# lugs: plates on the robot-side face (Z -144 .. -144-LUG_T) from the band to each corner pocket, + spigot into the pocket
lugs = None
for sx in (1,-1):
    for sy in (1,-1):
        px, py = sx*POCKET[0], sy*POCKET[1]
        p = Box(16, 16, LUG_T).moved(Location((px + sx*4, py + sy*4, -144.0 - LUG_T/2)))
        p += Cylinder(8, LUG_T).moved(Location((px, py, -144.0 - LUG_T/2)))
        p += Box(16, 16, 6).moved(Location((px + sx*7, py + sy*7, -144.0 + 1.0)))     # tie into the band wall
        p += Cylinder(SPIGOT_D/2, SPIGOT_H, align=(Align.CENTER,Align.CENTER,Align.MIN)).moved(Location((px, py, -144.0)))
        p -= Cylinder(1.7, 30).moved(Location((px, py, -140)))                                   # M3 clearance
        p -= Cylinder(3.1, 2.0, align=(Align.CENTER,Align.CENTER,Align.MAX)).moved(Location((px, py, -144.0 - LUG_T + 2.0)))  # head seat
        lugs = p if lugs is None else lugs + p
band += lugs
# pad on +Y
pad_y = yo - 1.0
pad = Box(PAD_W, PAD_T+1, PAD_H, align=(Align.CENTER,Align.MIN,Align.CENTER)).moved(Location((0, pad_y, zc)))
band += pad
band -= inner
band -= grip.solids()[0].moved(Location())   # make sure nothing intrudes into the cover
for hx, hz in PAD_HOLES:
    band -= Cylinder(PAD_HOLE_D/2, PAD_HOLE_DEPTH+0.5, rotation=(90,0,0)).moved(Location((hx, pad_y+PAD_T+1-(PAD_HOLE_DEPTH-0.5)/2, zc+hz)))
# split + bolts
for sx in (1,-1):
    for bz in BOLT_Z:
        band -= Cylinder(BOLT_D/2, 60, rotation=(90,0,0)).moved(Location((sx*ex, 0, bz)))
band -= Box(400, 2*GAP, 200).moved(Location((0,0,zc)))
front = band & Box(400, 200, 200).moved(Location((0, 100+GAP, zc)))
back  = band & Box(400, 200, 200).moved(Location((0, -100-GAP, zc)))
for sx in (1,-1):
    for bz in BOLT_Z:
        back  -= extrude(Plane.XZ * RegularPolygon(NUT_AF/math.sqrt(3), 6), amount=-NUT_T).moved(Location((sx*ex, -EAR_W/2, bz)))
        front -= Cylinder(4.0, 3.0, rotation=(90,0,0)).moved(Location((sx*ex, EAR_W/2-1.5, bz)))
front.label = "clamp_front_with_pad"; back.label = "clamp_back"
parts = {"clamp_front_with_pad": front, "clamp_back": back}

def vol(x):
    if x is None: return 0.0
    try: return round(x.volume,2)
    except Exception: return round(sum(s.volume for s in x),2) if len(x) else 0.0
if __name__ == "__main__":
    out = "outC"; os.makedirs(out, exist_ok=True)
    for n,p in parts.items():
        export_stl(p, f"{out}/{n}.stl"); export_step(p, f"{out}/{n}.step")
        print(n, "cm3", round(p.volume/1000,1), "bbox", [round(v,1) for v in p.bounding_box().size], "solids", len(p.solids()))
    export_step(Compound(children=[front, back], label="flange_clamp_assembly"), f"{out}/flange_clamp_assembly.step")
    print("clash with gripper:", vol(front.intersect(grip)), vol(back.intersect(grip)))
    print("lowest point (robot side) Z:", round(min(front.bounding_box().min.Z, back.bounding_box().min.Z),2), " robot face Z = -149.2")
    print("pad face Y:", round(pad_y+PAD_T+1,1), "pad centre Z:", zc)
