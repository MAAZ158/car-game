# Civic Type R (FL5) step 2: shape pass. Same scale/axes/names as step 1 (build.py):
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
W = pchip([(2.30, 0.50), (2.29, 0.64), (2.27, 0.76), (2.24, 0.84), (2.18, 0.90), (2.08, 0.94), (1.95, 0.962),
           (1.4, 0.973), (0.9, 0.972), (0.4, 0.965), (-0.4, 0.965), (-0.9, 0.97), (-1.4, 0.973), (-1.95, 0.965),
           (-2.08, 0.935), (-2.18, 0.875), (-2.24, 0.80), (-2.27, 0.70), (-2.29, 0.56)])                    # body side (plan)
ZSH = pchip([(2.30, 0.17), (2.25, 0.33), (2.10, 0.43), (1.4, 0.475), (0, 0.50), (-1.4, 0.53), (-1.95, 0.565),
             (-2.12, 0.555), (-2.20, 0.48), (-2.26, 0.35), (-2.29, 0.22)])                               # shoulder crease
ZBELT = pchip([(2.30, 0.24), (2.28, 0.33), (2.24, 0.40), (2.198, 0.44), (1.956, 0.505), (1.4, 0.565), (0.95, 0.632),
               (0.46, 0.642), (0, 0.652), (-0.72, 0.672), (-1.4, 0.69), (-1.95, 0.70), (-2.1, 0.672), (-2.18, 0.615),
               (-2.23, 0.49), (-2.27, 0.37), (-2.29, 0.27)])                                             # belt / fender top
HB = pchip([(2.30, 0.45), (2.28, 0.60), (2.24, 0.74), (2.15, 0.84), (2.0, 0.90), (1.4, 0.925), (0.95, 0.93),
            (0, 0.925), (-1.4, 0.925), (-1.95, 0.915), (-2.1, 0.89), (-2.2, 0.82), (-2.27, 0.64), (-2.29, 0.50)])
HG = pchip([(2.30, 0.30), (2.28, 0.42), (2.24, 0.52), (2.2, 0.58), (2.0, 0.66), (1.6, 0.70), (0.95, 0.76),
            (0.30, 0.645), (0, 0.645), (-0.75, 0.645), (-1.2, 0.62), (-1.6, 0.60), (-1.95, 0.62), (-2.1, 0.62),
            (-2.2, 0.58), (-2.27, 0.50), (-2.29, 0.42)])                                                 # roof edge (plan)
ZT = pchip([(2.30, 0.27), (2.28, 0.36), (2.24, 0.42), (2.18, 0.47), (2.0, 0.53), (1.6, 0.58), (1.2, 0.615),
            (0.95, 0.655), (0.62, 0.87), (0.30, 1.04), (0.0, 1.085), (-0.30, 1.097), (-0.75, 1.085), (-1.2, 1.02),
            (-1.6, 0.88), (-1.95, 0.725), (-2.05, 0.722), (-2.12, 0.70), (-2.18, 0.64), (-2.23, 0.52),
            (-2.27, 0.40), (-2.29, 0.30)])                                                               # centreline top
D = pchip([(2.30, 0.012), (0.95, 0.012), (0.70, 0.03), (0.30, 0.04), (-1.2, 0.045), (-1.6, 0.03), (-1.95, 0.012),
           (-2.29, 0.012)])                                                                              # roof crown

def bump(y, c, r): return 0.5 + 0.5 * math.cos(math.pi * (y - c) / r) if abs(y - c) < r else 0.0
FLARE = lambda y: 0.035 * (bump(y, WB / 2, 0.62) + bump(y, -WB / 2, 0.62))      # wide fenders
SC = lambda y: 0.045 * bump(y, 0.0, 0.95)                                        # lower-door scallop depth

def section(y):
    zb, w, zsh, zbelt, zt, hb, hg = ZB(y), W(y), ZSH(y), ZBELT(y), ZT(y), HB(y), HG(y)
    d = D(y); zg = zt - d; wf = w + FLARE(y); zsill = zb + 0.13; z5 = zsh - 0.09
    t = min(max(0.35 + 0.25 * (0.95 - y) / 1.9, 0.35), 0.6)                     # scallop rises toward the rear
    side_glass = lambda f: (hb + f * (hg - hb), zbelt + f * (zg - zbelt))
    pts = [(0, zb), (wf - 0.12, zb), (wf - 0.03, zb + 0.05), (wf - 0.005, zsill),
           (wf - SC(y), zsill + t * (z5 - zsill)), (wf - 0.012, z5), (wf, zsh),          # p6 = shoulder crease
           (w - 0.045, zsh + 0.4 * (zbelt - zsh)), (hb, zbelt),                            # p8 = belt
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
            d = Vector(d).normalized(); p = hit(o, d)
            row.append(None if p is None else (bm.verts.new(p + d * off if inside else p - d * off), d))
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

# ── 2. Body_Paint / Glass ──
new_obj("Body_Paint", part(PAINT), C_BODY)
new_obj("Glass", part(GLASS), C_BODY, smooth=20)

# ── 3. Trim_Black: shell trim (skirts, B-pillar, window surrounds, cowl, arch liners, underbody) + front/rear parts ──
tb = part(TRIM)
g_lo = lambda x: 0.165 + 0.085 * (abs(x) / 0.44) ** 1.5                     # upper grille strip between the lights
g_hi = lambda x: 0.285 + 0.02 * abs(x) / 0.44
grid(tb, [[FRONT(x, z) for z in lin(g_lo(x), g_hi(x), 3)] for x in lin(-0.44, 0.44, 23)], 0.004)
hexes(tb, lambda x, z: g_lo(x) + 0.03 < z < g_hi(x) - 0.03 and abs(x) < 0.40, (-0.40, 0.40), (0.17, 0.27))
i_hw = lambda z: 0.60 + (0.50 - 0.60) * (z + 0.055) / 0.165                # lower intake, wider at the bottom
grid(tb, [[FRONT(u * i_hw(z), z) for z in lin(-0.055, 0.11, 5)] for u in lin(-1, 1, 25)], 0.004)
hexes(tb, lambda x, z: abs(x) < i_hw(z) - 0.035 and -0.04 < z < 0.09, (-0.58, 0.58), (-0.03, 0.09))
for sx in (-1, 1):                                                          # vertical corner vents
    grid(tb, [[FRONT(sx * x, z) for z in lin(-0.03, 0.17, 4)] for x in lin(0.80, 0.855, 3)], 0.004)
grid(tb, [[FRONT(x, z) for z in lin(-0.086, -0.058, 2)] for x in lin(-0.86, 0.86, 31)], 0.004)   # black lower lip
xs = lin(-0.86, 0.86, 21)                                                   # splitter: under the bumper, never past it
front = [hit(*FRONT(x, -0.08)) for x in xs]
sv = [[tb.verts.new((x, (p.y if p else 2.1) - 0.01, z)), tb.verts.new((x, 1.95, z))] for x, p in zip(xs, front) for z in (-0.107, -0.125)]
for i in range(len(xs) - 1):
    a, b = sv[2 * i], sv[2 * i + 1]; c, d = sv[2 * i + 2], sv[2 * i + 3]
    for q in ((a[0], c[0], c[1], a[1]), (b[0], b[1], d[1], d[0]), (a[0], b[0], d[0], c[0])): tb.faces.new(q)
grid(tb, [[DOWN(x, yy) for yy in lin(1.585, 1.645, 2)] for x in lin(-0.27, 0.27, 9)], 0.004)   # hood scoop slot
# rear: diffuser, fins, triple centre exhaust, corner reflector slots
grid(tb, [[REAR(x, z) for z in lin(-0.12, 0.04, 4)] for x in lin(-0.76, 0.76, 27)], 0.004)
for x in (-0.58, -0.30, 0.30, 0.58):
    p = hit(*REAR(x, -0.10)); yb = (p.y if p else -2.2) - 0.02
    box(tb, (x, (yb - 1.95) / 2, -0.13), (0.012, abs(yb + 1.95), 0.09))
for x, r in ((-0.125, 0.05), (0.0, 0.045), (0.125, 0.05)):
    p = hit(*REAR(x, -0.06)); ye = (p.y if p else -2.25) - 0.04
    c = bmesh.ops.create_cone(tb, cap_ends=True, segments=16, radius1=r, radius2=r, depth=0.16)
    bmesh.ops.rotate(tb, verts=c["verts"], cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, 'X'))
    bmesh.ops.translate(tb, verts=c["verts"], vec=(x, ye + 0.08, -0.06))
for sx in (-1, 1):
    grid(tb, [[REAR(sx * x, z) for z in lin(0.0, 0.20, 4)] for x in lin(0.815, 0.85, 3)], 0.004)
new_obj("Trim_Black", tb, C_BODY)

# ── 4. Lights ──
lf = bmesh.new()
for sx in (-1, 1):   # slim headlights from the grille edge, wrapping round the front corners onto the fenders
    cols = []
    for a in lin(0, 80, 17):
        s = a / 80; zlo, zhi = 0.235 + 0.095 * s, 0.31 + 0.06 * s
        if s > 0.85: zlo = zlo + (zhi - zlo) * (s - 0.85) / 0.15 * 0.6
        o = Vector((sx * 0.40, 1.75, 0)); d = Vector((sx * math.sin(math.radians(a)), math.cos(math.radians(a)), 0))
        cols.append([(o + Vector((0, 0, z)), d) for z in lin(zlo, zhi, 3)])
    grid(lf, cols, 0.004, inside=True)
new_obj("Lights_Front", lf, C_BODY)

lr = bmesh.new()
for sx in (-1, 1):   # taillights wrapping round onto the rear quarters
    cols = []
    for a in lin(0, 86, 18):
        zlo = 0.555 if a <= 25 else (0.555 - 0.065 * (a - 25) / 40 if a <= 65 else 0.49 + 0.075 * (a - 65) / 21)
        zhi = 0.615 if a <= 60 else 0.615 - 0.012 * (a - 60) / 26
        o = Vector((sx * 0.42, -1.72, 0)); d = Vector((sx * math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
        cols.append([(o + Vector((0, 0, z)), d) for z in lin(zlo, zhi, 3)])
    grid(lr, cols, 0.004, inside=True)
    grid(lr, [[REAR(sx * x, z) for z in lin(0.03, 0.12, 2)] for x in lin(0.825, 0.84, 2)], 0.008)  # reflectors
grid(lr, [[REAR(x, z) for z in lin(0.597, 0.613, 2)] for x in lin(-0.44, 0.44, 15)], 0.006)          # light bar
new_obj("Lights_Rear", lr, C_BODY)

# ── 5. Wing: swan-neck stands from the tailgate, holding the plane from above ──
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

wg = bmesh.new()
WING = [(-1.80, 0.935), (-1.86, 0.958), (-1.95, 0.966), (-2.04, 0.966), (-2.12, 0.978),
        (-2.12, 0.962), (-2.04, 0.944), (-1.95, 0.938), (-1.86, 0.932)]
L = [wg.verts.new((-0.72, y, z)) for y, z in WING]; Rv = [wg.verts.new((0.72, y, z)) for y, z in WING]
wg.faces.new(L); wg.faces.new(list(reversed(Rv)))
for i in range(len(WING)): j = (i + 1) % len(WING); wg.faces.new((L[i], Rv[i], Rv[j], L[j]))
for sx in (-1, 1):
    box(wg, (sx * 0.726, -1.96, 0.935), (0.012, 0.27, 0.09))                  # end plates
    hz = hit(*DOWN(sx * 0.58, -1.99)); hz = hz.z if hz else 0.72
    ctrl = [Vector((sx * 0.58, y, z)) for y, z in ((-1.99, hz - 0.01), (-2.07, hz + 0.07), (-2.15, 0.84), (-2.18, 0.93),
            (-2.17, 1.00), (-2.12, 1.025), (-2.04, 1.015), (-1.99, 0.975))]
    sweep(wg, chaikin(ctrl), 0.012, 0.024)
bmesh.ops.recalc_face_normals(wg, faces=wg.faces)
new_obj("Wing", wg, C_BODY)

# ── 6. Mirrors: on the doors at the base of the A-pillars ──
mr = bmesh.new()
for sx in (-1, 1):
    s = bmesh.ops.create_uvsphere(mr, u_segments=14, v_segments=8, radius=1.0)
    c = Vector((sx * 1.01, 0.79, 0.715))
    for v in s["verts"]:
        sq = lambda t: math.copysign(abs(t) ** 0.6, t)                        # squarer, rounded housing
        v.co = Vector((sq(v.co.x) * 0.09, sq(v.co.y) * 0.06, sq(v.co.z) * 0.052)) + c
        v.co.y = max(v.co.y, c.y - 0.02)                                       # flat glass face to the rear
    box(mr, (sx * 0.95, 0.80, 0.672), (0.075, 0.05, 0.03), Matrix.Rotation(sx * 0.35, 4, 'Y'))   # stalk into the door
new_obj("Mirrors", mr, C_BODY)

# ── 7. Placeholder wheels at the exact A-Chassis positions (unchanged) ──
for name, sx, sy in (("Wheel_FL", -1, 1), ("Wheel_FR", 1, 1), ("Wheel_RL", -1, -1), ("Wheel_RR", 1, -1)):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=WR, radius2=WR, depth=WW)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, 'Y'))
    o = new_obj(name, bm, C_WHEELS, "Wheel", smooth=30); o.location = (sx * TRACK / 2, sy * WB / 2, 0)

seat = bpy.data.objects.new("DriveSeat_Origin", None); seat.empty_display_type = 'ARROWS'; seat.empty_display_size = 0.5
ROOT.objects.link(seat)
full.free()
bpy.context.view_layer.update()

# ── report ──
def bounds(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    return Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)])
lo, hi = bounds([bpy.data.objects["Body_Paint"]])
print("BODY_PAINT studs  W %.2f  L %.2f  H %.2f" % ((hi.x - lo.x) / ST, (hi.y - lo.y) / ST, (hi.z - GROUND) / ST))
dg = bpy.context.evaluated_depsgraph_get()
tris = {o.name: sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).data.polygons)
        for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith(("CUT_", "REF_"))}
print("TRIS", tris, "total", sum(tris.values()))
print("STATIONS", len(ys))
