# Kiri_RowHouse: two-storey wooden row house (machiya), Kirigaoka. Walls exactly 5.60 x 9.52 m, front -Y, centred on the origin.
# Body (box collider, Kirigaoka sheet): plank walls with corner posts and a concrete foot, hip-and-gable roof (ridge along the street, round tile
# rolls in front), a short tiled roof across the front between the floors, bamboo blinds and a railing upstairs, lattice door and window, door
# curtain, lantern frames, plants, bench, drainpipe. Windows (neon, one warm colour): door, window, upstairs window and two lanterns, joined by
# triangles hidden inside the walls so they are one connected mesh. Nothing reaches more than 0.40 past the front. Only the walls touch z = 0.
# Helpers (Faces, wall, roll) as in Kiri_Shop/build.py.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from lib import *
from math import hypot, atan2
import bmesh

kirigaoka_sheet()
XW, YF, YB, HW = 2.8, -4.76, 4.76, 5.08                                # walls: half width, front, back, top (under the soffit)
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
flat = lambda c: (lambda s, t: sheet_uv("flat_"+c, .5, .5))
fw, bk = flat("dark_wood"), flat("black")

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

def wall(O, ex, L, bands, holes):
    """wall face O + ex*s + Z*t (s 0..L, t 0..HW) in sheet strips by height band, with recessed holes (s0, s1, t0, t1, depth, neon, back strip);
    neon holes get a glowing back panel (Windows), the others a back face in their strip; returns the back panels' corners"""
    sc = sorted({0, L}|{h[i] for h in holes for i in (0, 1)}); tc = sorted({0, HW}|{b[i] for b in bands for i in (0, 1)}|{h[i] for h in holes for i in (2, 3)})
    for s0, s1 in zip(sc, sc[1:]):
        for t0, t1 in zip(tc, tc[1:]):
            sm, tm = (s0+s1)/2, (t0+t1)/2
            if any(h[0] < sm < h[1] and h[2] < tm < h[3] for h in holes): continue
            b0, b1, reg = next(b for b in bands if b[0] <= tm <= b[1]); B.quad(O, ex, Z, s0, s1, t0, t1, lambda a, b, b0=b0, b1=b1, reg=reg: sheet_uv(reg, a, (b-b0)/(b1-b0)))
    backs, n = [], ex.cross(Z)
    for s0, s1, t0, t1, d, neon, strip in holes:
        P = lambda a, b, k=0: O+ex*a+Z*b-n*d*k
        B.add([P(s0, t1), P(s1, t1), P(s1, t1, 1), P(s0, t1, 1)], [fw(0, 0)]*4, -Z)
        if t0 > 0: B.add([P(s0, t0), P(s1, t0), P(s1, t0, 1), P(s0, t0, 1)], [fw(0, 0)]*4, Z)
        B.add([P(s0, t0), P(s0, t1), P(s0, t1, 1), P(s0, t0, 1)], [fw(0, 0)]*4, ex)
        B.add([P(s1, t0), P(s1, t1), P(s1, t1, 1), P(s1, t0, 1)], [fw(0, 0)]*4, -ex)
        back = [P(s0, t0, 1), P(s1, t0, 1), P(s1, t1, 1), P(s0, t1, 1)]
        if neon: W.add(back, [(0, 0)]*4, n)
        else: B.add(back, [sheet_uv(strip, a, b) for a, b in ((s0, 0), (s1, 0), (s1, 1), (s0, 1))], n)
        backs.append(back)
    return backs

# ---- walls: concrete foot, dark planks all round (lattice panels upstairs on the sides, texture only)
WB = [(0, .2, "concrete"), (.2, HW, "dark_planks")]
front = wall(Vector((-XW, YF, 0)), X, 2*XW, WB, [(1.8, 4.2, 0, 2.5, .12, False, "dark_planks"), (4.35, 5.45, .8, 2.4, .12, True, None), (1.0, 4.6, 3.55, 4.95, .12, True, None)])
wall(Vector((-XW, YB, 0)), -Y, 2*YB, WB, [(5.16, 8.36, 3.6, 4.8, .03, False, "lattice")])
wall(Vector((XW, YF, 0)), Y, 2*YB, WB, [(1.16, 4.36, 3.6, 4.8, .03, False, "lattice")])
wall(Vector((XW, YB, 0)), -X, 2*XW, WB, [(3.5, 4.4, 0, 2.0, .1, False, "sliding_doors"), (1.5, 2.3, 3.8, 4.5, .08, False, "lattice")])   # back door and small window
for sx in (-1, 1):                                                     # dark corner posts, 0.04 proud
    for sy in (-1, 1):
        x0, x1 = sorted((sx*(XW-.1), sx*(XW+.04))); y0, y1 = sorted((sy*(YB-.1), sy*(YB+.04)))
        B.box(x0, x1, y0, y1, .02, HW, fw, ("X" if sx > 0 else "x")+("Y" if sy > 0 else "y")+("x" if sx > 0 else "X")+("y" if sy > 0 else "Y"))

# ---- ground floor: double sliding door (lattice over the glow) under a 5-panel curtain, lattice window
B.box(-1.0, 1.4, YF+.02, YF+.12, .02, .85, fw, "yZ", front=lambda a, b: sheet_uv("dark_planks", a*2.4, b))   # solid wooden panels, bottom third
B.box(-1.0, 1.4, YF+.02, YF+.09, .85, .91, fw, "yzZ")                   # rail on top of them
W.add([(-1.0, YF+.115, .91), (1.4, YF+.115, .91), (1.4, YF+.115, 2.5), (-1.0, YF+.115, 2.5)], [(0, 0)]*4, -Y)   # door glow, above the panels only
for k in range(1, 32):                                                 # flat bars 3.75 cm wide every 7.5 cm
    x = -1.0+.075*k
    if abs(x-.2) > .05: B.box(x-.01875, x+.01875, YF+.085, YF+.105, .91, 2.5, fw, "yx")   # 2 cm deep, glow 1 cm behind, 50 % wood
B.box(.17, .23, YF+.02, YF+.09, .91, 2.5, fw, "yxX")                    # meeting stile of the two doors
for k in range(1, 15): x = 1.55+1.1*k/15; B.box(x-.0183, x+.0183, YF+.09, YF+.11, .8, 2.4, fw, "yx")
B.box(1.55, 2.65, YF+.09, YF+.11, 1.58, 1.62, fw, "yzZ")
CB = (.45-1/3, .45+1/3)                                                # door curtain: navy cloth, round emblem (the cell's crest at its own aspect) on the middle panel
for i in range(5):                                                     # 5 panels edge to edge, the splits as thin dark lines
    x0 = -1.0+i*.48; a0, a1 = (0, 1) if i == 2 else (.03, .2)
    B.quad(Vector((x0, YF, 0)), X, Z, 0, .48, 2.0, 2.5, lambda a, b, a0=a0, a1=a1: sheet_uv("curtain", a0+(a1-a0)*a/.48, CB[0]+(CB[1]-CB[0])*(b-2.0)/.5))
    if i: B.quad(Vector((x0-.006, YF-.003, 0)), X, Z, 0, .012, 2.0, 2.5, bk)

# ---- upstairs: wide window, two bamboo blinds (front faces only, gaps let the glow through), railing on a ledge
B.box(-.04, .04, YF-.02, YF+.12, 3.55, 4.95, fw, "yxX")                 # post between the blinds
for k in range(20):                                                     # down to about the middle of the railing
    z = 4.95-.058*(k+1); B.quad(Vector((-1.8, YF, 0)), X, Z, 0, 3.6, z, z+.045, flat("beige"))
for x0 in (-2.62, 1.9): B.quad(Vector((x0, YF-.003, 0)), X, Z, 0, .72, 3.6, 4.9, lambda a, b: sheet_uv("lattice", a, (b-3.6)/1.3))   # lattice panels beside the window
B.box(-1.9, 1.9, YF-.3, YF, 3.4, 3.46, fw, "yzZ")
for x in (-1.9, -.95, 0, .95, 1.9): B.box(x-.03, x+.03, YF-.28, YF-.22, 3.46, 4.1, fw, "yxX")
for z in (3.62, 3.82, 4.04): B.box(-1.9, 1.9, YF-.28, YF-.22, z, z+.04, fw, "yZ")

# ---- roofs: tile rolls on the strip's channel crests (as on Kiri_Shop)
Z0, ZF, XE, YE0, YE1, HD = 5.2, 4.98, XW+.1, YF-.4, YB+.4, .5; YR = 0; Z2 = 6.45; K = (Z2-Z0)/(YR-YE0)
XG, Z1, YG0, YG1 = XE-HD, Z0+K*HD, YE0+HD, YE1-HD
sl = lambda d, k=K: d*hypot(1, k)/3.3                                  # slope metres -> roof strip (3.3 m up the strip)
TE = lambda a, b: sheet_uv("tile_ends", a+2/14, b)                     # tile-end discs under the rolls
def roll(p0, p1, c, n, s, k=K):
    """a round tile roll from the eave p0 up the roof to p1 (c across it, n the roof normal, s its place on the roof strip), closed at the eave"""
    r, h = .075, .065; off = [c*-r, c*-.5*r+n*h, c*.5*r+n*h, c*r]; d = min(sl((p1-p0).length, k), .72)
    for o, q in zip(off, off[1:]): B.add([p0+o, p0+q, p1+q, p1+o], [sheet_uv("roof", s, t) for t in (0, 0, d, d)], (o+q).normalized())
    B.add([p0+o for o in off], [TE(s, .5)]*4, -(p1-p0))
for sy, ye_, yg in ((-1, YE0, YG0), (1, YE1, YG1)):                    # main roof: big slopes front and back in two strip bands each
    ym = (ye_+YR)/2; zm = (Z0+Z2)/2
    low = [(-XE, ye_, Z0), (XE, ye_, Z0), (XG, yg, Z1), (XG, ym, zm), (-XG, ym, zm), (-XG, yg, Z1)]
    B.add(low, [sheet_uv("roof", x, sl(abs(y-ye_))) for x, y, z in low], (0, sy*K, 1))
    B.add([(-XG, ym, zm), (XG, ym, zm), (XG, YR, Z2), (-XG, YR, Z2)], [sheet_uv("roof", x, sl(abs(y-ym))) for x, y in ((-XG, ym), (XG, ym), (XG, YR), (-XG, YR))], (0, sy*K, 1))
    B.add([(-XE, ye_, ZF), (XE, ye_, ZF), (XE, ye_, Z0), (-XE, ye_, Z0)], [TE(x, t) for x, t in ((-XE, 0), (XE, 0), (XE, 1), (-XE, 1))], (0, sy, 0))
    B.add([(-XW, sy*YB, HW), (XW, sy*YB, HW), (XE, ye_, ZF), (-XE, ye_, ZF)], [sheet_uv("dark_planks", x, t) for x, t in ((-XW, 1), (XW, 1), (XE, 0), (-XE, 0))], -Z)
for sx in (-1, 1):                                                     # hip skirts, wooden side gables, side edges and soffits
    B.add([(sx*XE, YE0, Z0), (sx*XE, YE1, Z0), (sx*XG, YG1, Z1), (sx*XG, YG0, Z1)], [sheet_uv("roof", y, t) for y, t in ((YE0, 0), (YE1, 0), (YG1, sl(HD)), (YG0, sl(HD)))], (sx*K, 0, 1))
    B.add([(sx*XG, YG0, Z1), (sx*XG, YG1, Z1), (sx*XG, YR, Z2)], [sheet_uv("dark_planks", y, (z-Z1)/(Z2-Z1)) for y, z in ((YG0, Z1), (YG1, Z1), (YR, Z2))], (sx, 0, 0))
    B.add([(sx*XE, YE0, ZF), (sx*XE, YE1, ZF), (sx*XE, YE1, Z0), (sx*XE, YE0, Z0)], [TE(y, t) for y, t in ((YE0, 0), (YE1, 0), (YE1, 1), (YE0, 1))], (sx, 0, 0))
    B.add([(sx*XW, YF, HW), (sx*XW, YB, HW), (sx*XE, YE1, ZF), (sx*XE, YE0, ZF)], [sheet_uv("dark_planks", y, t) for y, t in ((YF, 1), (YB, 1), (YE1, 0), (YE0, 0))], -Z)
nf = Vector((0, -K, 1)).normalized()
for x in (k*4/14 for k in range(-10, 11)):
    y1 = YR if abs(x) <= XG else YE0+XE-abs(x)
    if y1-YE0 > .25: roll(Vector((x, YE0+.03, Z0+K*.03)), Vector((x, y1, Z0+K*(y1-YE0))), X, nf, x)
dg = flat("dark_grey")
cap = [(-.15, Z2-.04), (-.08, 6.7), (.08, 6.7), (.15, Z2-.04)]           # low ridge cap, tapered (no block ends), with small round end tiles
for (y0, z0), (y1, z1) in zip(cap, cap[1:]): B.add([(-XG, y0, z0), (XG, y0, z0), (XG, y1, z1), (-XG, y1, z1)], [dg(0, 0)]*4, (0, y0+y1, 1))
for sx in (-1, 1):
    B.add([(sx*XG, y, z) for y, z in cap], [dg(0, 0)]*4, (sx, 0, 0))
    B.add([(sx*(XG+.005), .12*cos(a), 6.56+.12*sin(a)) for a in (2*pi*i/8 for i in range(8))], [dg(0, 0)]*8, (sx, 0, 0))
P0, P1, PF, PD = 3.35, 3.18, 3.06, .4; KP = (P0-P1)/PD                  # short roof across the front between the floors, 0.40 deep
B.add([(-XE, YF, P0), (XE, YF, P0), (XE, YF-PD, P1), (-XE, YF-PD, P1)], [sheet_uv("roof", x, t) for x, t in ((-XE, sl(PD, KP)), (XE, sl(PD, KP)), (XE, 0), (-XE, 0))], (0, -KP, 1))
B.add([(-XE, YF-PD, PF), (XE, YF-PD, PF), (XE, YF-PD, P1), (-XE, YF-PD, P1)], [TE(x, t) for x, t in ((-XE, 0), (XE, 0), (XE, 1), (-XE, 1))], -Y)
B.add([(-XE, YF, PF), (XE, YF, PF), (XE, YF-PD, PF), (-XE, YF-PD, PF)], [fw(0, 0)]*4, -Z)
for sx in (-1, 1): B.add([(sx*XE, YF, PF), (sx*XE, YF, P0), (sx*XE, YF-PD, P1), (sx*XE, YF-PD, PF)], [fw(0, 0)]*4, (sx, 0, 0))
npf = Vector((0, -KP, 1)).normalized()
for x in (k*4/14 for k in range(-10, 11)):
    if abs(x) < XE-.1: roll(Vector((x, YF-PD+.03, P1+KP*.03)), Vector((x, YF, P0)), X, npf, x, KP)
for x in (-2.2, -1.1, 0, 1.1, 2.2): B.box(x-.03, x+.03, YF-.36, YF, PF-.06, PF, fw, "yz")   # rafter ends under it

# ---- lanterns (paper glows): a square one on the wall, a standing one with a dark frame and a pitched cap
W.box(-2.35, -2.1, YF-.25, YF, 2.25, 2.55, flat("paper"), "xXyzZ")
B.box(-2.36, -2.09, YF-.26, YF, 2.55, 2.6, bk, "xXyzZ"); B.box(-2.36, -2.09, YF-.26, YF, 2.2, 2.25, bk, "xXyzZ")
for xa, xb in ((-2.355, -2.335), (-2.115, -2.095)): B.box(xa, xb, YF-.255, YF-.23, 2.25, 2.55, bk, "yxX")   # thin dark frame
B.box(-2.35, -2.1, YF-.255, YF-.245, 2.39, 2.41, bk, "yzZ")
B.box(-2.6, -2.25, YF-.35, YF, .02, .22, fw, "xXyZ")
W.box(-2.57, -2.28, YF-.32, YF, .22, .98, flat("paper"), "xXy")
for xa, xb in ((-2.6, -2.56), (-2.29, -2.25)): B.box(xa, xb, YF-.35, YF-.31, .22, .98, fw, "yxX")
cx, ce = -2.425, [(-2.63, .98), (-2.22, .98)]
for xe, ze in ce: B.add([(xe, YF-.38, ze), (xe, YF, ze), (cx, YF, 1.2), (cx, YF-.38, 1.2)], [fw(0, 0)]*4, (xe-cx, 0, .2))
B.add([(-2.63, YF-.38, .98), (-2.22, YF-.38, .98), (cx, YF-.38, 1.2)], [fw(0, 0)]*3, -Y)
lantern_edges = [[Vector((-2.35, YF, 2.25)), Vector((-2.1, YF, 2.25))], [Vector((-2.57, YF, .22)), Vector((-2.28, YF, .22))]]

# ---- plants, bench, drainpipe
pots = []
for x, k in ((-1.6, 1), (2.55, .9)):
    pot = lathe([(.12*k, .02), (.16*k, .42*k)], 6); top = lathe([(0, .42*k), (.24*k, .5*k), (.2*k, .85*k), (0, 1.0*k)], 6)
    for o, uv in ((pot, lambda co: sheet_uv("flat_terracotta", .5, .5)), (top, lambda co: sheet_uv("leaves", (atan2(co.y, co.x)/(2*pi)) % 1, min(1, co.z/(1.0*k))))):
        o.data.uv_layers[0].data.foreach_set("uv", [c for l in o.data.loops for c in uv(o.data.vertices[l.vertex_index].co)]); o.location = (x, YF-.1*k, 0); pots.append(o)
B.box(1.55, 2.3, YF-.35, YF, .42, .47, flat("wood"), "xXyzZ")
for x in (1.6, 2.2): B.box(x, x+.05, YF-.3, YF-.25, .02, .42, flat("wood"), "yxX")
pipe = tube_along([(XW+.04, YF+.08, .02), (XW+.04, YF+.08, HW)], .04, 6)
pipe.data.uv_layers[0].data.foreach_set("uv", [c for l in pipe.data.loops for c in sheet_uv("flat_brown", .5, .5)])

# ---- hidden joins: a triangle from an edge of every glowing piece to a point inside the house, so Windows is one connected mesh
HUB = Vector((0, 0, 3.0))
W.add([Vector((-1.0, YF+.115, 2.5)), Vector((1.4, YF+.115, 2.5)), HUB], [(0, 0)]*3, Z)
for back in front[1:]: W.add([back[0], back[1], HUB] if back[0].z > 3 else [back[3], back[2], HUB], [(0, 0)]*3, Z)
for e in lantern_edges: W.add(e+[HUB], [(0, 0)]*3, Z)

part("Body", [B.obj("Body"), pipe]+pots); win = part("Windows", [W.obj("Windows")])
bm = bmesh.new(); bm.from_mesh(win.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(win.data); bm.free()
