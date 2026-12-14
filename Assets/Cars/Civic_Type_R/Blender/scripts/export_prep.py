# Civic Type R step 4: export prep. Opens Civic_Type_R_detail.blend, then
#  - cuts the 4 doors and the tailgate out along the seam lines (bisect, then separate), each with its window glass and
#    black trim (handle) as its own one-material part, origin on the hinge line;
#  - splits every multi-material object so each exported MeshPart has ONE material;
#  - splits the taillights into brake (TaillightL/R) and reverse (ReverseL/R);
#  - saves Civic_Type_R_export.blend (the detail .blend is untouched).
# Axes here: metres, front +Y, right +X, up +Z, origin = DriveSeat. The FBX export turns front into -Z (Roblox).
import bpy, bmesh, os
from mathutils import Vector

BL = os.path.dirname(bpy.data.filepath)  # run: blender -b Civic_Type_R_detail.blend --python scripts/export_prep.py
O = bpy.data.objects
out = []

def lerp_line(p, q, z):  # y on the line through (y,z) points p, q at height z
    return p[0] + (q[0] - p[0]) * (z - p[1]) / (q[1] - p[1])

# Door seams (same points as detail.py side_line), as straight cut lines.
FRONT = ((0.43, -0.02), (0.47, 0.64))     # front door front edge = front hinge line
MID = ((-0.25, -0.02), (-0.27, 0.66))     # between the doors = rear hinge line
REAR_A = ((-0.985, -0.02), (-1.0, 0.30))  # rear door rear edge, lower (vertical)
REAR_B = ((-1.0, 0.30), (-1.31, 0.685))   # rear door rear edge along the C-pillar
Z_BOT, Z_TOP, Z_BELT = -0.02, 1.03, 0.645    # top = just under the roof (side glass reaches z 1.01)
Y_TG = -1.19                               # tailgate top edge = hinge (roof rear edge)

def y_front(z): return lerp_line(*FRONT, min(z, 0.64))
def y_mid(z): return lerp_line(*MID, min(z, 0.66))
def y_rear(z):
    if z <= 0.30: return lerp_line(*REAR_A, z)
    if z <= 0.685: return lerp_line(*REAR_B, z)
    return -1.31

def plane_yz(p, q):  # plane containing the X axis and the (y,z) line p-q
    d = Vector((0, q[0] - p[0], q[1] - p[1])).normalized()
    return Vector((0, p[0], p[1])), Vector((0, -d.z, d.y))

def bisect(o, planes, region):
    bm = bmesh.new(); bm.from_mesh(o.data)
    for co, no in planes:
        geom = [f for f in bm.faces if region(f.calc_center_median())]
        geom = list({e for f in geom for e in f.edges}) + list({v for f in geom for v in f.verts}) + geom
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no)
    bm.to_mesh(o.data); bm.free()

def split(src, name, pred):
    """Move the faces of src where pred(center, normal, material_index) into a new object `name`."""
    me = src.data.copy(); me.name = name
    new = src.copy(); new.data = me; new.name = name
    for c in src.users_collection: c.objects.link(new)
    for obj, keep in ((new, True), (src, False)):
        bm = bmesh.new(); bm.from_mesh(obj.data)
        kill = [f for f in bm.faces if pred(f.calc_center_median(), f.normal, f.material_index) != keep]
        bmesh.ops.delete(bm, geom=kill, context='FACES')
        bm.to_mesh(obj.data); bm.free()
    return new

def single_material(o):
    idx = {p.material_index for p in o.data.polygons}
    assert len(idx) <= 1, (o.name, idx)
    k = idx.pop() if idx else 0
    m = o.data.materials[k]
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.material_index = 0   # set after clear (clear resets the indices)

def set_origin(o, at):
    at = Vector(at); o.data.transform(__import__("mathutils").Matrix.Translation(o.location - at)); o.location = at

# ── Cut lines ──
side = lambda c: abs(c.x) > 0.40 and Z_BOT - 0.05 < c.z < Z_TOP + 0.05
door_planes = [plane_yz(*FRONT), plane_yz(*MID), plane_yz(*REAR_A), plane_yz(*REAR_B),
               (Vector((0, -1.31, 0)), Vector((0, 1, 0))),
               (Vector((0, 0, Z_BOT)), Vector((0, 0, 1))), (Vector((0, 0, Z_TOP)), Vector((0, 0, 1)))]
rear = lambda c: c.y < -1.10 and c.z > 0.25
tg_planes = [(Vector((0, 0, z)), Vector((0, 0, 1))) for z in (0.318, 0.55, 0.62)] + \
            [(Vector((x, 0, 0)), Vector((1, 0, 0))) for x in (-0.62, -0.42, -0.40, 0.40, 0.42, 0.62)] + \
            [(Vector((0, Y_TG, 0)), Vector((0, 1, 0)))]
for n in ("Body_Paint", "Glass", "Trim_Black"):
    bisect(O[n], door_planes, side)
    bisect(O[n], tg_planes, rear)

# ── Doors ──
def in_door(c, n, front):
    if abs(n.x) < 0.30 or abs(c.x) < 0.45 or not (Z_BOT < c.z < Z_TOP): return False
    if front:
        yf = y_front(c.z) if c.z < Z_BELT else 0.95     # above the belt the window frame runs up the A-pillar
        return y_mid(c.z) < c.y < yf
    return y_rear(c.z) < c.y < y_mid(c.z)

DOORS = {}
for wn, sx, front in (("FL", -1, True), ("FR", 1, True), ("RL", -1, False), ("RR", 1, False)):
    pred = lambda c, n, mi, sx=sx, front=front: c.x * sx > 0 and in_door(c, n, front)
    parts = [split(O["Body_Paint"], "Door_" + wn, pred),
             split(O["Glass"], "Door_%s_Glass" % wn, pred),
             split(O["Trim_Black"], "Door_%s_Trim" % wn, lambda c, n, mi, p=pred: mi == 0 and p(c, n, mi))]
    xs = [abs(v.co.x) for v in parts[0].data.vertices]
    hy = y_front(0.30) if front else y_mid(0.30)
    hinge = (sx * (max(xs) if xs else 0.94), hy, 0.30)           # vertical hinge line on the door's front edge
    for p in parts: set_origin(p, hinge)
    DOORS[wn] = (parts, hinge)

# ── Tailgate (rear glass, panel between the taillights, rear wiper, wing, light bar, rear plate) ──
def in_tg(c, n):
    if c.y > Y_TG or c.y < -2.45: return False
    if c.z > 0.62: return abs(c.x) < 0.62 and (n.y < -0.25 or n.z > 0.40)
    if c.z > 0.55: return abs(c.x) < 0.42 and n.y < -0.25
    if c.z > 0.318: return abs(c.x) < 0.40 and n.y < -0.25
    return False
tg = [split(O["Body_Paint"], "Tailgate", lambda c, n, mi: in_tg(c, n)),
      split(O["Glass"], "Tailgate_Glass", lambda c, n, mi: in_tg(c, n) and c.z > 0.62),
      split(O["Trim_Black"], "Tailgate_Trim", lambda c, n, mi: mi == 0 and in_tg(c, n)),
      split(O["Plates"], "Tailgate_Plate", lambda c, n, mi: c.y < 0),
      split(O["Lights_Rear"], "Tailgate_LightBar", lambda c, n, mi: abs(c.x) < 0.415 and c.z > 0.58)]
wing = O["Wing"]                                               # the wing rides on the hatch: join it to its trim
bm = bmesh.new(); bm.from_mesh(tg[2].data); bm.from_mesh(wing.data); bm.to_mesh(tg[2].data); bm.free()
bpy.data.objects.remove(wing)
hz = max(v.co.z for v in tg[0].data.vertices if v.co.y > Y_TG - 0.03)
TG_HINGE = (0.0, Y_TG, hz)
for p in tg: set_origin(p, TG_HINGE)

# ── One material per part ──
tb = O["Trim_Black"]
split(tb, "Trim_Grille", lambda c, n, mi: mi == 1)
lf = O["Lights_Front"]
split(lf, "Light_DRL", lambda c, n, mi: mi == 1)
split(lf, "Light_Inner", lambda c, n, mi: mi == 2)
split(lf, "HeadlightR", lambda c, n, mi: c.x > 0)
lf.name = lf.data.name = "HeadlightL"
lr = O["Lights_Rear"]
split(lr, "Light_Reflectors", lambda c, n, mi: c.z < 0.25)
split(lr, "ReverseL", lambda c, n, mi: -0.54 < c.x < 0)
split(lr, "ReverseR", lambda c, n, mi: 0 < c.x < 0.54)
split(lr, "TaillightR", lambda c, n, mi: c.x > 0)
lr.name = lr.data.name = "TaillightL"
rev = bpy.data.materials.get("Reverse_White") or bpy.data.materials.new("Reverse_White")
rev.diffuse_color = (0.95, 0.95, 0.95, 1)
if rev.node_tree is None or "Principled BSDF" not in rev.node_tree.nodes: pass
else: rev.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.95, 0.95, 0.95, 1)
for n in ("ReverseL", "ReverseR"): O[n].data.materials[0] = rev

EXPORT = [o for o in O if o.type == 'MESH' and not o.name.startswith(("REF_", "PREVIEW_", "CUT_"))]
for o in EXPORT:
    single_material(o)
    assert o.rotation_euler.to_quaternion().angle < 1e-6 and tuple(o.scale) == (1, 1, 1), o.name  # nothing to apply
    o.data.validate()
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    assert tris < 20000, (o.name, tris)
    out.append("%-18s tris=%5d mat=%-16s origin=(%.3f, %.3f, %.3f)" % (o.name, tris, o.data.materials[0].name, *o.location))
out.append("TOTAL parts=%d tris=%d" % (len(EXPORT), sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in EXPORT)))
for o in EXPORT:
    if not o.data.polygons: out.append("EMPTY " + o.name)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BL, "Civic_Type_R_export.blend"), copy=False)
print("\n".join(out))
