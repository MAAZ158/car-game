# Kiri_CornerStore: small two-storey Japanese corner store (Kirigaoka street corners). Walls exactly 7.84 x 7.84 m, front -Y, centred on the origin.
# Body (box collider, Kirigaoka sheet): cream plaster walls on a concrete foot, flat roof with a raised edge and metal cap, shopfront frames,
# shelves of goods in a 0.8 m deep lit recess, two vending machines in a niche, window frames and curtains, roof sign frame and stripe, AC units, bin, drainpipe.
# Windows (neon, one warm white): shop back wall, upstairs and side windows, vending strips, both sign faces; joined by triangles hidden inside
# the walls, machines and sign posts so they are one connected mesh. Awning: the coloured band, light cloth from the sheet, tinted green.
# Big shapes only; detail is in the sheet. Only the walls touch z = 0.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from lib import *
import bmesh

kirigaoka_sheet()
XW, YF, YB, HW = 3.92, -3.92, 3.92, 5.3                                # walls: half width, front, back, top of the raised roof edge
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
flat = lambda c: (lambda s, t: sheet_uv("flat_"+c, .5, .5))
mt, lg, dg, bk, cr = flat("metal"), flat("light_grey"), flat("dark_grey"), flat("black"), flat("cream")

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

B, W, A = Faces(), Faces(), Faces()                                    # Body, Windows, Awning

def wall(O, ex, L, bands, holes):
    """wall face O + ex*s + Z*t (s 0..L, t 0..HW) in sheet strips by height band, with recessed holes (s0, s1, t0, t1, depth, back, sides):
    back "neon" gives a glowing back panel (Windows), else a uv for a Body back; sides: uv of the recess faces. Returns the back panels' corners"""
    sc = sorted({0, L}|{h[i] for h in holes for i in (0, 1)}); tc = sorted({0, HW}|{b[i] for b in bands for i in (0, 1)}|{h[i] for h in holes for i in (2, 3)})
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

# ---- walls: concrete foot, cream plaster; shop recess 0.8 deep, vending niche 0.35, upstairs windows 0.12
VC0, VC1 = .17, .28                                                    # the strip's clean middle: under the rain stains, above the dirty foot
WB = [(0, .2, "concrete", 0, 1), (.2, 1.5, "cream_plaster", 0, VC1), (1.5, 2.95, "cream_plaster", VC1, VC0), (2.95, 4.05, "cream_plaster", VC0, VC1), (4.05, HW, "cream_plaster", VC1, VC0)]
front = wall(Vector((-XW, YF, 0)), X, 2*XW, WB, [(.22, 5.42, .2, 2.95, .8, lg, lg), (5.52, 7.42, .2, 2.2, .35, lg, lg),
                                                 (1.32, 3.32, 4.05, 4.85, .12, "neon", cr), (4.52, 6.52, 4.05, 4.85, .12, "neon", cr)])
right = wall(Vector((XW, YF, 0)), Y, 2*YB, WB, [(.82, 2.42, 4.05, 4.85, .1, "neon", cr), (3.32, 4.12, 1.3, 2.0, .06, flat("glass"), cr)])
left = wall(Vector((-XW, YB, 0)), -Y, 2*YB, WB, [(5.42, 7.02, 4.05, 4.85, .1, "neon", cr), (3.72, 4.52, 1.3, 2.0, .06, flat("glass"), cr)])
wall(Vector((XW, YB, 0)), -X, 2*XW, WB, [(5.42, 6.42, .2, 2.3, .05, mt, flat("grey")), (1.42, 2.92, 4.05, 4.85, .1, flat("glass"), cr)])

# ---- flat roof: concrete deck inside a 0.25 m raised edge, thin metal cap
for k in range(4):
    y0 = YF+.15+k*(2*YB-.3)/4; y1 = y0+(2*YB-.3)/4
    B.add([(-XW+.15, y0, 5.05), (XW-.15, y0, 5.05), (XW-.15, y1, 5.05), (-XW+.15, y1, 5.05)], [sheet_uv("concrete", x, t) for x, t in ((-XW, 0), (XW, 0), (XW, 1), (-XW, 1))], Z)
cc = lambda a, b: sheet_uv("concrete", a, (b-5.05)/.25)
for sy in (-1, 1): B.quad(Vector((0, sy*(YB-.15), 0)), X*sy, Z, -(XW-.15), XW-.15, 5.05, HW, cc)
for sx in (-1, 1): B.quad(Vector((sx*(XW-.15), 0, 0)), Y*-sx, Z, -(YB-.15), YB-.15, 5.05, HW, cc)
B.box(-(XW-.15), XW-.15, YF-.02, YF+.15, HW, HW+.04, mt, "yYZ"); B.box(-(XW-.15), XW-.15, YB-.15, YB+.02, HW, HW+.04, mt, "yYZ")
for sx in (-1, 1): x0, x1 = sorted((sx*(XW-.15), sx*(XW+.02))); B.box(x0, x1, YF-.02, YB+.02, HW, HW+.04, mt, "xXyYZ")

# ---- the band (Awning): 0.75 high, 0.30 deep across the front, 0.08 proud along both sides
c5 = flat("white")
A.box(-XW-.08, XW+.08, YF-.3, YF, 3.05, 3.8, c5, "xXyzZ")
for sx in (-1, 1): x0, x1 = sorted((sx*XW, sx*(XW+.08))); A.box(x0, x1, YF, YB, 3.05, 3.8, c5, ("X" if sx > 0 else "x")+"zZY")

# ---- shopfront: grey metal frames 3 cm deep (open, no glass), double door in the middle, top windows, low panels under the bays
fy0, fy1 = YF+.02, YF+.05
for x0, x1 in ((-3.7, -3.64), (-2.805, -2.745), (-1.92, -1.8), (-1.16, -1.105), (-1.095, -1.04), (-.4, -.28), (.545, .605), (1.44, 1.5)):
    B.box(x0, x1, fy0, fy1, .2, 2.95, mt, "yxX")
B.box(-3.64, 1.44, fy0, fy1, 2.42, 2.48, mt, "yzZ"); B.box(-3.64, 1.44, fy0, fy1, 2.89, 2.95, mt, "yz")
for x0, x1 in ((-3.64, -1.88), (-.32, 1.44)): B.box(x0, x1, fy0, fy1, .2, .7, flat("grey"), "yZ")
B.box(-1.8, -.4, fy0, fy1, .2, .32, mt, "yZ"); B.quad(Vector((0, fy0, 0)), X, Z, -1.105, -1.095, .32, 2.42, bk)   # door bottom rails, dark centre split
for x0 in (-1.15, -1.07): B.box(x0, x0+.02, YF, fy0, .9, 1.6, bk, "yxXzZ")                    # two vertical handles
B.box(-1.95, -.25, YF-.3, YF, .02, .18, flat("grey"), "xXyZ")                                 # low step

# ---- shop inside: three shelf rows of goods in front of the lit back wall (the door bay's row further back)
wd = flat("wood")
for r, (x0, x1, y0) in enumerate(((-3.6, -1.95, YF+.45), (-1.75, -.45, YF+.63), (-.28, 1.4, YF+.45))):
    y1 = y0+.15; n = max(1, round((x1-x0)/.8)); w = (x1-x0)/n
    for k, lv in enumerate((.2, .72, 1.24, 1.76)):
        B.box(x0, x1, y0, y1, lv, lv+.04, wd, "yZ")
        for i in range(n):                                             # two of the cell's three item rows, alternating; every other segment mirrored
            j, m = (k+i+r) % 2, (k+2*i+r) % 2
            B.quad(Vector((x0+i*w, y0+.02, 0)), X, Z, 0, w, lv+.04, lv+.44, lambda a, b, lv=lv, w=w, j=j, m=m: sheet_uv("goods", abs(m-a/w), (j+2*(b-lv-.04)/.4)/3))
    B.box(x0, x1, y0, y1, 2.26, 2.3, wd, "yzZ"); B.box(x0-.04, x0, y0, y1, .2, 2.3, wd, "yx"); B.box(x1, x1+.04, y0, y1, .2, 2.3, wd, "yX")
yg = YF+.795; W.add([(-3.7, yg, .2), (1.5, yg, .2), (1.5, yg, 2.3), (-3.7, yg, 2.3)], [(0, 0)]*4, -Y)   # glow behind the shelves only
strips = [(YF+.25, YF+.33), (YF+.5, YF+.58)]                         # two narrow glowing ceiling strips
for y0, y1 in strips: W.add([(-3.6, y0, 2.945), (1.4, y0, 2.945), (1.4, y1, 2.945), (-3.6, y1, 2.945)], [(0, 0)]*4, -Z)

# ---- two vending machines (red, white) in the niche, 0.35 out: drinks window from the sheet's vending cell, glowing strips above and beside it
hubs = []
for x0, body, sides in ((1.6, flat("red"), "xyZ"), (2.55, flat("white"), "XyZ")):
    B.box(x0, x0+.95, YF-.35, YF+.35, .2, 2.05, body, sides); f = YF-.354
    B.quad(Vector((x0, f, 0)), X, Z, .06, .74, 1.0, 1.8, lambda a, b: sheet_uv("vending", .06+.88*(a-.06)/.68, .3+.66*(b-1.0)/.8))
    B.quad(Vector((x0, f, 0)), X, Z, .2, .75, .45, .6, bk)                           # coin and drinks slot
    mh = Vector((x0+.475, YF+.6, 1.9)); hubs.append(mh)
    for s0, s1, t0, t1 in ((.78, .89, 1.0, 1.8), (.06, .89, 1.86, 1.96)):
        W.add([(x0+s0, f, t0), (x0+s1, f, t0), (x0+s1, f, t1), (x0+s0, f, t1)], [(0, 0)]*4, -Y)
        W.add([Vector((x0+s0, f, t1)), Vector((x0+s1, f, t1)), mh], [(0, 0)]*3, Z)      # hidden join through the machine into the wall
B.box(3.55, 3.87, YF-.33, YF, .02, .82, flat("grey"), "xXyZ"); B.box(3.53, 3.89, YF-.35, YF, .82, .88, dg, "xXyzZ")   # bin and lid

# ---- upstairs front windows: frames 3 cm deep right in front of the glow, centre post, cross bar, cloth curtains over half, sill and top ledge
gy = YF+.12
for w0, w1 in ((-2.6, -.6), (.6, 2.6)):
    for c0 in (w0, w1-.5):
        B.quad(Vector((c0, gy-.004, 0)), X, Z, 0, .5, 4.05, 4.85, flat("paper"))
        for fx in (.16, .33): B.quad(Vector((c0+fx, gy-.006, 0)), X, Z, 0, .014, 4.1, 4.8, cr)   # slim folds
    B.box(w0, w0+.05, gy-.03, gy, 4.05, 4.85, mt, "yX"); B.box(w1-.05, w1, gy-.03, gy, 4.05, 4.85, mt, "yx")
    B.box(w0+.05, w1-.05, gy-.03, gy, 4.05, 4.1, mt, "yZ"); B.box(w0+.05, w1-.05, gy-.03, gy, 4.8, 4.85, mt, "yz")
    xm = (w0+w1)/2; B.box(xm-.03, xm+.03, gy-.03, gy, 4.1, 4.8, mt, "yxX"); B.box(w0+.05, w1-.05, gy-.03, gy, 4.43, 4.47, mt, "yzZ")
    B.box(w0-.08, w1+.08, YF-.07, YF, 3.97, 4.05, lg, "xXyzZ"); B.box(w0-.05, w1+.05, YF-.04, YF, 4.85, 4.89, lg, "xXyzZ")

# ---- side and back windows: flat frames 0.04 proud; bars 3 cm deep in front of the side glow
def frame(o, pa, pb, sgn, a0, a1, z0, z1, bars):
    """outline 0.05 wide, 0.04 proud, round a window a0..a1 x z0..z1 in a wall at o (axis pa) running along pb; bars: (centre post, cross bar) depth at"""
    out = "X" if sgn > 0 else "x"; lo, hi = sorted((o, o+sgn*.04))
    def bx(a, b, c, d, z0, z1, uv, fs):
        if pa == "x": B.box(a, b, c, d, z0, z1, uv, fs)
        else: B.box(c, d, a, b, z0, z1, uv, fs.translate(str.maketrans("yYxX", "xXyY")))
    bx(lo, hi, a0-.05, a1+.05, z0-.05, z0, mt, out+"yYzZ"); bx(lo, hi, a0-.05, a1+.05, z1, z1+.05, mt, out+"yYzZ")
    bx(lo, hi, a0-.05, a0, z0, z1, mt, out+"yY"); bx(lo, hi, a1, a1+.05, z0, z1, mt, out+"yY")
    if bars is not None:
        b0, b1 = sorted((bars, bars+sgn*.03)); am = (a0+a1)/2
        bx(b0, b1, am-.03, am+.03, z0, z1, mt, out+"yY"); bx(b0, b1, a0, a1, (z0+z1)/2-.02, (z0+z1)/2+.02, mt, out+"zZ")
for sx in (-1, 1):
    frame(sx*XW, "x", "y", sx, -3.1, -1.5, 4.05, 4.85, sx*(XW-.1))
    frame(sx*XW, "x", "y", sx, -.6, .2, 1.3, 2.0, sx*(XW-.06))
frame(YB, "y", "x", 1, 1.0, 2.5, 4.05, 4.85, YB-.1)
frame(YB, "y", "x", 1, -2.5, -1.5, .2, 2.3, None); B.box(-1.68, -1.6, YB, YB+.06, 1.05, 1.13, dg, "xXYzZ")   # back door frame, handle

# ---- AC units on brackets (front upper right, back), 0.32 out
def ac(x0, z0, sy):
    x1 = x0+.8; o = "y" if sy < 0 else "Y"; ya, yb = sorted((sy*(XW+.06), sy*(XW+.32)))
    B.box(x0, x1, ya, yb, z0, z0+.55, lg, "xXzZ"+o)
    for bx_ in (x0+.1, x1-.14): B.box(bx_, bx_+.04, *sorted((sy*YB, sy*(XW+.32))), z0-.06, z0, flat("grey"), "xXzZ"+o)
    B.add([(x0+.52+.2*cos(a), sy*(XW+.322), z0+.275+.2*sin(a)) for a in (2*pi*i/8 for i in range(8))], [dg(0, 0)]*8, (0, sy, 0))
ac(2.95, 4.15, -1); ac(1.1, 2.5, 1)
pipe = tube_along([(XW+.04, YF+.3, .02), (XW+.04, YF+.3, HW)], .04, 6)   # drainpipe at the front right corner, up to the roof edge
pipe.data.uv_layers[0].data.foreach_set("uv", [c for l in pipe.data.loops for c in sheet_uv("flat_light_grey", .5, .5)])

# ---- roof sign on two short posts: glowing front and back, dark frame, one green diagonal stripe 0.01 in front
yf, yb, yc = YF+.38, YF+.73, YF+.555
for xp in (-.8, .8): B.box(xp-.04, xp+.04, yc-.04, yc+.04, 5.05, 5.35, dg, "xXyY")
B.box(-1.2, 1.2, yf, yb, 5.35, 6.2, lg, "xXzZ")
for yy, sy in ((yf, -1), (yb, 1)):
    W.add([(-1.15, yy, 5.4), (1.15, yy, 5.4), (1.15, yy, 6.15), (-1.15, yy, 6.15)], [(0, 0)]*4, (0, sy, 0))
    for x0, x1, z0, z1 in ((-1.2, 1.2, 6.15, 6.2), (-1.2, 1.2, 5.35, 5.4), (-1.2, -1.15, 5.4, 6.15), (1.15, 1.2, 5.4, 6.15)):   # thin frame (dark in front)
        B.add([(x0, yy, z0), (x1, yy, z0), (x1, yy, z1), (x0, yy, z1)], [(bk if sy < 0 else lg)(0, 0)]*4, (0, sy, 0))
    s = yy+sy*.01; B.add([(-1.15, s, 5.4), (-.38, s, 5.4), (1.15, s, 6.15), (.38, s, 6.15)], [flat("green")(0, 0)]*4, (0, sy, 0))

# ---- hidden joins: triangles from every glowing piece into the building (through the machines, the wall and the sign posts), so Windows is one mesh
HUB = Vector((0, 0, 2.5))
for back in [front[2], front[3], right[0], left[0]]: W.add([back[0], back[1], HUB], [(0, 0)]*3, Z)
W.add([Vector((-3.7, yg, .2)), Vector((1.5, yg, .2)), HUB], [(0, 0)]*3, Z)
CH = Vector((-1.1, YF+.4, 3.3))                                        # above the recess ceiling
for y0, y1 in strips: W.add([Vector((-3.6, y0, 2.945)), Vector((-3.6, y1, 2.945)), CH], [(0, 0)]*3, X)
W.add([CH, CH+Vector((.01, 0, 0)), HUB], [(0, 0)]*3, Z)
for mh in hubs: W.add([mh, mh+Vector((.01, 0, 0)), HUB], [(0, 0)]*3, Z)
P, Q = Vector((-.8, yc, 5.37)), Vector((-.8, yc, 4.9))
for yy in (yf, yb): W.add([Vector((-1.15, yy, 5.4)), Vector((-1.0, yy, 5.4)), P], [(0, 0)]*3, Z)
W.add([P, P+Vector((.01, 0, 0)), Q], [(0, 0)]*3, X); W.add([Q, Q+Vector((.01, 0, 0)), HUB], [(0, 0)]*3, Z)

body = part("Body", [B.obj("Body"), pipe]); win = part("Windows", [W.obj("Windows")]); part("Awning", [A.obj("Awning")])
bm = bmesh.new(); bm.from_mesh(win.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(win.data); bm.free()
