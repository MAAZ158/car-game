# Civic Type R (FL5) step 3: fixes + details + wheels + materials + simple interior (built on the step-2 shape pass).
# Step 2 header: Same scale/axes/names as step 1 (build.py):
# metres, 1 stud = 0.28 m, origin = DriveSeat, front = +Y, right = +X, ground z = -0.336.
# The body is one smooth shell lofted through cross-sections (hood → windscreen → roof → rear glass → hatch in one
# flow). Each face is tagged paint / glass / black, the arches are cut, then the shell is split into Body_Paint,
# Glass and Trim_Black. Lights, grilles, intake, diffuser etc. are projected onto the shell surface.
import bpy, bmesh, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ST = 0.28
WB, TRACK, WR, WW = 10 * ST, 5.8 * ST, 1.2 * ST, 1.2 * ST
GROUND = -WR
YF, YR = 2.30, -2.29
PAINT, GLASS, TRIM = 0, 1, 2

def pchip(tbl):
    """Smooth monotone curve through (y, value) keys (no overshoot)."""
    p = sorted(tbl); xs = [a for a, _ in p]; ys = [b for _, b in p]; n = len(xs)
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]; d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [d[0]] + [0.0] * (n - 2) + [d[-1]]
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    def f(x):
        if x <= xs[0]: return ys[0]
        if x >= xs[-1]: return ys[-1]
        i = max(k for k in range(n - 1) if xs[k] <= x)
        t = (x - xs[i]) / h[i]; t2, t3 = t * t, t * t * t
        return ((2*t3 - 3*t2 + 1) * ys[i] + (t3 - 2*t2 + t) * h[i] * m[i]
                + (-2*t3 + 3*t2) * ys[i + 1] + (t3 - t2) * h[i] * m[i + 1])
    return f

# ── longitudinal curves (y → value), read off the side / front / rear photos ──
ZB = pchip([(2.30, -0.09), (2.28, -0.11), (2.24, -0.12), (2.10, -0.13), (1.9, -0.15), (1.5, -0.165), (-1.6, -0.165),
            (-1.95, -0.15), (-2.10, -0.12), (-2.20, -0.10), (-2.26, -0.07), (-2.29, -0.05)])            # underside
W = pchip([(2.30, 0.56), (2.29, 0.70), (2.27, 0.80), (2.24, 0.86), (2.18, 0.905), (2.08, 0.93), (1.95, 0.94),
           (1.4, 0.94), (0.9, 0.942), (0.4, 0.94), (-0.4, 0.94), (-0.9, 0.942), (-1.4, 0.94), (-1.95, 0.94),
           (-2.08, 0.925), (-2.18, 0.89), (-2.24, 0.86), (-2.27, 0.80), (-2.29, 0.72)])                    # body side (plan)
ZSH = pchip([(2.30, 0.17), (2.25, 0.33), (2.10, 0.43), (1.4, 0.475), (0, 0.50), (-1.4, 0.53), (-1.95, 0.565),
             (-2.12, 0.555), (-2.20, 0.48), (-2.26, 0.35), (-2.29, 0.22)])                               # shoulder crease
ZBELT = pchip([(2.30, 0.24), (2.28, 0.33), (2.24, 0.40), (2.198, 0.44), (1.956, 0.505), (1.4, 0.565), (0.95, 0.632),
               (0.46, 0.642), (0, 0.652), (-0.72, 0.672), (-1.4, 0.69), (-1.95, 0.70), (-2.1, 0.672), (-2.18, 0.615),
               (-2.23, 0.49), (-2.27, 0.37), (-2.29, 0.27)])                                             # belt / fender top
HB = pchip([(2.30, 0.45), (2.28, 0.60), (2.24, 0.74), (2.15, 0.83), (2.0, 0.87), (1.4, 0.885), (0.95, 0.885),
            (0, 0.88), (-1.4, 0.885), (-1.95, 0.88), (-2.1, 0.86), (-2.2, 0.82), (-2.27, 0.74), (-2.29, 0.66)])
HG = pchip([(2.30, 0.30), (2.28, 0.42), (2.24, 0.52), (2.2, 0.58), (2.0, 0.66), (1.6, 0.70), (0.95, 0.76),
            (0.30, 0.645), (0, 0.645), (-0.75, 0.645), (-1.2, 0.62), (-1.6, 0.60), (-1.95, 0.62), (-2.1, 0.62),
            (-2.2, 0.58), (-2.27, 0.52), (-2.29, 0.46)])                                                 # roof edge (plan)
ZT = pchip([(2.30, 0.27), (2.28, 0.36), (2.24, 0.42), (2.18, 0.47), (2.0, 0.53), (1.6, 0.58), (1.2, 0.615),
            (0.95, 0.655), (0.62, 0.87), (0.30, 1.04), (0.0, 1.085), (-0.30, 1.097), (-0.75, 1.085), (-1.2, 1.02),
            (-1.6, 0.88), (-1.95, 0.725), (-2.05, 0.722), (-2.12, 0.70), (-2.18, 0.64), (-2.23, 0.52),
            (-2.27, 0.40), (-2.29, 0.30)])                                                               # centreline top
D = pchip([(2.30, 0.012), (0.95, 0.012), (0.70, 0.03), (0.30, 0.04), (-1.2, 0.045), (-1.6, 0.03), (-1.95, 0.012),
           (-2.29, 0.012)])                                                                              # roof crown

def bump(y, c, r): return 0.5 + 0.5 * math.cos(math.pi * (y - c) / r) if abs(y - c) < r else 0.0
FLARE = lambda y: 0.068 * (bump(y, WB / 2, 0.62) + bump(y, -WB / 2, 0.62))      # wide flared fenders (Type R)
SC = lambda y: 0.045 * bump(y, 0.0, 0.95)                                        # lower-door scallop depth

def section(y):
    zb, w, zsh, zbelt, zt, hb, hg = ZB(y), W(y), ZSH(y), ZBELT(y), ZT(y), HB(y), HG(y)
    d = D(y); zg = zt - d; wf = w + FLARE(y); zsill = zb + 0.13; z5 = zsh - 0.09
    t = min(max(0.35 + 0.25 * (0.95 - y) / 1.9, 0.35), 0.6)
    k = min(max((2.2 - abs(y)) / 0.15, 0.0), 1.0)                                # crease fades out at nose and tail                     # scallop rises toward the rear
    side_glass = lambda f: (hb + f * (hg - hb), zbelt + f * (zg - zbelt))
    pts = [(0, zb), (wf - 0.12, zb), (wf - 0.03, zb + 0.05), (wf - 0.005, zsill),
           (wf - SC(y), zsill + t * (z5 - zsill)), (wf - 0.012 * k, z5), (wf, zsh),          # p6 = shoulder crease
           (w + 0.5 * FLARE(y) - 0.045 * k, zsh + 0.4 * (zbelt - zsh)), (hb, zbelt),                            # p8 = belt
           side_glass(0.1), side_glass(0.9), (hg, zg),                                    # p11 = roof edge
           (0.92 * hg, zt - d * 0.92 ** 2), (0.5 * hg, zt - d * 0.25), (0, zt)]
    out = [pts[0], pts[1]]
    for x, z in pts[2:]: out.append((x, max(z, out[-1][1] + 0.002)))
    return out

def classify(j, y):
    """Band j (between section points j and j+1) at station-mid y → PAINT / GLASS / TRIM."""
    side_win = -1.62 < y < 0.93
    if j == 0: return TRIM                                                        # underbody
    if j in (1, 2): return TRIM if -1.0 < y < 1.0 else PAINT                      # side skirts
    if j <= 7: return PAINT
    if j in (8, 10): return TRIM if side_win else PAINT                           # belt moulding / window surround
    if j == 9:
        if not side_win: return PAINT
        return TRIM if (y > 0.80 or -0.36 < y < -0.26 or y < -1.58) else GLASS    # mirror sail, B-pillar, C end
    if 0.95 < y < 1.0: return TRIM                                                # wiper cowl
    if j == 11: return TRIM if (0.30 < y < 0.95 or -1.95 < y < -1.20) else PAINT  # A-pillars, rear glass surround
    return GLASS if (0.30 < y < 0.95 or -1.95 < y < -1.20) else PAINT             # windscreen / rear glass / roof

# ── stations ──
keys = [YF, YR, 1.0, 0.95, 0.93, 0.80, 0.30, -0.26, -0.36, -1.20, -1.58, -1.62, -1.95, -2.05,
        2.295, 2.288, 2.278, 2.265, 2.25, 2.23, 2.205, 2.175, 2.14, 2.10,
        -2.285, -2.278, -2.268, -2.255, -2.24, -2.22, -2.195, -2.165, -2.13, -2.09]
ys = sorted(set(keys))
y = YR
while y < YF:
    if all(abs(y - k) > 0.025 for k in ys): ys.append(y)
    y += 0.07
ys = sorted(ys)

# ── reset scene (same collections as step 1) ──
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
for c in list(bpy.data.collections): bpy.data.collections.remove(c)
for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)
scn = bpy.context.scene
scn.unit_settings.system, scn.unit_settings.scale_length, scn.unit_settings.length_unit = 'METRIC', 1.0, 'METERS'

def coll(name, parent=None, hide=False):
    c = bpy.data.collections.new(name); (parent or scn.collection).children.link(c); c.hide_render = hide
    return c
ROOT = coll("COL_Civic_TypeR")
C_REF, C_BODY, C_WHEELS, C_CUT, C_CAM = (coll("COL_Reference", ROOT), coll("COL_Body", ROOT),
    coll("COL_Wheels_Placeholder", ROOT), coll("COL_Cutters", ROOT, True), coll("COL_PreviewCams", ROOT))

COLORS = {"Body_Paint": (0.62, 0.62, 0.64, 1), "Glass": (0.16, 0.19, 0.22, 1), "Trim_Black": (0.04, 0.04, 0.045, 1),
          "Wing": (0.05, 0.05, 0.055, 1), "Mirrors": (0.05, 0.05, 0.055, 1), "Lights_Front": (0.85, 0.88, 0.92, 1),
          "Lights_Rear": (0.55, 0.06, 0.06, 1), "Wheel": (0.10, 0.10, 0.11, 1)}
COLORS.update({"Exhaust": (0.8, 0.8, 0.8, 1), "Plates": (0.88, 0.88, 0.86, 1), "Interior": (0.03, 0.03, 0.03, 1),
               "Interior_Seats": (0.45, 0.02, 0.025, 1), "Tyre": (0.03, 0.03, 0.03, 1), "Rim": (0.08, 0.08, 0.085, 1),
               "BrakeDisc": (0.4, 0.4, 0.4, 1), "Caliper": (0.6, 0.02, 0.02, 1)})

def new_obj(name, bm, col, color_key=None, smooth=30):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    me = bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free()
    if smooth:
        me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(smooth))
    o = bpy.data.objects.new(name, me); col.objects.link(o); o.color = COLORS[color_key or name]
    return o

# ── 1. shell ──
bm = bmesh.new()
rings = []
for y in ys:
    R = section(y)
    yy = y + math.copysign(0.0167 * max(abs(y) - WB / 2, 0), y)   # overhangs +1.5 cm each end → 16.5 studs
    ring = [bm.verts.new((x, yy, z)) for x, z in R] + [bm.verts.new((-x, yy, z)) for x, z in reversed(R[1:-1])]
    rings.append(ring)
N = len(rings[0]); NP = len(section(0.0))                  # 28 ring verts, 15 profile points
band = lambda k: k if k < NP - 1 else 2 * (NP - 1) - 1 - k
for a, b, ya, yb in zip(rings, rings[1:], ys, ys[1:]):
    ym = 0.5 * (ya + yb)
    for k in range(N):
        f = bm.faces.new((a[k], a[(k + 1) % N], b[(k + 1) % N], b[k])); f.material_index = classify(band(k), ym)
for ring in (rings[0], rings[-1]):
    cap = bm.faces.new(ring); cap.material_index = PAINT
    bmesh.ops.triangulate(bm, faces=[cap])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new("SHELL"); bm.to_mesh(me); bm.free()
TAGS = [bpy.data.materials.new("TAG_%d" % i) for i in range(3)]   # temporary: carry the tags through the boolean
for t in TAGS: me.materials.append(t)
shell = bpy.data.objects.new("SHELL", me); C_CUT.objects.link(shell)

# Arch cutters: one cylinder per wheel, outer half only (x 0.60..1.30), r 0.38 → ~5 cm gap above the tyre.
for name, y in (("CUT_Arch_F", WB / 2), ("CUT_Arch_R", -WB / 2)):
    bm = bmesh.new()
    for sx in (-1, 1):
        r = bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=0.38, radius2=0.38, depth=0.70)
        bmesh.ops.rotate(bm, verts=r["verts"], cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, 'Y'))
        bmesh.ops.translate(bm, verts=r["verts"], vec=(sx * 0.95, y, 0.01))
    for f in bm.faces: f.material_index = TRIM                                     # arch liners come out black
    cut = new_obj(name, bm, C_CUT, "Wheel", smooth=0); cut.display_type = 'WIRE'; cut.hide_render = True
    m = shell.modifiers.new(name, 'BOOLEAN'); m.operation, m.object, m.solver = 'DIFFERENCE', cut, 'EXACT'
    m.material_mode = 'INDEX'
    for t in TAGS: cut.data.materials.append(t)
dg = bpy.context.evaluated_depsgraph_get()
me2 = bpy.data.meshes.new_from_object(shell.evaluated_get(dg))
full = bmesh.new(); full.from_mesh(me2)
bpy.data.objects.remove(shell, do_unlink=True); bpy.data.meshes.remove(me2); bpy.data.meshes.remove(me)
for c in ("CUT_Arch_F", "CUT_Arch_R"): bpy.data.objects[c].data.materials.clear()
for t in TAGS: bpy.data.materials.remove(t)
print("TAG COUNTS", [sum(1 for f in full.faces if f.material_index == i) for i in range(3)])
full.faces.ensure_lookup_table()
bvh = BVHTree.FromBMesh(full)

def part(idx):
    b = full.copy()
    bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index != idx], context='FACES')
    for f in b.faces: f.material_index = 0
    return b

# ── projection helpers ──
def hit(o, d):
    d = Vector(d).normalized(); loc, nor, i, dist = bvh.ray_cast(Vector(o), d, 50.0)
    return loc

def grid(bm, cols, off, inside=False):
    """cols: [[(origin, dir), ...], ...] → quad patch on the shell, `off` metres proud of it."""
    V = []
    for col in cols:
        row = []
        for o, d in col:
            d = Vector(d).normalized(); loc, nor, _i, _d = bvh.ray_cast(Vector(o), d, 50.0)
            if loc is None: row.append(None); continue
            n = nor if (nor.dot(d) > 0) == inside else -nor        # offset along the surface normal (no sinking at grazing angles)
            row.append((bm.verts.new(loc + n * off), d))
        V.append(row)
    for i in range(len(V) - 1):
        for j in range(len(V[i]) - 1):
            q = [V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]]
            if None in q: continue
            f = bm.faces.new([v for v, _ in q]); f.normal_update()
            out = sum((d for _, d in q), Vector()) * (1 if inside else -1)
            if f.normal.dot(out) < 0: f.normal_flip()
    bmesh.ops.delete(bm, geom=[v for row in V for v in [p[0] for p in row if p] if not v.link_faces], context='VERTS')

lin = lambda a, b, n: [a + (b - a) * i / (n - 1) for i in range(n)]
FRONT = lambda x, z: (Vector((x, 6, z)), (0, -1, 0))
REAR = lambda x, z: (Vector((x, -6, z)), (0, 1, 0))
DOWN = lambda x, y: (Vector((x, y, 3)), (0, 0, -1))

def box(bm, center, size, rot=None):
    r = bmesh.ops.create_cube(bm, size=1.0)
    T = Matrix.Translation(center) @ (rot or Matrix.Identity(4)) @ Matrix.Diagonal((*size, 1))
    bmesh.ops.transform(bm, matrix=T, verts=r["verts"])

def hexes(bm, inside_fn, xr, zr, dx=0.072, r=0.031, ri=0.023, off=0.010):
    """Honeycomb: hex rims standing `off` proud of the shell, front-facing."""
    dz = dx * 0.866; z = zr[0]; row = 0
    while z <= zr[1]:
        x = xr[0] + (dx / 2 if row % 2 else 0)
        while x <= xr[1]:
            p = hit(*FRONT(x, z)) if inside_fn(x, z) else None
            if p is not None:
                yy = p.y + off
                vo = [bm.verts.new((x + r * math.cos(a), yy, z + r * math.sin(a))) for a in [math.radians(30 + 60 * i) for i in range(6)]]
                vi = [bm.verts.new((x + ri * math.cos(a), yy, z + ri * math.sin(a))) for a in [math.radians(30 + 60 * i) for i in range(6)]]
                for i in range(6):
                    f = bm.faces.new((vo[i], vo[(i + 1) % 6], vi[(i + 1) % 6], vi[i])); f.normal_update()
                    if f.normal.y < 0: f.normal_flip()
            x += dx
        z += dz; row += 1

def chaikin(pts, n=2):
    for _ in range(n):
        q = [pts[0]]
        for a, b in zip(pts, pts[1:]): q += [a * 0.75 + b * 0.25, a * 0.25 + b * 0.75]
        pts = q + [pts[-1]]
    return pts

def sweep(bm, path, hx, hn):
    rings = []
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        n = t.cross(Vector((1, 0, 0))).normalized()
        rings.append([bm.verts.new(p + Vector((sa * hx, 0, 0)) + n * sb * hn) for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for a, b in zip(rings, rings[1:]):
        for k in range(4): bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    bm.faces.new(rings[0]); bm.faces.new(list(reversed(rings[-1])))

# ── 2. start the part meshes (finished in section 9) ──
bp = part(PAINT)
gl = part(GLASS)
tb = part(TRIM)
lf, lr, ex, pl = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()

def tagged(bm, idx, fn):
    """Run fn (adds faces to bm) and give the new faces material slot idx."""
    before = set(bm.faces); fn()
    for f in bm.faces:
        if f not in before: f.material_index = idx

def bar(bm, p1, p2, w, t, up=Vector((0, 0, 1))):
    """Box from p1 to p2, width w across, thickness t along `up`."""
    d = (p2 - p1); s = d.cross(up).normalized() * (w / 2); u = s.cross(d).normalized() * (t / 2)
    v = [bm.verts.new(p + a * s + b * u) for p in (p1, p2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for q in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        bm.faces.new([v[i] for i in q])

def dense(P, step=0.01):
    """Resample a polyline every ~step m, so a seam strip follows the curved body instead of dipping under it."""
    out = [P[0]]
    for a, b in zip(P, P[1:]):
        n = max(1, math.ceil((b - a).length / step)); out += [a.lerp(b, k / n) for k in range(1, n + 1)]
    return out

def side_line(bm, pts, sx, w=0.007, off=0.004, n_smooth=2):
    """Thin seam on the body side (rays along -sx·X) through (y, z) points."""
    P = chaikin([Vector((0, y, z)) for y, z in pts], n_smooth) if len(pts) > 2 else [Vector((0, y, z)) for y, z in pts]
    P = dense(P)
    cols = []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); n = Vector((0, -t.z, t.y))
        cols.append([(Vector((sx * 3, (p + n * k).y, (p + n * k).z)), (-sx, 0, 0)) for k in (-w / 2, w / 2)])
    grid(bm, cols, off)

def top_line(bm, pts, w=0.007, off=0.004):
    """Thin seam on top surfaces (rays down) through (x, y) points."""
    P = dense([Vector((x, y, 0)) for x, y in pts])
    cols = []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); n = Vector((-t.y, t.x, 0))
        cols.append([DOWN((p + n * k).x, (p + n * k).y) for k in (-w / 2, w / 2)])
    grid(bm, cols, off)

def hexes3d(bm, inside_fn, xr, zr, dx=0.056, r=0.025, ri=0.018, off=0.012, depth=0.012):
    """Honeycomb cells: hex rims with depth (front ring + inner/outer walls) so they catch light."""
    dz = dx * 0.866; z = zr[0]; row = 0
    angs = [math.radians(30 + 60 * i) for i in range(6)]
    while z <= zr[1]:
        x = xr[0] + (dx / 2 if row % 2 else 0)
        while x <= xr[1]:
            p = hit(*FRONT(x, z)) if inside_fn(x, z) else None
            if p is not None:
                yf, yb = p.y + off, p.y + off - depth
                ring = lambda rr, yy: [bm.verts.new((x + rr * math.cos(a), yy, z + rr * math.sin(a))) for a in angs]
                of, inf, ob, ib = ring(r, yf), ring(ri, yf), ring(r, yb), ring(ri, yb)
                for i in range(6):
                    j = (i + 1) % 6
                    for q in ((of[i], of[j], inf[j], inf[i]), (ob[i], ob[j], of[j], of[i]), (inf[i], inf[j], ib[j], ib[i])):
                        f = bm.faces.new(q); f.material_index = 1
            x += dx
        z += dz; row += 1
    bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f.material_index == 1])

# ── 3. Front (A3): honeycomb band, full-width lower intake, triangular corner vents, lip, splitter ──
g_lo = lambda x: 0.16 + 0.06 * (abs(x) / 0.48) ** 2
G_HI = 0.305
grid(tb, [[FRONT(x, z) for z in lin(g_lo(x), G_HI, 3)] for x in lin(-0.48, 0.48, 25)], 0.003)
hexes3d(tb, lambda x, z: g_lo(x) + 0.022 < z < G_HI - 0.02 and abs(x) < 0.45, (-0.46, 0.46), (0.18, 0.29))
i_hw = lambda z: 0.60 + (0.54 - 0.60) * (z + 0.06) / 0.19
grid(tb, [[FRONT(u * i_hw(z), z) for z in lin(-0.06, 0.13, 5)] for u in lin(-1, 1, 31)], 0.003)
hexes3d(tb, lambda x, z: abs(x) < i_hw(z) - 0.028 and -0.04 < z < 0.11, (-0.60, 0.60), (-0.035, 0.12))
for sx in (-1, 1):
    cols = []
    for u in lin(0, 1, 5):
        col = []
        for z in lin(-0.06, 0.17, 9):
            t = (z + 0.06) / 0.23; xl, xr_ = 0.62 + 0.20 * t, 0.84
            col.append(FRONT(sx * (xl + (xr_ - xl) * u), z))
        cols.append(col)
    grid(tb, cols, 0.003)
grid(tb, [[FRONT(x, z) for z in lin(-0.088, -0.06, 2)] for x in lin(-0.88, 0.88, 33)], 0.003)   # black lower lip
xs = lin(-0.86, 0.86, 21)                                                    # splitter under the bumper
front = [hit(*FRONT(x, -0.08)) for x in xs]
sv = [[tb.verts.new((x, (p.y if p else 2.1) - 0.01, z)), tb.verts.new((x, 1.95, z))] for x, p in zip(xs, front) for z in (-0.107, -0.125)]
for i in range(len(xs) - 1):
    a, b = sv[2 * i], sv[2 * i + 1]; c, d = sv[2 * i + 2], sv[2 * i + 3]
    for q in ((a[0], c[0], c[1], a[1]), (b[0], b[1], d[1], d[0]), (a[0], b[0], d[0], c[0])): tb.faces.new(q)

# Headlights (A3): taller and sharper per details_lights — pointed inner end, tall outer end, wrapping round the
# corner. Lens (slot 0), DRL strip along the top + vertical bar (slot 1, glows), dark inner module (slot 2),
# black housing rim in Trim_Black.
for sx in (-1, 1):
    o = Vector((sx * 0.46, 1.75, 0))
    def zr(s):
        zhi = 0.30 + 0.075 * s
        zlo = 0.285 - 0.032 * min(s / 0.7, 1) if s < 0.85 else 0.253 + (zhi - 0.012 - 0.253) * (s - 0.85) / 0.15
        return zlo, zhi
    def cols(a0, a1, n, f, rows=3):
        out = []
        for a in lin(a0, a1, n):
            zlo, zhi = zr(a / 80); d = Vector((sx * math.sin(math.radians(a)), math.cos(math.radians(a)), 0))
            out.append([(o + Vector((0, 0, z)), d) for z in lin(*f(zlo, zhi), rows)])
        return out
    tagged(lf, 0, lambda: grid(lf, cols(0, 80, 21, lambda lo, hi: (lo, hi)), 0.005, inside=True))
    tagged(lf, 1, lambda: grid(lf, cols(2, 78, 19, lambda lo, hi: (hi - 0.013, hi - 0.004), 2), 0.009, inside=True))
    tagged(lf, 1, lambda: grid(lf, cols(56, 60, 2, lambda lo, hi: (lo + 0.008, hi - 0.004), 2), 0.009, inside=True))
    tagged(lf, 2, lambda: grid(lf, cols(24, 48, 6, lambda lo, hi: (lo + 0.012, hi - 0.02), 2), 0.008, inside=True))
    grid(tb, cols(0, 80, 21, lambda lo, hi: (lo - 0.012, hi + 0.010)), 0.002, inside=True)

# Hood scoop (B): raised bump in Body_Paint with a black forward-facing opening.
for_bump = []
for x in lin(-0.31, 0.31, 13):
    gx = 1.0 if abs(x) < 0.24 else max(0.0, 1 - (abs(x) - 0.24) / 0.07)
    col = []
    for yy in lin(1.33, 1.70, 6):
        p = hit(*DOWN(x, yy)); col.append(p + Vector((0, 0, 0.030 * gx * (yy - 1.33) / 0.37 + 0.001)))
    for_bump.append(col)
BV = [[bp.verts.new(p) for p in col] for col in for_bump]
for i in range(len(BV) - 1):
    for j in range(len(BV[i]) - 1): bp.faces.new((BV[i][j], BV[i + 1][j], BV[i + 1][j + 1], BV[i][j + 1]))
top = [col[-1] for col in for_bump]; base = [hit(*DOWN(p.x, 1.70)) for p in top]
VT = [tb.verts.new(p + Vector((0, 0.002, 0))) for p in top]; VB = [tb.verts.new(p + Vector((0, 0.002, 0))) for p in base]
for i in range(len(VT) - 1): tb.faces.new((VB[i], VB[i + 1], VT[i + 1], VT[i]))

# Wipers (B): two on the cowl lying on the windscreen, one on the rear glass.
for (x0, y0), (x1, y1) in (((-0.30, 0.96), (-0.80, 0.78)), ((0.22, 0.96), (-0.25, 0.80)), ((0.0, -1.90), (-0.38, -1.72))):
    p0, p1 = hit(*DOWN(x0, y0)), hit(*DOWN(x1, y1))
    bar(tb, p0 + Vector((0, 0, 0.012)), p1 + Vector((0, 0, 0.012)), 0.016, 0.012)

# ── 4. Rear (A4): diffuser face on the flat bumper cap only (clean edges), fins under the floor, triple exhaust ──
grid(tb, [[REAR(x, z) for z in lin(-0.045, 0.055, 3)] for x in lin(-0.64, 0.64, 25)], 0.003)
for x in (-0.50, -0.25, 0.25, 0.50):
    ys_ = lin(-1.98, -2.27, 8)
    V = [(tb.verts.new((x, y_, ZB(y_) + 0.005)), tb.verts.new((x, y_, ZB(y_) - 0.035))) for y_ in ys_]
    for (a, b), (c, d) in zip(V, V[1:]): tb.faces.new((a, c, d, b))
for x, r in ((-0.125, 0.048), (0.0, 0.043), (0.125, 0.048)):
    p = hit(*REAR(x, 0.003)); ye = (p.y if p else -2.3) - 0.03
    for rr, flip in ((r, False), (r - 0.006, True)):
        c = bmesh.ops.create_cone(ex, cap_ends=False, segments=20, radius1=rr, radius2=rr, depth=0.14)
        bmesh.ops.rotate(ex, verts=c["verts"], cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, 'X'))
        bmesh.ops.translate(ex, verts=c["verts"], vec=(x, ye + 0.07, 0.003))
        if flip: bmesh.ops.reverse_faces(ex, faces=list({f for v in c["verts"] for f in v.link_faces}))
    c = bmesh.ops.create_circle(tb, cap_ends=True, segments=20, radius=r - 0.006)
    bmesh.ops.rotate(tb, verts=c["verts"], cent=(0, 0, 0), matrix=Matrix.Rotation(-math.pi / 2, 3, 'X'))
    bmesh.ops.translate(tb, verts=c["verts"], vec=(x, ye + 0.05, 0.003))
for sx in (-1, 1):
    grid(tb, [[REAR(sx * x, z) for z in lin(0.07, 0.22, 4)] for x in lin(0.80, 0.835, 3)], 0.003)
# Taillights: denser sampling, sitting fully on the tail face (no straddled edges)
for sx in (-1, 1):
    cols = []
    for a in lin(0, 84, 29):
        zlo = 0.555 if a <= 25 else (0.555 - 0.06 * (a - 25) / 40 if a <= 65 else 0.495 + 0.07 * (a - 65) / 19)
        zhi = 0.612 if a <= 60 else 0.612 - 0.012 * (a - 60) / 24
        o = Vector((sx * 0.42, -1.72, 0)); d = Vector((sx * math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
        cols.append([(o + Vector((0, 0, z)), d) for z in lin(zlo, zhi, 4)])
    grid(lr, cols, 0.004, inside=True)
    grid(lr, [[REAR(sx * x, z) for z in lin(0.10, 0.19, 2)] for x in lin(0.808, 0.827, 2)], 0.007)   # reflectors
grid(lr, [[REAR(x, z) for z in lin(0.596, 0.611, 2)] for x in lin(-0.44, 0.44, 15)], 0.006)          # light bar

# Hatch / door / hood seams, door handles, fuel cap, antenna (B)
grid(tb, [[REAR(x, z) for z in (0.544, 0.551)] for x in lin(-0.40, 0.40, 41)], 0.004)   # hatch seams: dense + proud,
for sx in (-1, 1):                                                                      # so they read as clean lines
    grid(tb, [[REAR(sx * x, z) for z in lin(0.32, 0.55, 24)] for x in (0.3945, 0.4015)], 0.004)
grid(tb, [[REAR(x, z) for z in (0.317, 0.324)] for x in lin(-0.40, 0.40, 41)], 0.004)
for sx in (-1, 1):
    side_line(tb, [(0.43, -0.02), (0.44, 0.30), (0.455, 0.55), (0.47, 0.64)], sx)                    # front door, front
    side_line(tb, [(-0.25, -0.02), (-0.26, 0.40), (-0.27, 0.66)], sx)                                 # between the doors
    side_line(tb, [(-0.985, -0.02), (-1.0, 0.30), (-1.09, 0.45), (-1.24, 0.57), (-1.31, 0.685)], sx)  # rear door, rear
    for y0, y1 in ((-0.02, -0.20), (-0.92, -1.10)):                                                    # door handles
        grid(tb, [[(Vector((sx * 3, y_, z)), (-sx, 0, 0)) for z in (0.478, 0.512)] for y_ in lin(y0 + 0.01, y1 - 0.01, 4)], 0.002)
        grid(bp, [[(Vector((sx * 3, y_, z)), (-sx, 0, 0)) for z in (0.485, 0.505)] for y_ in lin(y0, y1, 4)], 0.010)
top_line(tb, [(-(HG(y) - 0.04), y) for y in lin(0.99, 2.10, 8)] + [(x, 2.16) for x in lin(-0.52, 0.52, 9)]
         + [((HG(y) - 0.04), y) for y in lin(2.10, 0.99, 8)])
grid(tb, [[(Vector((-3, y_, z)), (1, 0, 0)) for z in lin(0.405, 0.515, 3)] for y_ in lin(-1.405, -1.535, 3)], 0.002)  # fuel cap
grid(bp, [[(Vector((-3, y_, z)), (1, 0, 0)) for z in lin(0.411, 0.509, 3)] for y_ in lin(-1.411, -1.529, 3)], 0.004)
p = hit(*DOWN(0.0, -1.10)); z0 = p.z - 0.004                                                      # shark-fin antenna
prof = [(-1.02, 0.0), (-1.18, 0.0), (-1.17, 0.035), (-1.15, 0.058), (-1.12, 0.064), (-1.08, 0.04)]
Ls = [tb.verts.new((-0.024 * (1 - h / 0.08), y_, z0 + h)) for y_, h in prof]
Rs = [tb.verts.new((0.024 * (1 - h / 0.08), y_, z0 + h)) for y_, h in prof]
tb.faces.new(Ls); tb.faces.new(list(reversed(Rs)))
for i in range(len(prof)): j = (i + 1) % len(prof); tb.faces.new((Ls[i], Rs[i], Rs[j], Ls[j]))

# Blank plates (no text) — own object (white)
grid(pl, [[FRONT(x, z) for z in lin(0.005, 0.125, 2)] for x in lin(-0.18, 0.18, 3)], 0.028)
grid(pl, [[REAR(x, z) for z in lin(0.355, 0.515, 3)] for x in lin(-0.16, 0.16, 3)], 0.006)

# ── 5. Wing (A1): slim swan-necks hooking over the plane, wing top ≈ roofline, angled end plates ──
wg = bmesh.new()
WING = [(-1.80, 0.935), (-1.86, 0.958), (-1.95, 0.966), (-2.04, 0.966), (-2.12, 0.978),
        (-2.12, 0.962), (-2.04, 0.944), (-1.95, 0.938), (-1.86, 0.932)]
L = [wg.verts.new((-0.72, y_, z)) for y_, z in WING]; Rv = [wg.verts.new((0.72, y_, z)) for y_, z in WING]
wg.faces.new(L); wg.faces.new(list(reversed(Rv)))
for i in range(len(WING)): j = (i + 1) % len(WING); wg.faces.new((L[i], Rv[i], Rv[j], L[j]))
for sx in (-1, 1):
    plate = [(-1.79, 0.915), (-2.15, 0.895), (-2.16, 0.995), (-1.85, 0.985)]
    vs = [wg.verts.new((sx * (0.72 + k), y_, z)) for k in (0.0, 0.012) for y_, z in plate]
    rot = Matrix.Translation((sx * 0.72, 0, 0.99)) @ Matrix.Rotation(sx * 0.16, 4, 'Y') @ Matrix.Translation((-sx * 0.72, 0, -0.99))
    for v in vs: v.co = rot @ v.co                                                # bottom edge kicked outward
    wg.faces.new(vs[:4]); wg.faces.new(vs[4:][::-1])
    for i in range(4): j = (i + 1) % 4; wg.faces.new((vs[i], vs[j], vs[4 + j], vs[4 + i]))
    hz = hit(*DOWN(sx * 0.58, -1.99)); hz = hz.z if hz else 0.72
    ctrl = [Vector((sx * 0.58, y_, z)) for y_, z in ((-1.99, hz - 0.01), (-2.05, hz + 0.05), (-2.12, 0.82), (-2.155, 0.90),
            (-2.155, 0.965), (-2.13, 0.99), (-2.08, 0.99), (-2.05, 0.968))]
    sweep(wg, chaikin(ctrl, 3), 0.008, 0.015)
bmesh.ops.recalc_face_normals(wg, faces=wg.faces)

# ── 6. Mirrors on the doors at the base of the A-pillars ──
mr = bmesh.new()
for sx in (-1, 1):
    s = bmesh.ops.create_uvsphere(mr, u_segments=14, v_segments=8, radius=1.0)
    c = Vector((sx * 0.985, 0.79, 0.715))
    for v in s["verts"]:
        sq = lambda t: math.copysign(abs(t) ** 0.6, t)
        v.co = Vector((sq(v.co.x) * 0.09, sq(v.co.y) * 0.06, sq(v.co.z) * 0.052)) + c
        v.co.y = max(v.co.y, c.y - 0.02)
    box(mr, (sx * 0.915, 0.80, 0.672), (0.075, 0.05, 0.03), Matrix.Rotation(sx * 0.35, 4, 'Y'))

# ── 7. Wheels (C): Tyre, Rim (split 5×Y spokes, plain hub, no badge), brake disc, red caliper per wheel ──
def revolve(bm, prof, segs, closed=False):
    """prof: [(r, x)] in wheel space (axle = X). Returns rings."""
    rings = [[bm.verts.new((x, r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs)))
              for i in range(segs)] for r, x in prof]
    pairs = list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if closed else [])
    for a, b in pairs:
        for i in range(segs): j = (i + 1) % segs; bm.faces.new((a[i], a[j], b[j], b[i]))
    return rings

def tyre():
    bm = bmesh.new()
    revolve(bm, [(0.247, 0.150), (0.275, 0.163), (0.305, 0.166), (0.326, 0.158), (0.335, 0.135), (0.336, 0.09),
                 (0.336, 0.0), (0.336, -0.09), (0.335, -0.135), (0.326, -0.158), (0.305, -0.166), (0.275, -0.163),
                 (0.247, -0.150)], 36)
    return bm

def rim():
    bm = bmesh.new()
    revolve(bm, [(0.212, 0.122), (0.232, 0.142), (0.250, 0.150), (0.247, 0.105), (0.243, -0.150), (0.228, -0.150)], 36)
    hub = revolve(bm, [(0.0001, 0.100), (0.030, 0.100), (0.032, 0.092), (0.075, 0.090), (0.085, 0.072)], 20)
    for k in range(5):
        ph = math.radians(90 + 72 * k)
        at = lambda r, a, x: Vector((x, r * math.cos(a), r * math.sin(a)))
        bar(bm, at(0.07, ph, 0.082), at(0.115, ph, 0.094), 0.036, 0.022, Vector((1, 0, 0)))          # trunk
        for s in (-1, 1):                                                                           # split
            bar(bm, at(0.112, ph + s * math.radians(4), 0.094), at(0.226, ph + s * math.radians(11.5), 0.124),
                0.024, 0.018, Vector((1, 0, 0)))
        c = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.011, radius2=0.011, depth=0.016)  # lug
        bmesh.ops.rotate(bm, verts=c["verts"], cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, 'Y'))
        bmesh.ops.translate(bm, verts=c["verts"], vec=at(0.054, ph + math.radians(36), 0.096))
    return bm

def disc():
    bm = bmesh.new()
    revolve(bm, [(0.08, 0.018), (0.172, 0.018), (0.172, -0.012), (0.08, -0.012)], 32, closed=True)
    return bm

def caliper():
    bm = bmesh.new(); angs = [math.radians(a) for a in lin(112, 168, 7)]
    sec = [(0.135, -0.025), (0.195, -0.025), (0.195, 0.062), (0.135, 0.062)]
    rings = [[bm.verts.new((x, r * math.cos(a), r * math.sin(a))) for r, x in sec] for a in angs]
    for a, b in zip(rings, rings[1:]):
        for i in range(4): j = (i + 1) % 4; bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(rings[0]); bm.faces.new(list(reversed(rings[-1])))
    return bm

WHEEL_OBJS = []
for wn, sx, sy in (("FL", -1, 1), ("FR", 1, 1), ("RL", -1, -1), ("RR", 1, -1)):
    cw = coll("COL_Wheel_" + wn, C_WHEELS)
    for kind, fn, ck in (("Tyre", tyre, "Tyre"), ("Rim", rim, "Rim"), ("BrakeDisc", disc, "BrakeDisc"), ("Caliper", caliper, "Caliper")):
        bm = fn()
        if sx < 0:                                                                 # outward face = -X on the left
            for v in bm.verts: v.co.x = -v.co.x
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        o = new_obj("%s_%s" % (kind, wn), bm, cw, ck, smooth=40); o.location = (sx * TRACK / 2, sy * WB / 2, 0)
        WHEEL_OBJS.append(o)

# ── 8. Simple interior (D): two red bucket seats, dashboard, console, steering wheel, floor, door cards ──
it, st = bmesh.new(), bmesh.new()
dash = [(0.90, 0.40), (0.56, 0.38), (0.47, 0.50), (0.62, 0.60), (0.90, 0.62)]
Ld = [it.verts.new((-0.80, y_, z)) for y_, z in dash]; Rd = [it.verts.new((0.80, y_, z)) for y_, z in dash]
it.faces.new(Ld); it.faces.new(list(reversed(Rd)))
for i in range(len(dash)): j = (i + 1) % len(dash); it.faces.new((Ld[i], Rd[i], Rd[j], Ld[j]))
box(it, (0, 0.10, 0.10), (0.20, 0.80, 0.24))                                     # centre console
box(it, (0, -0.60, -0.10), (1.70, 3.00, 0.02))                                   # floor incl. cargo area
box(it, (0, -2.12, 0.25), (1.50, 0.02, 0.70))                                    # cargo back wall
for f in full.faces:                                                             # black headliner under the roof
    c = f.calc_center_median()
    if f.material_index != GLASS and -1.95 < c.y < 0.93 and c.z > ZBELT(c.y) + 0.03 and f.normal.z > 0.2:
        it.faces.new([it.verts.new(v.co - f.normal * 0.015) for v in f.verts][::-1])
box(it, (0, -0.85, 0.04), (1.30, 0.45, 0.14))                                    # rear bench
box(it, (0, -1.10, 0.33), (1.30, 0.12, 0.50), Matrix.Rotation(0.25, 4, 'X'))
for sx in (-1, 1): box(it, (sx * 0.83, -0.55, 0.28), (0.02, 2.80, 0.70))         # door cards / cargo sides
bar(it, Vector((-0.38, 0.60, 0.40)), Vector((-0.38, 0.47, 0.46)), 0.05, 0.05)    # steering column
sw_c, sw_n = Vector((-0.38, 0.45, 0.47)), Vector((0, -0.9, 0.44)).normalized()  # steering wheel faces the driver
ua = sw_n.cross(Vector((1, 0, 0))).normalized()
SR = [[it.verts.new(sw_c + (0.17 + 0.018 * math.cos(b)) * (math.cos(a) * Vector((1, 0, 0)) + math.sin(a) * ua)
       + 0.018 * math.sin(b) * sw_n) for b in [2 * math.pi * k / 6 for k in range(6)]] for a in [2 * math.pi * i / 20 for i in range(20)]]
for i in range(20):
    for k in range(6):
        i2, k2 = (i + 1) % 20, (k + 1) % 6; it.faces.new((SR[i][k], SR[i2][k], SR[i2][k2], SR[i][k2]))
bar(it, sw_c - Vector((0.17, 0, 0)), sw_c + Vector((0.17, 0, 0)), 0.04, 0.02, sw_n)  # wheel cross-spoke
for sx in (-1, 1):                                                               # bucket seats
    cx = sx * 0.37; lean = Matrix.Rotation(0.22, 4, 'X')
    box(st, (cx, -0.02, 0.02), (0.44, 0.50, 0.11))
    for b in (-1, 1): box(st, (cx + b * 0.21, -0.02, 0.07), (0.06, 0.48, 0.13))
    box(st, (cx, -0.31, 0.34), (0.44, 0.10, 0.60), lean)
    for b in (-1, 1): box(st, (cx + b * 0.21, -0.29, 0.33), (0.07, 0.13, 0.52), lean)
    box(st, (cx, -0.37, 0.71), (0.28, 0.09, 0.17), lean)

# ── 9. Finish objects, materials (preview only; the game recolours the paint) ──
def mat(name, col, rough=0.5, metal=0.0, alpha=1.0, emit=0.0, coat=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Alpha"].default_value = alpha
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*col, 1)
    if alpha < 1: m.surface_render_method = 'BLENDED'
    return m
M = {"paint": mat("Paint_White", (0.86, 0.86, 0.84), 0.25, coat=1.0),
     "trim": mat("Trim_SatinBlack", (0.018, 0.018, 0.02), 0.45),
     "grille": mat("Grille_Black", (0.13, 0.13, 0.14), 0.3, 0.5),
     "glass": mat("Glass_Tint", (0.035, 0.037, 0.04), 0.04, alpha=0.72),   # smoked grey
     "lens": mat("Lens_Clear", (0.05, 0.06, 0.07), 0.05, 0.6),
     "drl": mat("DRL_White", (1.0, 1.0, 1.0), 0.2, emit=6.0),
     "inner": mat("Lamp_Inner", (0.12, 0.13, 0.15), 0.2, 0.8),
     "tail": mat("Tail_Red", (0.55, 0.02, 0.02), 0.2, emit=0.6),
     "chrome": mat("Chrome", (0.92, 0.92, 0.92), 0.08, 1.0),
     "gloss": mat("Gloss_Black", (0.01, 0.01, 0.012), 0.12, coat=1.0),
     "plate": mat("Plate_Blank", (0.88, 0.88, 0.86), 0.5),
     "tyre": mat("Tyre", (0.022, 0.022, 0.024), 0.85),
     "rim": mat("Rim_DarkGrey", (0.16, 0.16, 0.17), 0.38, 0.5),
     "disc": mat("Brake_Disc", (0.40, 0.40, 0.40), 0.45, 1.0),
     "caliper": mat("Caliper_Red", (0.60, 0.02, 0.02), 0.35),
     "int": mat("Interior_Black", (0.025, 0.025, 0.028), 0.65),
     "seat": mat("Seat_Red", (0.45, 0.02, 0.025), 0.7)}
M["paint"].use_backface_culling = True                                          # see the interior, not the shell's inside

C_INT = coll("COL_Interior", ROOT)
objs = {"Body_Paint": (new_obj("Body_Paint", bp, C_BODY, smooth=25), ["paint"]),
        "Glass": (new_obj("Glass", gl, C_BODY, smooth=20), ["glass"]),
        "Trim_Black": (new_obj("Trim_Black", tb, C_BODY, smooth=25), ["trim", "grille"]),
        "Lights_Front": (new_obj("Lights_Front", lf, C_BODY), ["lens", "drl", "inner"]),
        "Lights_Rear": (new_obj("Lights_Rear", lr, C_BODY), ["tail"]),
        "Wing": (new_obj("Wing", wg, C_BODY), ["trim"]),
        "Mirrors": (new_obj("Mirrors", mr, C_BODY), ["gloss"]),
        "Exhaust": (new_obj("Exhaust", ex, C_BODY), ["chrome"]),
        "Plates": (new_obj("Plates", pl, C_BODY, smooth=0), ["plate"]),
        "Interior": (new_obj("Interior", it, C_INT, smooth=40), ["int"]),
        "Interior_Seats": (new_obj("Interior_Seats", st, C_INT, smooth=0), ["seat"])}
for o in WHEEL_OBJS:
    objs[o.name] = (o, [{"Tyre": "tyre", "Rim": "rim", "BrakeDisc": "disc", "Caliper": "caliper"}[o.name.split("_")[0]]])
for o, keys in objs.values():
    for k in keys: o.data.materials.append(M[k])
for n in ("Body_Paint", "Trim_Black"):                                       # flat end caps: sharp rim, no smeared shading
    me_ = bpy.data.objects[n].data; b_ = bmesh.new(); b_.from_mesh(me_)
    for f in b_.faces:
        if abs(f.normal.y) > 0.985 and abs(f.calc_center_median().y) > 2.28:
            for e in f.edges: e.smooth = False
    b_.to_mesh(me_); b_.free()
for o in WHEEL_OBJS:
    if o.name.startswith("Rim_"): o.data.name = "Rim"                         # shop rule: mesh named Rim per wheel
for n in ("CUT_Arch_F", "CUT_Arch_R"): bpy.data.objects[n].hide_render = True

seat = bpy.data.objects.new("DriveSeat_Origin", None); seat.empty_display_type = 'ARROWS'; seat.empty_display_size = 0.5
ROOT.objects.link(seat)
full.free()
bpy.context.view_layer.update()

# ── report ──
def bounds(objs_):
    pts = [o.matrix_world @ Vector(c) for o in objs_ for c in o.bound_box]
    return Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)])
lo, hi = bounds([bpy.data.objects["Body_Paint"]])
print("BODY_PAINT studs  W %.2f  L %.2f  H %.2f" % ((hi.x - lo.x) / ST, (hi.y - lo.y) / ST, (hi.z - GROUND) / ST))
lo, hi = bounds([bpy.data.objects["Tyre_FR"]])
print("TYRE_FR studs  D %.2f  W %.2f  centre x %.3f y %.3f z %.3f" % ((hi.z - lo.z) / ST, (hi.x - lo.x) / ST, (hi.x + lo.x) / 2, (hi.y + lo.y) / 2, (hi.z + lo.z) / 2))
dg = bpy.context.evaluated_depsgraph_get()
tris = {o.name: sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).data.polygons)
        for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith(("CUT_", "REF_", "PREVIEW_"))}
lfo = bpy.data.objects["Lights_Front"].data
print("LF slots", [sum(1 for p in lfo.polygons if p.material_index == i) for i in range(3)])
print("TRIS", dict(sorted(tris.items(), key=lambda kv: -kv[1])), "total", sum(tris.values()), "max", max(tris.values()))
