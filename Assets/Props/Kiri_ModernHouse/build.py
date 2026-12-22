# Kiri_ModernHouse: modern two-storey Japanese house behind a low block wall (Kirigaoka avenues). Lot exactly 6.72 x 7.84 m, front -Y,
# centred on the origin; house full width, y -3.0..3.92; the 0.92 m front strip holds the low wall, planters and steps.
# Body (box collider, Kirigaoka sheet): off-white plaster upstairs, dark trim, roof edges and soffits, lower roof's wood underside, window
# recesses and bars, paper curtains, wood slat panel, door, low wall, posts, mailbox, fence, steps, planters, tree, shrubs, drainpipe, AC.
# Windows (neon, one warm colour): windows, door slits, lantern; joined by triangles hidden inside the house.
# Siding (sheet's shutter strip, tinted charcoal): ground-floor walls, both roof surfaces, roof caps, lantern cap.
# Helpers (Faces, wall) as in Kiri_OldHouse; wall() here merges each column into one quad per band. Only the walls touch z = 0.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from lib import *
from math import hypot
import bmesh

kirigaoka_sheet()
XW, YF, YB, HW = 3.36, -3.0, 3.92, 5.45                                # house walls, top under the soffit
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
flat = lambda c: (lambda s, t: sheet_uv("flat_"+c, .5, .5))
fw, bk, dg, gr, wd, pa = flat("dark_wood"), flat("black"), flat("dark_grey"), flat("light_grey"), flat("wood"), flat("paper")
VC0, VC1 = .17, .28                                                    # the plaster strip's clean middle
sd = lambda a, b: sheet_uv("shutter", a, .5)                           # siding colour for small pieces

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
    def box(s, x0, x1, y0, y1, z0, z1, uv, sides="xXyYzZ"):
        """axis box; sides: x = -X face, X = +X face, y, Y, z, Z likewise"""
        P = lambda x, y, z: Vector((x, y, z))
        if "y" in sides: s.quad(P(x0, y0, z0), X, Z, 0, x1-x0, 0, z1-z0, uv)
        if "Y" in sides: s.quad(P(x1, y1, z0), -X, Z, 0, x1-x0, 0, z1-z0, uv)
        if "x" in sides: s.quad(P(x0, y1, z0), -Y, Z, 0, y1-y0, 0, z1-z0, uv)
        if "X" in sides: s.quad(P(x1, y0, z0), Y, Z, 0, y1-y0, 0, z1-z0, uv)
        if "Z" in sides: s.quad(P(x0, y0, z1), X, Y, 0, x1-x0, 0, y1-y0, uv)
        if "z" in sides: s.quad(P(x0, y1, z0), X, -Y, 0, x1-x0, 0, y1-y0, uv)
    def obj(s, name):
        o = mesh(name, s.v, s.f); o.data.uv_layers[0].data.foreach_set("uv", [c for p in s.uv for c in p]); return o

B, W, S = Faces(), Faces(), Faces()                                    # Body, Windows, Siding

def wall(O, ex, L, bands, holes):
    """wall face O + ex*s + Z*t in height bands (t0, t1, strip, v0, v1, Faces); each column between hole edges is one quad per piece
    of the band the holes leave. Holes (s0, s1, t0, t1, depth, back, sides): back "neon" gives a glowing back panel (Windows), else a uv"""
    for t0, t1, reg, v0, v1, F in bands:
        hs = [h for h in holes if h[2] < t1 and h[3] > t0]; sc = sorted({0, L}|{h[i] for h in hs for i in (0, 1)})
        for s0, s1 in zip(sc, sc[1:]):
            z = t0
            for a, b in sorted((max(h[2], t0), min(h[3], t1)) for h in hs if h[0] < (s0+s1)/2 < h[1])+[(t1, t1)]:
                if a > z: F.quad(O, ex, Z, s0, s1, z, a, lambda s, t, t0=t0, t1=t1, reg=reg, v0=v0, v1=v1: sheet_uv(reg, s, v0+(v1-v0)*(t-t0)/(t1-t0)))
                z = max(z, b)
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

# ---- walls: charcoal siding below (rows 0.15 apart), clean off-white plaster above; on the front the siding runs up under the lower roof
sb = lambda top, n: [(top*i/n, top*(i+1)/n, "shutter", 0, 1, S) for i in range(n)]   # one strip per band, about 1.0 m each
FB = sb(3.25, 3)+[(3.25, HW, "white_plaster", VC0, VC1, B)]
SB = sb(2.9, 3)+[(2.9, HW, "white_plaster", VC0, VC1, B)]
front = wall(Vector((-XW, YF, 0)), X, 2*XW, FB, [(.76, 2.76, .6, 2.5, .1, "neon", fw), (3.86, 5.26, .32, 2.52, .06, wd, fw), (.66, 3.06, 3.6, 4.9, .1, "neon", fw)])
left = wall(Vector((-XW, YB, 0)), -Y, YB-YF, SB, [(3.92, 5.42, 3.7, 4.7, .08, "neon", fw)])
right = wall(Vector((XW, YF, 0)), Y, YB-YF, SB, [(1.5, 3.0, 3.7, 4.7, .08, "neon", fw)])
back = wall(Vector((XW, YB, 0)), -X, 2*XW, SB, [(.96, 1.86, 0, 2.1, .05, fw, fw), (1.16, 2.56, 3.7, 4.7, .08, "neon", fw), (4.16, 5.56, 3.7, 4.7, .08, "neon", fw)])
for xs, sx in ((-XW, -1), (XW, 1)):                                    # dark corner trim, 0.04 proud
    for ys, sy in ((YF, -1), (YB, 1)):
        x0, x1 = sorted((xs-sx*.06, xs+sx*.04)); y0, y1 = sorted((ys-sy*.06, ys+sy*.04))
        B.box(x0, x1, y0, y1, .02, HW, dg, ("X" if sx > 0 else "x")+("Y" if sy > 0 else "y"))
# window bars 3 cm on the glow, paper curtains over about half; side and back windows one centre bar
gy = YF+.1
for xm, c in ((-1.5, ((-2.7, -2.1), (-.9, -.3))), (-1.6, ((-2.6, -2.15), (-1.05, -.6)))):
    z0, z1 = (3.6, 4.9) if xm == -1.5 else (.6, 2.5)
    B.box(xm-.025, xm+.025, gy-.03, gy, z0, z1, fw, "yxX")
    for x0, x1 in c: B.quad(Vector((0, gy-.004, 0)), X, Z, x0, x1, z0, z1, pa)
def frame(O, ex, s0, s1, t0, t1, w=.06):
    for a, b, c, d in ((s0, s1, t0, t0+w), (s0, s1, t1-w, t1), (s0, s0+w, t0+w, t1-w), (s1-w, s1, t0+w, t1-w)): B.quad(O, ex, Z, a, b, c, d, fw)
for O, ex, s0, s1, t0, t1 in ((Vector((0, gy-.03, 0)), X, -2.7, -.3, 3.6, 4.9), (Vector((0, gy-.03, 0)), X, -2.6, -.6, .6, 2.5),
                              (Vector((-XW+.05, 0, 0)), -Y, 0, 1.5, 3.7, 4.7), (Vector((XW-.05, 0, 0)), Y, -1.5, 0, 3.7, 4.7),
                              (Vector((0, YB-.05, 0)), -X, -2.2, -.8, 3.7, 4.7), (Vector((0, YB-.05, 0)), -X, .8, 2.2, 3.7, 4.7)): frame(O, ex, s0, s1, t0, t1)
B.quad(Vector((0, gy-.03, 0)), X, Z, -2.54, -.66, 1.85, 1.89, fw)
B.box(-XW+.05, -XW+.08, -.78, -.72, 3.7, 4.7, fw, "xyY"); B.box(XW-.08, XW-.05, -.78, -.72, 3.7, 4.7, fw, "XyY")
for xm in (-1.5, 1.5): B.box(xm-.03, xm+.03, YB-.08, YB-.05, 3.7, 4.7, fw, "YxX")
# upstairs: warm wood slat panel, 11 slats over a dark back, as tall as the storey
B.quad(Vector((0, YF-.002, 0)), X, Z, .8, 2.7, 3.25, HW, dg)
for k in range(11): x = .8+1.9*(k+.5)/11; B.box(x-.04, x+.04, YF-.07, YF-.002, 3.25, HW, wd, "yxX")
# ground floor: wooden door with 7 glowing slits and a long handle; lantern left of the door
slits = []
for k in range(7):
    x = .5+1.4*(k+.5)/7; slits.append(x); W.add([(x-.015, YF+.057, .55), (x+.015, YF+.057, .55), (x+.015, YF+.057, 2.3), (x-.015, YF+.057, 2.3)], [(0, 0)]*4, -Y)
B.box(.6, .63, YF+.03, YF+.06, .9, 1.9, bk, "yxX")
W.box(.12, .3, YF-.18, YF, 1.6, 1.9, pa, "xXyzZ")
for z0 in (1.55, 1.9): B.box(.11, .31, YF-.19, YF, z0, z0+.05, bk, "xXyzZ")                    # dark top and bottom
for xa in (.115, .285): B.box(xa, xa+.02, YF-.185, YF-.165, 1.6, 1.9, bk, "yxX")                # thin dark frame
B.box(.12, .3, YF-.185, YF-.175, 1.74, 1.76, bk, "yzZ")
pipe = tube_along([(3.18, YF-.04, .02), (3.18, YF-.04, HW)], .04, 4)    # dark drainpipe, front right corner
pipe.data.uv_layers[0].data.foreach_set("uv", [c for l in pipe.data.loops for c in sheet_uv("flat_dark_grey", .5, .5)])
B.box(2.4, 3.1, YB, YB+.28, .5, 1.0, gr, "xXYzZ")                      # AC unit at the back, beside the door
B.add([(2.85+.18*cos(a), YB+.285, .75+.18*sin(a)) for a in (2*pi*i/8 for i in range(8))], [dg(0, 0)]*8, Y)

# ---- main roof: low hip roof (20 deg), flat rows 0.25 apart (Siding), a thin dark edge 0.18, dark soffits, plain caps on ridge and hips
K, Z0, ZF, XE, YE0, YE1 = .488, 5.55, 5.37, XW+.1, YF-.5, YB+.3; Zr = Z0+XE*K
A, Bc, C, D = Vector((-XE, YE0, Z0)), Vector((XE, YE0, Z0)), Vector((XE, YE1, Z0)), Vector((-XE, YE1, Z0)); R0, R1 = Vector((0, YE0+XE, Zr)), Vector((0, YE1-XE, Zr))
nF, nB, nL, nR = Vector((0, -K, 1)), Vector((0, K, 1)), Vector((-K, 0, 1)), Vector((K, 0, 1))
DP = 1.3/hypot(1, K); bands = [(DP*i, min(XE, DP*(i+1))) for i in range(int(XE/DP)+1) if DP*i < XE]   # plan depth of one strip, 1.3 m of slope
for e0, e1, nf in ((A, Bc, nF), (Bc, C, nR), (C, D, nB), (D, A, nL)):   # each face: eave e0-e1, hips going in at 45 deg
    tv = (e1-e0).normalized(); m = Z.cross(tv); E = lambda e, sg, p: e+m*p+tv*(sg*p)+Z*(K*p)
    for p0, p1 in bands:
        q = [E(e0, 1, p0), E(e1, -1, p0), E(e1, -1, p1), E(e0, 1, p1)]
        if (q[2]-q[3]).length < 1e-4: q = q[:3]                       # the band at the top of a hip end closes in a point
        S.add(q, [sheet_uv("shutter", (v-e0).dot(tv), ((v-e0).dot(m)-p0)/DP) for v in q], nf)
for p, q, n in ((A, Bc, -Y), (Bc, C, X), (C, D, Y), (D, A, -X)): B.add([p-Z*(Z0-ZF), q-Z*(Z0-ZF), q, p], [dg(0, 0)]*4, n)
for p, q, w0, w1 in ((A, Bc, (-XW, YF), (XW, YF)), (Bc, C, (XW, YF), (XW, YB)), (C, D, (XW, YB), (-XW, YB)), (D, A, (-XW, YB), (-XW, YF))):
    B.add([(*w0, HW), (*w1, HW), q-Z*(Z0-ZF), p-Z*(Z0-ZF)], [dg(0, 0)]*4, -Z)
def cap(p0, p1, ns):
    """plain cap over a ridge or hip: a shallow ridge 4 cm up, 8 cm down each roof face"""
    t = (p1-p0).normalized(); up = (ns[0].normalized()+ns[1].normalized()).normalized()*.04
    for nf in ns:
        s = nf.normalized().cross(t).normalized(); s = -s if s.z > 0 else s
        S.add([p0+up, p1+up, p1+s*.08, p0+s*.08], [sd(0, 0)]*4, nf+up*10)
for p, q, ns in ((R0, R1, (nL, nR)), (A, R0, (nF, nL)), (Bc, R0, (nF, nR)), (D, R1, (nB, nL)), (C, R1, (nB, nR))):
    cap(p if q == R1 and p == R0 else p+(q-p).normalized()*.25, q, ns)   # hip caps start 0.25 in, so they stay inside the eave

# ---- lower roof across the front, out to y -4.25: flat rows (Siding), dark edge, warm wood underside; flat side trims 0.06
LY, L0, L1, LF = -4.25, 3.25, 2.95, 2.8; KL = (L0-L1)/(YF-LY)
S.add([(-XW, YF, L0), (XW, YF, L0), (XW, LY, L1), (-XW, LY, L1)], [sheet_uv("shutter", x, (YF-y)*hypot(1, KL)/1.3) for x, y in ((-XW, YF), (XW, YF), (XW, LY), (-XW, LY))], (0, -KL, 1))
B.add([(-XW, LY, LF), (XW, LY, LF), (XW, LY, L1), (-XW, LY, L1)], [dg(0, 0)]*4, -Y)
B.add([(-XW, YF, LF), (XW, YF, LF), (XW, LY, LF), (-XW, LY, LF)], [wd(0, 0)]*4, -Z)
for sx in (-1, 1):
    B.add([(sx*XW, YF, LF), (sx*XW, YF, L0), (sx*XW, LY, L1), (sx*XW, LY, LF)], [dg(0, 0)]*4, (sx, 0, 0))
    x0, x1 = sorted((sx*XW, sx*(XW+.06))); B.box(x0, x1, YF, YB, 2.9, 3.12, dg, ("X" if sx > 0 else "x")+"zZY")

# ---- front strip: light grey block wall 0.55 high, open in front of the steps, two 1.2 m posts, mailbox, thin dark fence, two steps
cc = lambda a, b: sheet_uv("concrete", a, min(1, b/1.2))
B.box(-XW, .1, -3.92, -3.72, 0, .55, cc, "xyYZ"); B.box(2.3, XW, -3.92, -3.72, 0, .55, cc, "XyYZ")
for sx in (-1, 1): x0, x1 = sorted((sx*XW, sx*(XW-.2))); B.box(x0, x1, -3.72, YF, 0, .55, cc, "xXZ")
for x0 in (.1, 2.0): B.box(x0, x0+.3, -3.92, -3.62, 0, 1.2, cc, "xXyYZ")
B.box(2.08, 2.22, -3.98, -3.92, .75, 1.0, bk, "xXyzZ")
for k in range(22): x = -3.2+.15*k; B.quad(Vector((0, -3.82, 0)), X, Z, x-.01, x+.01, .55, 1.12, bk)   # fence bars, front faces only
B.quad(Vector((0, -3.825, 0)), X, Z, -3.21, -.04, 1.1, 1.14, bk)   # ends on the outer bars
B.box(.4, 2.0, -3.92, YF, .02, .17, flat("grey"), "yxXZ"); B.box(.4, 2.0, -3.5, YF, .17, .32, flat("grey"), "yxXZ")

# ---- planters: soil, a slim young tree (2 thin trunks, 4 small clumps, under the lower roof), 3 low shrubs; leaves projected 1.5 m per cell
for x0, x1 in ((-XW+.2, .1), (2.3, XW-.2)): B.add([(x0, -3.72, .45), (x1, -3.72, .45), (x1, YF, .45), (x0, YF, .45)], [flat("brown")(0, 0)]*4, Z)
def leaf_uv(o):
    me = o.data; uv = []
    for f in me.polygons:
        ax = max(range(3), key=lambda k: abs(f.normal[k])); u, v = [k for k in range(3) if k != ax]
        uv += [c for li in f.loop_indices for c in sheet_uv("leaves", .5+me.vertices[me.loops[li].vertex_index].co[u]/1.5, .5+me.vertices[me.loops[li].vertex_index].co[v]/1.5)]
    me.uv_layers[0].data.foreach_set("uv", uv)
plants = []
for pts in (((-1.2, -3.35, .45), (-1.22, -3.4, 1.5), (-1.25, -3.42, 2.2)), ((-1.15, -3.3, .45), (-1.05, -3.35, 1.3), (-.98, -3.4, 1.95))):
    t = tube_along(pts, [.035, .03, .02], 4); t.data.uv_layers[0].data.foreach_set("uv", [c for l in t.data.loops for c in sheet_uv("flat_brown", .5, .5)]); plants.append(t)
for cx, cy, cz, r, rz in ((-1.2, -3.42, 2.28, .42, 0), (-1.42, -3.38, 1.9, .26, .7), (-.98, -3.4, 1.95, .26, 1.3)):   # one crown from 3 overlapping clumps
    o = lathe([(0, -r), (.9*r, -.45*r), (.9*r, .45*r), (0, r)], 6); leaf_uv(o); o.location = (cx, cy, cz); o.rotation_euler = (0, 0, rz); plants.append(o)
for cx, cy in ((-2.5, -3.35), (-.35, -3.3), (2.75, -3.35)):
    o = lathe([(.3, 0), (.22, .2), (0, .3)], 5); leaf_uv(o); o.location = (cx, cy, .45); plants.append(o)

# ---- hidden joins: a triangle from an edge of every glowing piece to a point inside the house, so Windows is one connected mesh
HUB = Vector((0, .5, 2.5))
for bk_ in (front[0], front[2], left[0], right[0], back[1], back[2]): W.add([bk_[0], bk_[1], HUB], [(0, 0)]*3, Z)
for x in slits: W.add([Vector((x-.015, YF+.057, .55)), Vector((x+.015, YF+.057, .55)), HUB], [(0, 0)]*3, Z)
W.add([Vector((.12, YF, 1.6)), Vector((.3, YF, 1.6)), HUB], [(0, 0)]*3, Z)

part("Body", [B.obj("Body"), pipe]+plants); win = part("Windows", [W.obj("Windows")]); part("Siding", [S.obj("Siding")])
bm = bmesh.new(); bm.from_mesh(win.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(win.data); bm.free()
