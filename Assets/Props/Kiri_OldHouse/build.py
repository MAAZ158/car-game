# Kiri_OldHouse: old two-storey wooden house behind a garden wall with a small roofed gate (Kirigaoka back lanes). Lot exactly 8.40 x 8.40 m,
# front -Y, centred on the origin; house 6.6 x 5.6 m in the back right corner (x -2.4..4.2, y -1.4..4.2).
# Body (precise collider, Kirigaoka sheet): plaster garden wall with a tiled top, gate with posts, beam, gabled roof and two lattice doors folded in,
# planked house with corner posts and plaster panels, hip-and-gable roof with its ridge front to back (wooden gable to the street), short tiled
# roof between the floors, lattice door, window bars, railing, lantern frame, tree, mossy ground, stepping stones, pots.
# Windows (neon, one warm colour): house windows, the door's lattice and the lantern, joined by triangles hidden inside the house.
# Helpers (Faces, wall, roll) as in Kiri_RowHouse / Kiri_CornerStore. Only the garden and house walls touch z = 0.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from lib import *
from math import hypot, atan2
import bmesh

kirigaoka_sheet()
L2 = 4.2                                                               # half the lot
HX0, HX1, HY0, HY1, HW = -2.4, 4.2, -1.4, 4.2, 4.5                     # house walls, top under the soffit
GH = 1.62                                                              # garden wall body (tiled top to about 1.72)
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
flat = lambda c: (lambda s, t: sheet_uv("flat_"+c, .5, .5))
fw, bk, dg, gr = flat("dark_wood"), flat("black"), flat("dark_grey"), flat("grey")
VC0, VC1 = .17, .28                                                    # the plaster strip's clean middle: under the rain stains, above the dirty foot

class Faces:
    """faces with their own uvs; each face is turned to point along `normal`"""
    def __init__(s): s.v, s.f, s.uv = [], [], []
    def add(s, pts, uvs, normal):
        pts = [Vector(p) for p in pts]; uvs = list(uvs); n = (pts[1]-pts[0]).cross(pts[-1]-pts[0])
        if n.dot(Vector(normal)) < 0: pts, uvs = pts[::-1], uvs[::-1]
        i = len(s.v); s.v += pts; s.f.append(list(range(i, i+len(pts)))); s.uv += uvs
    def quad(s, O, ex, ey, s0, s1, t0, t1, uv):
        """rectangle O + ex*s + ey*t over [s0, s1] x [t0, t1], facing ex x ey; uv(s, t)"""
        st = [(s0, t0), (s1, t0), (s1, t1), (s0, t1)]; s.add([O+ex*a+ey*b for a, b in st], [uv(a, b) for a, b in st], ex.cross(ey))
    def box(s, x0, x1, y0, y1, z0, z1, uv, sides="xXyYzZ", front=None):
        """axis box; sides: x = -X face, X = +X face, y, Y, z, Z likewise; front: uv(a, b) for the -Y face, 0..1 across it"""
        P = lambda x, y, z: Vector((x, y, z))
        if "y" in sides: s.quad(P(x0, y0, z0), X, Z, 0, x1-x0, 0, z1-z0, front and (lambda a, b: front(a/(x1-x0), b/(z1-z0))) or uv)
        if "Y" in sides: s.quad(P(x1, y1, z0), -X, Z, 0, x1-x0, 0, z1-z0, uv)
        if "x" in sides: s.quad(P(x0, y1, z0), -Y, Z, 0, y1-y0, 0, z1-z0, uv)
        if "X" in sides: s.quad(P(x1, y0, z0), Y, Z, 0, y1-y0, 0, z1-z0, uv)
        if "Z" in sides: s.quad(P(x0, y0, z1), X, Y, 0, x1-x0, 0, y1-y0, uv)
        if "z" in sides: s.quad(P(x0, y1, z0), X, -Y, 0, x1-x0, 0, y1-y0, uv)
    def obj(s, name):
        o = mesh(name, s.v, s.f); o.data.uv_layers[0].data.foreach_set("uv", [c for p in s.uv for c in p]); return o

B, W = Faces(), Faces()                                                # Body, Windows

def wall(O, ex, L, bands, holes, top=HW):
    """wall face O + ex*s + Z*t (s 0..L, t 0..top) in sheet strips by height band (t0, t1, strip, v0, v1), with recessed holes
    (s0, s1, t0, t1, depth, back, sides): back "neon" gives a glowing back panel (Windows), else a uv; sides: uv of the recess faces"""
    sc = sorted({0, L}|{h[i] for h in holes for i in (0, 1)}); tc = sorted({0, top}|{b[i] for b in bands for i in (0, 1)}|{h[i] for h in holes for i in (2, 3)})
    for s0, s1 in zip(sc, sc[1:]):
        for t0, t1 in zip(tc, tc[1:]):
            sm, tm = (s0+s1)/2, (t0+t1)/2
            if any(h[0] < sm < h[1] and h[2] < tm < h[3] for h in holes): continue
            b0, b1, reg, v0, v1 = next(b for b in bands if b[0] <= tm <= b[1])
            B.quad(O, ex, Z, s0, s1, t0, t1, lambda a, b, b0=b0, b1=b1, reg=reg, v0=v0, v1=v1: sheet_uv(reg, a, v0+(v1-v0)*(b-b0)/(b1-b0)))
    backs, n = [], ex.cross(Z)
    for s0, s1, t0, t1, d, back, sw in holes:
        P = lambda a, b, k=0: O+ex*a+Z*b-n*d*k; u = [sw(0, 0)]*4
        B.add([P(s0, t1), P(s1, t1), P(s1, t1, 1), P(s0, t1, 1)], u, -Z)
        if t0 > 0: B.add([P(s0, t0), P(s1, t0), P(s1, t0, 1), P(s0, t0, 1)], u, Z)
        B.add([P(s0, t0), P(s0, t1), P(s0, t1, 1), P(s0, t0, 1)], u, ex)
        B.add([P(s1, t0), P(s1, t1), P(s1, t1, 1), P(s1, t0, 1)], u, -ex)
        bk_ = [P(s0, t0, 1), P(s1, t0, 1), P(s1, t1, 1), P(s0, t1, 1)]
        if back == "neon": W.add(bk_, [(0, 0)]*4, n)
        else: B.add(bk_, [back(0, 0)]*4, n)
        backs.append(bk_)
    return backs

K = .38; sl = lambda d, k=K: d*hypot(1, k)/3.3                         # roof pitch; slope metres -> roof strip (3.3 m up the strip)
TE = lambda a, b: sheet_uv("tile_ends", a+2/14, b)                     # tile-end discs under the rolls
def roll(p0, p1, c, n, s, k=K):
    """a round tile roll from the eave p0 up the roof to p1 (c across it, n the roof normal, s its place on the roof strip), closed at the eave"""
    r, h = .075, .065; off = [c*-r, c*-.5*r+n*h, c*.5*r+n*h, c*r]; d = min(sl((p1-p0).length, k), .72)
    for o, q in zip(off, off[1:]): B.add([p0+o, p0+q, p1+q, p1+o], [sheet_uv("roof", s, t) for t in (0, 0, d, d)], (o+q).normalized())
    B.add([p0+o for o in off], [TE(s, .5)]*4, -(p1-p0))

# ---- garden wall: 0.2 thick, concrete foot, cream plaster (the strip's dirty foot only here, at the bottom), small two-sided tiled top
GB = [(0, .2, "concrete", 0, 1), (.2, GH, "cream_plaster", 0, VC1)]
def gwall(p0, p1, ends, c0, m0, c1, m1):
    """wall body p0..p1 (end faces, with the concrete foot, at the ends listed in `ends`); tiled top c0..c1 along the same line, each end cut
    square (m = 0, with a gable end if that end is open) or mitred (m = +-1: at lateral offset w the end moves m*w along the wall)"""
    p0, p1, c0, c1 = (Vector((*p, 0)) for p in (p0, p1, c0, c1)); L = (p1-p0).length; d = (p1-p0)/L; n = Vector((-d.y, d.x, 0))
    wall(p0-n*.1, d, L, GB, [], GH); wall(p1+n*.1, -d, L, GB, [], GH)
    if "0" in ends: wall(p0+n*.1, -n, .2, GB, [], GH)
    if "1" in ends: wall(p1-n*.1, n, .2, GB, [], GH)
    P = lambda e, m, w, z: e+n*w+d*(m*w)+Z*z; a_ = lambda v: (v-c0).dot(d)
    for sg in (-1, 1):
        o, i = sg*.18, sg*.1
        q = [P(c0, m0, o, GH), P(c1, m1, o, GH), P(c1, m1, 0, GH+.1), P(c0, m0, 0, GH+.1)]
        B.add(q, [sheet_uv("roof", a_(v), sl(.18)*(v.z-GH)/.1) for v in q], n*sg+Z*1.8)
        q = [P(c0, m0, o, GH-.04), P(c1, m1, o, GH-.04), P(c1, m1, o, GH), P(c0, m0, o, GH)]
        B.add(q, [TE(a_(v), (v.z-GH+.04)/.04) for v in q], n*sg)
        B.add([P(c0, m0, i, GH), P(c1, m1, i, GH), P(c1, m1, o, GH-.04), P(c0, m0, o, GH-.04)], [dg(0, 0)]*4, -Z)
    for e, m, sg, c in ((c0, m0, -1, "0"), (c1, m1, 1, "1")):
        if c in ends and m == 0: B.add([P(e, 0, -.18, GH), P(e, 0, .18, GH), P(e, 0, 0, GH+.1)], [dg(0, 0)]*3, d*sg)
GX0, GX1 = .6, 2.0                                                     # gate opening, right of the centre
gwall((-L2, -4.1), (GX0, -4.1), "01", (-4.1, -4.1), 1, (GX0, -4.1), 0); gwall((GX1, -4.1), (L2, -4.1), "01", (GX1, -4.1), 0, (4.1, -4.1), -1)
gwall((4.1, -4.0), (4.1, HY0), "", (4.1, -4.1), 1, (4.1, HY0), 0); gwall((-4.1, -4.0), (-4.1, L2), "1", (-4.1, -4.1), -1, (-4.1, 4.1), 1)
gwall((-4.0, 4.1), (HX0, 4.1), "", (-4.1, 4.1), -1, (HX0, 4.1), 0)

# ---- gate: two dark posts, a cross beam, a small gabled tiled roof (top about 2.95), two lattice doors folded in
for x0, x1 in ((GX0-.12, GX0), (GX1, GX1+.12)): B.box(x0, x1, -4.26, -3.94, .02, 2.0, fw, "xXyY")
B.box(GX0-.25, GX1+.25, -4.26, -3.94, 2.0, 2.07, fw, "xXyYz")
gx0, gx1, gxr, gz0, gk, th = .15, 2.45, 1.3, 2.45, .4, .07; gz2 = gz0+gk*(gxr-gx0); gy0, gy1 = -4.5, -3.7
for sx, xe in ((-1, gx0), (1, gx1)):
    B.add([(xe, gy0, gz0), (xe, gy1, gz0), (gxr, gy1, gz2), (gxr, gy0, gz2)], [sheet_uv("roof", y, sl(abs(x-xe), gk)) for x, y in ((xe, gy0), (xe, gy1), (gxr, gy1), (gxr, gy0))], (sx*gk, 0, 1))
    B.add([(xe, gy0, gz0-th), (xe, gy1, gz0-th), (gxr, gy1, gz2-th), (gxr, gy0, gz2-th)], [fw(0, 0)]*4, (-sx*gk, 0, -1))
    B.add([(xe, gy0, gz0-th), (xe, gy1, gz0-th), (xe, gy1, gz0), (xe, gy0, gz0)], [TE(y, t) for y, t in ((gy0, 0), (gy1, 0), (gy1, 1), (gy0, 1))], (sx, 0, 0))
    for y, sy in ((gy0, -1), (gy1, 1)): B.add([(xe, y, gz0-th), (gxr, y, gz2-th), (gxr, y, gz2), (xe, y, gz0)], [fw(0, 0)]*4, (0, sy, 0))
B.box(gxr-.06, gxr+.06, gy0, gy1, gz2-.03, gz2+.05, dg, "xXyYZ")
rz = lambda x: gz0-th+gk*min(x-gx0, gx1-x)
for y, sy in ((-4.26, -1), (-3.94, 1)):                                # cream plaster gable, a short dark centre post on it
    g = [(.35, y, 2.07), (2.25, y, 2.07), (2.25, y, rz(2.25)), (gxr, y, gz2-th), (.35, y, rz(.35))]
    B.add(g, [sheet_uv("cream_plaster", x, VC0+(VC1-VC0)*(z-2.07)/(gz2-th-2.07)) for x, _, z in g], (0, sy, 0))
    B.quad(Vector((0, y+sy*.005, 0)), X*-sy, Z, -sy*(gxr-.03), -sy*(gxr+.03), 2.07, 2.5, fw) if sy > 0 else B.quad(Vector((0, y-.005, 0)), X, Z, gxr-.03, gxr+.03, 2.07, 2.5, fw)
lat = lambda a, b: sheet_uv("lattice", a, (b-.06)/1.88)
for x0 in (GX0, GX1-.04): B.box(x0, x0+.04, -3.94, -3.24, .06, 1.94, lat, "xXYZ")       # lattice doors, standing open against the garden

# ---- garden: mossy ground, a stone at the gate, 4 stepping stones, a round tree in the front left corner, two pots outside the gate
mo = flat("moss")
for x0, x1, y0, y1 in ((-4.0, 4.0, -4.0, HY0), (-4.0, HX0, HY0, 4.0)): B.add([(x0, y0, .02), (x1, y0, .02), (x1, y1, .02), (x0, y1, .02)], [mo(0, 0)]*4, Z)
B.add([(GX0, -4.2, .02), (GX1, -4.2, .02), (GX1, -4.0, .02), (GX0, -4.0, .02)], [gr(0, 0)]*4, Z)
for cx, cy in ((1.3, -3.6), (1.25, -3.0), (1.35, -2.4), (1.3, -1.95)):
    B.add([(cx+.22*cos(a), cy+.2*sin(a), .028) for a in (2*pi*i/6+.3 for i in range(6))], [gr(0, 0)]*6, Z)
trunk = tube_along([(-3.2, -3.2, .02), (-3.15, -3.1, 1.5), (-3.1, -3.0, 2.9)], [.12, .1, .07], 6)
trunk.data.uv_layers[0].data.foreach_set("uv", [c for l in trunk.data.loops for c in sheet_uv("flat_brown", .5, .5)])
leafy = []
def leaf_uv(o):
    """box projection per face: the two axes across the face's main direction, 1.5 m per leaves cell, centred (clumps stay within 0.75 m)"""
    me = o.data; uv = []
    for f in me.polygons:
        ax = max(range(3), key=lambda k: abs(f.normal[k])); u, v = [k for k in range(3) if k != ax]
        uv += [c for li in f.loop_indices for c in sheet_uv("leaves", .5+me.vertices[me.loops[li].vertex_index].co[u]/1.5, .5+me.vertices[me.loops[li].vertex_index].co[v]/1.5)]
    me.uv_layers[0].data.foreach_set("uv", uv)
for cx, cy, cz, r, rz_, tx in ((-3.1, -3.0, 3.25, .75, 0, 0), (-2.6, -3.1, 2.95, .55, .5, .35), (-3.45, -2.55, 3.0, .55, 1.0, -.3), (-3.0, -3.25, 3.75, .45, .25, .2)):
    o = lathe([(0, -r), (.8*r, -.6*r), (r, .05*r), (.75*r, .65*r), (0, r)], 6); leaf_uv(o)
    o.location = (cx, cy, cz); o.rotation_euler = (tx, 0, rz_); leafy.append(o)
for x in (2.45,):                                                      # one pot (the second was cut for the triangle budget)
    k = .9; pot = lathe([(.12*k, .02), (.16*k, .42*k)], 6); top = lathe([(0, .42*k), (.24*k, .5*k), (.2*k, .85*k), (0, 1.0*k)], 6)
    for o, uv in ((pot, lambda co: sheet_uv("flat_terracotta", .5, .5)), (top, lambda co: sheet_uv("leaves", (atan2(co.y, co.x)/(2*pi)) % 1, min(1, co.z/(1.0*k))))):
        o.data.uv_layers[0].data.foreach_set("uv", [c for l in o.data.loops for c in uv(o.data.vertices[l.vertex_index].co)]); o.location = (x, -4.3, 0); leafy.append(o)

# ---- house walls: dark planks (the strip's dirty foot only at the bottom), cream plaster on the upper left side; windows recessed, glow behind
PL = [(0, .2, "concrete", 0, 1), (.2, 3.2, "dark_planks", 0, 1), (3.2, HW, "dark_planks", .25, 1)]
LP = [(0, .2, "concrete", 0, 1), (.2, 3.2, "dark_planks", 0, 1), (3.2, HW, "cream_plaster", VC0, VC1)]
front = wall(Vector((HX0, HY0, 0)), X, 6.6, PL, [(.4, 2.6, .9, 2.4, .12, "neon", fw), (3.0, 4.4, 0, 2.3, .12, fw, fw), (.6, 4.6, 3.45, 4.3, .12, "neon", fw)])
left = wall(Vector((HX0, HY1, 0)), -Y, 5.6, LP, [(2.2, 3.8, 3.45, 4.2, .1, "neon", fw)])
right = wall(Vector((HX1, HY0, 0)), Y, 5.6, PL, [(2.4, 3.2, 3.5, 4.1, .08, "neon", fw)])
back = wall(Vector((HX1, HY1, 0)), -X, 6.6, PL, [(4.2, 5.0, 3.5, 4.1, .08, "neon", fw)])   # back door cut for the triangle budget
for xs, sx in ((HX0, -1), (HX1, 1)):                                   # dark corner posts, 0.04 proud
    for ys, sy in ((HY0, -1), (HY1, 1)):
        x0, x1 = sorted((xs-sx*.1, xs+sx*.04)); y0, y1 = sorted((ys-sy*.1, ys+sy*.04))
        B.box(x0, x1, y0, y1, .02, HW, fw, ("X" if sx > 0 else "x")+("Y" if sy > 0 else "y")+("x" if sx > 0 else "X")+("y" if sy > 0 else "Y"))
B.box(HX0-.03, HX0, HY0, HY1, 3.15, 3.25, fw, "xzZ")                    # beam under the plaster panel
gy = HY0+.12                                                           # front glow plane
# ground floor: wide window with flat bars (3 cm, on the glow), lattice sliding door in line with the gate, lantern, step
for x in (-1.56, -1.12, -.68, -.24): B.box(x-.02, x+.02, gy-.03, gy, .9, 2.4, fw, "yxX")
for z in (1.38, 1.9): B.box(-2.0, .2, gy-.03, gy, z, z+.03, fw, "y")                          # two thin straight cross bars, front faces
B.box(GX0, GX1, HY0+.02, gy, .02, .7, fw, "yZ", front=lambda a, b: sheet_uv("dark_planks", a*1.4, b)); B.box(GX0, GX1, HY0+.02, gy-.03, .7, .76, fw, "yzZ")
W.add([(GX0, gy-.005, .76), (GX1, gy-.005, .76), (GX1, gy-.005, 2.3), (GX0, gy-.005, 2.3)], [(0, 0)]*4, -Y)   # door glow above the panels
for k in range(1, 14):
    x = GX0+.1*k
    if abs(x-1.3) > .05: B.box(x-.025, x+.025, gy-.025, gy-.005, .76, 2.3, fw, "yx")      # 2 cm deep, 1 cm in front of the glow, half wood
B.box(1.27, 1.33, HY0+.02, gy-.01, .76, 2.3, fw, "yxX")
W.box(2.17, 2.35, HY0-.2, HY0, 1.88, 2.14, flat("paper"), "xXyzZ")
B.box(2.16, 2.36, HY0-.21, HY0, 2.14, 2.19, bk, "xXyzZ"); B.box(2.16, 2.36, HY0-.21, HY0, 1.83, 1.88, bk, "xXyzZ")
for xa, xb in ((2.165, 2.185), (2.335, 2.355)): B.box(xa, xb, HY0-.205, HY0-.18, 1.88, 2.14, bk, "yxX")
B.box(.5, 2.1, HY0-.35, HY0, .02, .15, gr, "xXyZ")
# upstairs: 4 panes with thin bars, a low railing on a ledge, a dark plank panel beside it
for x in (-.8, .2, 1.2): B.box(x-.025, x+.025, gy-.03, gy, 3.45, 4.3, fw, "yxX")
B.box(-1.8, 2.2, gy-.03, gy, 3.86, 3.9, fw, "yzZ")
for x in (-1.3, -.3, .7, 1.7): B.box(x-.015, x+.015, gy-.025, gy, 3.45, 4.3, fw, "y")         # a thin bar in the middle of each pane
for x0 in (-1.8, 1.2): B.quad(Vector((0, gy-.004, 0)), X, Z, x0, x0+1.0, 3.45, 4.3, flat("paper"))   # paper curtains over a quarter at each end
B.box(-1.9, 2.3, HY0-.3, HY0, 3.3, 3.36, fw, "xXyzZ")
for x in (-1.87, -.8, .2, 1.2, 2.27): B.box(x-.03, x+.03, HY0-.28, HY0-.22, 3.36, 3.8, fw, "yxX")
for z in (3.52, 3.76): B.box(-1.9, 2.3, HY0-.28, HY0-.22, z, z+.04, fw, "yZ")
for k in range(35):                                                    # thin balusters, front faces only
    x = -1.84+.12*k+.06
    if min(abs(x-p) for p in (-1.87, -.8, .2, 1.2, 2.27)) > .05: B.quad(Vector((0, HY0-.27, 0)), X, Z, x-.012, x+.012, 3.36, 3.76, fw)
B.quad(Vector((0, HY0-.002, 0)), X, Z, 2.5, 3.9, 3.45, 4.3, lambda a, b: sheet_uv("dark_planks", a, .3+.7*(b-3.45)/.85))
for x0, x1, z0, z1 in ((2.44, 3.96, 3.39, 3.45), (2.44, 3.96, 4.3, 4.36), (2.44, 2.5, 3.45, 4.3), (3.9, 3.96, 3.45, 4.3)): B.box(x0, x1, HY0-.04, HY0, z0, z1, fw, "xXyzZ")
# side and back windows: a centre post and a cross bar, 3 cm, on the glow
B.box(HX0+.1-.03, HX0+.1, 1.17, 1.23, 3.45, 4.2, fw, "xyY"); B.box(HX0+.1-.03, HX0+.1, .4, 2.0, 3.81, 3.85, fw, "xzZ")
B.box(HX1-.08, HX1-.05, 1.37, 1.43, 3.5, 4.1, fw, "XyY"); B.box(HX1-.08, HX1-.05, 1.0, 1.8, 3.78, 3.82, fw, "XzZ")
B.box(-.03, .03, HY1-.08, HY1-.05, 3.5, 4.1, fw, "YxX"); B.box(-.4, .4, HY1-.08, HY1-.05, 3.78, 3.82, fw, "YzZ")

# ---- main roof: ridge front to back; big slopes left and right, short tiled eaves front and back below wooden-and-plaster gables.
# Eaves 0.5 out at the front and left (inside the lot), 0.10 on the right, 0.30 at the back; a 0.22 m edge; tile rolls on the front eave only
XE0, XE1, YE0, YE1, HD, Z0, ZF = HX0-.5, HX1+.1, HY0-.5, HY1+.3, .5, 4.62, 4.4
XR = (XE0+XE1)/2; Z2 = Z0+K*(XR-XE0); YG0, YG1, Z1 = YE0+HD, YE1-HD, Z0+K*HD
for sx, xe, xg in ((-1, XE0, XE0+HD), (1, XE1, XE1-HD)):
    xm = (xe+XR)/2; zm = (Z0+Z2)/2                                     # two bands up the slope: each fits the 3.3 m roof strip
    low = [(xe, YE0, Z0), (xe, YE1, Z0), (xg, YG1, Z1), (xm, YG1, zm), (xm, YG0, zm), (xg, YG0, Z1)]
    B.add(low, [sheet_uv("roof", y, sl(abs(x-xe))) for x, y, z in low], (sx*K, 0, 1))
    B.add([(xm, YG0, zm), (xm, YG1, zm), (XR, YG1, Z2), (XR, YG0, Z2)], [sheet_uv("roof", y, sl(abs(x-xm))) for x, y in ((xm, YG0), (xm, YG1), (XR, YG1), (XR, YG0))], (sx*K, 0, 1))
    B.add([(xe, YE0, ZF), (xe, YE1, ZF), (xe, YE1, Z0), (xe, YE0, Z0)], [TE(y, t) for y, t in ((YE0, 0), (YE1, 0), (YE1, 1), (YE0, 1))], (sx, 0, 0))
    xw = HX0 if sx < 0 else HX1
    B.add([(xw, HY0, HW), (xw, HY1, HW), (xe, YE1, ZF), (xe, YE0, ZF)], [sheet_uv("dark_planks", y, t) for y, t in ((HY0, 1), (HY1, 1), (YE1, 0), (YE0, 0))], -Z)
for sy, ye, yg, yw in ((-1, YE0, YG0, HY0), (1, YE1, YG1, HY1)):
    B.add([(XE0, ye, Z0), (XE1, ye, Z0), (XE1-HD, yg, Z1), (XE0+HD, yg, Z1)], [sheet_uv("roof", x, sl(abs(y-ye))) for x, y in ((XE0, ye), (XE1, ye), (XE1-HD, yg), (XE0+HD, yg))], (0, sy*K, 1))
    B.add([(XE0, ye, ZF), (XE1, ye, ZF), (XE1, ye, Z0), (XE0, ye, Z0)], [TE(x, t) for x, t in ((XE0, 0), (XE1, 0), (XE1, 1), (XE0, 1))], (0, sy, 0))
    B.add([(HX0, yw, HW), (HX1, yw, HW), (XE1, ye, ZF), (XE0, ye, ZF)], [sheet_uv("dark_planks", x, t) for x, t in ((HX0, 1), (HX1, 1), (XE1, 0), (XE0, 0))], -Z)
    g = [(XE0+HD, yg, Z1), (XE1-HD, yg, Z1), (XR, yg, Z2)]             # gable: cream plaster, dark boards along its sloping edges
    B.add(g, [sheet_uv("cream_plaster", x, VC0+(VC1-VC0)*(z-Z1)/(Z2-Z1)) for x, y, z in g], (0, sy, 0))
    for xa in (XE0+HD, XE1-HD):
        p0, p1 = Vector((xa, yg, Z1)), Vector((XR, yg, Z2)); o, dn = Vector((0, sy*.03, 0)), Vector((0, 0, -.18))
        B.add([p0+o, p1+o, p1+o+dn, p0+o+dn], [fw(0, 0)]*4, (0, sy, 0)); B.add([p0, p1, p1+o, p0+o], [fw(0, 0)]*4, (0, 0, 1))
    B.add([(XE0+HD, yg+sy*.03, Z1-.18), (XE1-HD, yg+sy*.03, Z1-.18), (XE1-HD, yg+sy*.03, Z1), (XE0+HD, yg+sy*.03, Z1)], [fw(0, 0)]*4, (0, sy, 0))   # tie beam
nf = Vector((0, -K, 1)).normalized()
for x in (XR+k*4/14 for k in range(-13, 14)):                          # rolls on the front eave, up to the gable line or the hip
    y1 = min(YG0, YE0+(x-XE0), YE0+(XE1-x))
    if y1-YE0 > .2: roll(Vector((x, YE0+.03, Z0+K*.03)), Vector((x, y1, Z0+K*(y1-YE0))), X, nf, x)
cap = [(-.15, Z2-.04), (-.08, Z2+.12), (.08, Z2+.12), (.15, Z2-.04)]    # low ridge cap with small round end tiles
for (x0, z0), (x1, z1) in zip(cap, cap[1:]): B.add([(XR+x0, YG0, z0), (XR+x0, YG1, z0), (XR+x1, YG1, z1), (XR+x1, YG0, z1)], [dg(0, 0)]*4, (x0+x1, 0, 1))
for yy, sy in ((YG0, -1), (YG1, 1)):
    B.add([(XR+x, yy, z) for x, z in cap], [dg(0, 0)]*4, (0, sy, 0))
    B.add([(XR+.1*cos(a), yy+sy*.005, Z2+.06+.1*sin(a)) for a in (2*pi*i/8 for i in range(8))], [dg(0, 0)]*8, (0, sy, 0))

# ---- short tiled roof across the house front between the floors, 0.5 deep (its rolls were cut for the triangle budget: texture only)
P0, P1, PF, PD = 3.15, 2.95, 2.85, .5; KP = (P0-P1)/PD; PX0, PX1 = HX0-.15, HX1+.1
B.add([(PX0, HY0, P0), (PX1, HY0, P0), (PX1, HY0-PD, P1), (PX0, HY0-PD, P1)], [sheet_uv("roof", x, t) for x, t in ((PX0, sl(PD, KP)), (PX1, sl(PD, KP)), (PX1, 0), (PX0, 0))], (0, -KP, 1))
B.add([(PX0, HY0-PD, PF), (PX1, HY0-PD, PF), (PX1, HY0-PD, P1), (PX0, HY0-PD, P1)], [TE(x, t) for x, t in ((PX0, 0), (PX1, 0), (PX1, 1), (PX0, 1))], -Y)
B.add([(PX0, HY0, PF), (PX1, HY0, PF), (PX1, HY0-PD, PF), (PX0, HY0-PD, PF)], [fw(0, 0)]*4, -Z)
for xx, sx in ((PX0, -1), (PX1, 1)): B.add([(xx, HY0, PF), (xx, HY0, P0), (xx, HY0-PD, P1), (xx, HY0-PD, PF)], [fw(0, 0)]*4, (sx, 0, 0))

# ---- hidden joins: a triangle from an edge of every glowing piece to a point inside the house, so Windows is one connected mesh
HUB = Vector((.9, 1.4, 2.0))
for bk_ in (front[0], front[2], left[0], right[0], back[0]): W.add([bk_[0], bk_[1], HUB], [(0, 0)]*3, Z)
W.add([Vector((GX0, gy-.005, 2.3)), Vector((GX1, gy-.005, 2.3)), HUB], [(0, 0)]*3, Z)
W.add([Vector((2.17, HY0, 1.88)), Vector((2.35, HY0, 1.88)), HUB], [(0, 0)]*3, Z)

part("Body", [B.obj("Body"), trunk]+leafy); win = part("Windows", [W.obj("Windows")])
bm = bmesh.new(); bm.from_mesh(win.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(win.data); bm.free()
