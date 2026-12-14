# Civic Type R (FL5) blockout, step 1. Metres, game scale: 1 stud = 0.28 m, so the A-Chassis wheelbase 10 studs = 2.8 m.
# Origin = DriveSeat. Front = +Y in Blender (FBX export Forward -Z / Up Y turns it into Roblox -Z). +X = car's right.
import bpy, bmesh, math
from mathutils import Vector

ST = 0.28
WB, TRACK, WR, WW = 10 * ST, 5.8 * ST, 1.2 * ST, 1.2 * ST   # 2.8, 1.624, 0.336, 0.336
GROUND = -WR
K = 2.8 / 595            # side photo: wheel centres 595 px apart = our 2.8 m wheelbase
PX0, PY0 = 547.5, 357.5  # side photo: midpoint between wheel centres (= DriveSeat)
FRONT_F = 0.92 / (2.257 - 1.4)  # stretch photo overhangs to 0.92 m front / 0.90 m rear (photo perspective shrinks them)
REAR_F = 0.90 / (2.247 - 1.4)

def side(px, py):
    y = -(px - PX0) * K
    if y > WB / 2: y = WB / 2 + (y - WB / 2) * FRONT_F
    elif y < -WB / 2: y = -WB / 2 + (y + WB / 2) * REAR_F
    return y, (PY0 - py) * K

# ── reset scene ──
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
for c in list(bpy.data.collections): bpy.data.collections.remove(c)
for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)
scn = bpy.context.scene
scn.unit_settings.system, scn.unit_settings.scale_length, scn.unit_settings.length_unit = 'METRIC', 1.0, 'METERS'

def coll(name, parent=None, hide=False):
    c = bpy.data.collections.new(name); (parent or scn.collection).children.link(c)
    c.hide_render = hide
    return c
ROOT = coll("COL_Civic_TypeR")
C_REF, C_BODY, C_WHEELS, C_CUT, C_CAM = (coll("COL_Reference", ROOT), coll("COL_Body", ROOT),
    coll("COL_Wheels_Placeholder", ROOT), coll("COL_Cutters", ROOT, True), coll("COL_PreviewCams", ROOT))

COLORS = {"Body_Paint": (0.62, 0.62, 0.64, 1), "Glass": (0.16, 0.19, 0.22, 1), "Trim_Black": (0.04, 0.04, 0.045, 1),
          "Wing": (0.05, 0.05, 0.055, 1), "Mirrors": (0.05, 0.05, 0.055, 1), "Lights_Front": (0.85, 0.88, 0.92, 1),
          "Lights_Rear": (0.55, 0.06, 0.06, 1), "Wheel": (0.10, 0.10, 0.11, 1)}

def new_obj(name, bm, col, color_key=None):
    me = bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    o.color = COLORS[color_key or name]
    return o

def loft(bm, pts):
    """Closed side profile [(y, z, halfwidth)] → solid, mirrored across X."""
    L = [bm.verts.new((-hw, y, z)) for y, z, hw in pts]
    R = [bm.verts.new((hw, y, z)) for y, z, hw in pts]
    n = len(pts)
    fl, fr = bm.faces.new(L), bm.faces.new(list(reversed(R)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((L[i], R[i], R[j], L[j]))
    bmesh.ops.triangulate(bm, faces=[fl, fr])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

def box(bm, center, size, rot_x=0.0):
    r = bmesh.ops.create_cube(bm, size=1.0)
    m = __import__("mathutils").Matrix
    T = m.Translation(center) @ m.Rotation(rot_x, 4, 'X') @ m.Diagonal((*size, 1))
    bmesh.ops.transform(bm, matrix=T, verts=r["verts"])

def mirror_boxes(bm, center, size, rot_x=0.0):
    for s in (-1, 1): box(bm, (s * center[0], center[1], center[2]), size, rot_x)

# ── Body_Paint: lower body (bumpers, fenders, doors, hatch) + roof skin ──
P = lambda px, py, hw: (*side(px, py), hw)
lower = [
    P(73, 292, 0.66), P(92, 262, 0.80), P(140, 248, 0.94), P(250, 236, 0.975), P(345, 220, 0.99),   # nose → cowl
    P(450, 221, 0.975), P(547, 219, 0.975), P(700, 214, 0.985), P(845, 209, 0.96), P(960, 205, 0.97),  # belt
    P(998, 214, 0.90), P(1003, 245, 0.93), P(1016, 275, 0.93), P(1023, 330, 0.92), P(1012, 368, 0.90),  # tail
    P(980, 385, 0.94), P(845, 392, 0.975), P(700, 392, 0.98), P(547, 392, 0.975), P(400, 392, 0.98),    # floor line
    P(250, 392, 0.975), P(110, 385, 0.88), P(78, 382, 0.70), P(66, 335, 0.66)]
bm = bmesh.new(); loft(bm, lower)
roof = [P(478, 137, 0.62), P(600, 124, 0.645), P(720, 127, 0.645), P(806, 142, 0.60),
        P(806, 146, 0.60), P(720, 131, 0.645), P(600, 128, 0.645), P(478, 141, 0.62)]
loft(bm, roof)
# fender flares: half-discs around each arch, out to the full 7.2-stud width (wide FL5 fenders)
for y in (WB / 2, -WB / 2):
    for sx in (-1, 1):
        ring = [(y + 0.50 * math.cos(a), 0.03 + 0.50 * math.sin(a)) for a in [math.radians(-12 + i * 204 / 16) for i in range(17)]]
        L = [bm.verts.new((sx * 0.90, yy, zz)) for yy, zz in ring]; Rr = [bm.verts.new((sx * 1.008, yy, zz)) for yy, zz in ring]
        bm.faces.new(L); bm.faces.new(list(reversed(Rr)))
        for i in range(len(ring)):
            j = (i + 1) % len(ring); bm.faces.new((L[i], Rr[i], Rr[j], L[j]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
body = new_obj("Body_Paint", bm, C_BODY)

# Wheel-arch cutters (live booleans, cutters kept in COL_Cutters)
for name, y in (("CUT_Arch_F", WB / 2), ("CUT_Arch_R", -WB / 2)):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.40, radius2=0.40, depth=2.4)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(math.pi / 2, 3, 'Y'))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, y, 0.03))
    cut = new_obj(name, bm, C_CUT, "Wheel"); cut.display_type = 'WIRE'; cut.hide_render = True
    mod = body.modifiers.new(name, 'BOOLEAN'); mod.operation, mod.object, mod.solver = 'DIFFERENCE', cut, 'EXACT'
    mod.use_self, mod.use_hole_tolerant = True, True  # body + overlapping flares in one mesh

# ── Glass: whole glasshouse (windscreen, side windows, rear glass) ──
glass_pts = [P(350, 223, 0.86), P(485, 141, 0.62), P(600, 128, 0.64), P(720, 131, 0.64), P(800, 146, 0.60),
             P(880, 172, 0.70), P(958, 206, 0.80), P(845, 212, 0.95), P(700, 217, 0.93), P(547, 222, 0.925),
             P(450, 224, 0.92)]
bm = bmesh.new(); loft(bm, glass_pts); new_obj("Glass", bm, C_BODY)

# ── Trim_Black: splitter, grilles, hood-scoop slot, side skirts, diffuser, triple exhaust ──
bm = bmesh.new()
box(bm, (0, 2.13, -0.215), (1.50, 0.34, 0.035))           # front splitter
box(bm, (0, 2.28, -0.07), (1.00, 0.08, 0.20))             # lower grille
box(bm, (0, 2.205, 0.30), (0.95, 0.10, 0.09))             # upper grille between the headlights
box(bm, (0, 1.68, 0.555), (0.62, 0.10, 0.035), -0.08)     # hood scoop slot
mirror_boxes(bm, (0.99, 0.0, -0.155), (0.05, 1.98, 0.07)) # side skirts
box(bm, (0, -2.17, -0.12), (1.45, 0.26, 0.12))            # rear diffuser
for x in (-0.13, 0.0, 0.13):                              # triple centre exhaust
    r = bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.045, radius2=0.045, depth=0.12)
    bmesh.ops.rotate(bm, verts=r["verts"], cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(math.pi / 2, 3, 'X'))
    bmesh.ops.translate(bm, verts=r["verts"], vec=(x, -2.33, -0.11))
new_obj("Trim_Black", bm, C_BODY)

# ── Wing: swan-neck stands from the hatch deck + one plane ──
bm = bmesh.new()
mirror_boxes(bm, (0.50, -1.93, 0.83), (0.03, 0.16, 0.24), 0.35)   # swan-neck stands (blockout: straight)
box(bm, (0, -2.02, 0.955), (1.62, 0.36, 0.035), -0.10)           # wing plane
mirror_boxes(bm, (0.81, -2.02, 0.95), (0.02, 0.36, 0.08))         # end plates
new_obj("Wing", bm, C_BODY)

# ── Mirrors ──
bm = bmesh.new()
mirror_boxes(bm, (1.04, 0.66, 0.69), (0.17, 0.09, 0.12))
mirror_boxes(bm, (0.95, 0.70, 0.66), (0.10, 0.05, 0.04))          # stalk
new_obj("Mirrors", bm, C_BODY)

# ── Lights ──
bm = bmesh.new(); mirror_boxes(bm, (0.56, 2.16, 0.405), (0.44, 0.16, 0.07)); new_obj("Lights_Front", bm, C_BODY)
bm = bmesh.new()
mirror_boxes(bm, (0.72, -2.12, 0.60), (0.40, 0.12, 0.11))
box(bm, (0, -2.155, 0.645), (1.05, 0.06, 0.03))                   # light bar across the hatch
new_obj("Lights_Rear", bm, C_BODY)

# ── Placeholder wheels at the exact A-Chassis positions ──
for name, sx, sy in (("Wheel_FL", -1, 1), ("Wheel_FR", 1, 1), ("Wheel_RL", -1, -1), ("Wheel_RR", 1, -1)):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=WR, radius2=WR, depth=WW)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(math.pi / 2, 3, 'Y'))
    o = new_obj(name, bm, C_WHEELS, "Wheel"); o.location = (sx * TRACK / 2, sy * WB / 2, 0)

seat = bpy.data.objects.new("DriveSeat_Origin", None); seat.empty_display_type = 'ARROWS'; seat.empty_display_size = 0.5
ROOT.objects.link(seat)
bpy.context.view_layer.update()

# report
import numpy as np
def bounds(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    a = np.array(pts); return a.min(0), a.max(0)
car = [o for o in C_BODY.objects]
lo, hi = bounds(car)
print("BODY BOUNDS m  x %.3f..%.3f  y %.3f..%.3f  z %.3f..%.3f" % (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
size = hi - lo
print("SIZE m  W %.3f  L %.3f  H(from ground) %.3f" % (size[0], size[1], hi[2] - GROUND))
lo2, hi2 = bounds([body])
print("BODY_PAINT studs  W %.2f  L %.2f  H %.2f" % ((hi2[0]-lo2[0]) / ST, (hi2[1]-lo2[1]) / ST, (hi2[2]-GROUND) / ST))
print("OBJECTS", sorted(o.name for o in bpy.data.objects))
