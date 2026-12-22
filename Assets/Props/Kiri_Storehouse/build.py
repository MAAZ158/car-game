# Kiri_Storehouse: white plaster storehouse (kura), two storeys (Kirigaoka back lanes, temple quarter). Walls exactly 5.04 x 6.72 m (x -2.52..2.52,
# y -3.36..3.36), front -Y, pivot at the foot, about 6.2 m tall. Gable roof with the ridge front to back.
# Body (box collider, Kirigaoka sheet): stone foot, diagonal-tile base ("storehouse" strip), white plaster, thin tiled band between the floors,
# door with posts and a small tiled roof, steps, barred windows with small roofs, flat side windows, roof with thick white verges, ridge and end tiles.
# Windows (neon, warm colour, thin slits between wide bars): the two front windows and the two door lamps; joined by triangles hidden inside the house.
# Helpers (Faces, wall, frame) as in Kiri_ModernHouse / Kiri_Apartment. Only the walls touch z = 0.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from lib import *
import bmesh
from math import hypot

kirigaoka_sheet()
XW, YF, YB = 2.52, -3.36, 3.36                                          # walls
ZT, ZE = 4.4, 4.45                                                     # side wall top; roof top over the wall line
K = .595; XO, YO = 2.62, .35                                           # roof pitch; eave x (0.10 past the sides), verge overhang front and back
rz = lambda x: ZE+(XW-abs(x))*K                                        # roof top height
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
flat = lambda c: (lambda s, t: sheet_uv("flat_"+c, .5, .5))
fw, bk, wh = flat("dark_wood"), flat("black"), flat("white")
VC0, VC1 = .17, .28                                                    # the plaster strip's clean middle
pl = lambda s, t: sheet_uv("white_plaster", s, VC0+.11*((t*.3) % 1))   # clean white plaster for odd shapes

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

B, W = Faces(), Faces()                                                # Body, Windows

def wall(O, ex, L, bands, holes):
    """wall face O + ex*s + Z*t in height bands (t0, t1, strip, v0, v1, k: strip metres per metre); one quad per column piece between hole edges.
    Holes (s0, s1, t0, t1, depth, back, sides): back "neon" gives a glowing back panel (Windows), else back(s, t) per corner"""
    for t0, t1, reg, v0, v1, k in bands:
        hs = [h for h in holes if h[2] < t1 and h[3] > t0]; sc = sorted({0, L}|{h[i] for h in hs for i in (0, 1)})
        for s0, s1 in zip(sc, sc[1:]):
            z = t0
            for a, b in sorted((max(h[2], t0), min(h[3], t1)) for h in hs if h[0] < (s0+s1)/2 < h[1])+[(t1, t1)]:
                if a > z: B.quad(O, ex, Z, s0, s1, z, a, lambda s, t, t0=t0, t1=t1, reg=reg, v0=v0, v1=v1, k=k: sheet_uv(reg, s*k, v0+(v1-v0)*(t-t0)/(t1-t0)))
                z = max(z, b)
    backs, n = [], ex.cross(Z)
    for s0, s1, t0, t1, d, back, sw in holes:
        P = lambda a, b, k=0: O+ex*a+Z*b-n*d*k; u = [sw(0, 0)]*4
        B.add([P(s0, t1), P(s1, t1), P(s1, t1, 1), P(s0, t1, 1)], u, -Z)
        B.add([P(s0, t0), P(s1, t0), P(s1, t0, 1), P(s0, t0, 1)], u, Z)
        B.add([P(s0, t0), P(s0, t1), P(s0, t1, 1), P(s0, t0, 1)], u, ex)
        B.add([P(s1, t0), P(s1, t1), P(s1, t1, 1), P(s1, t0, 1)], u, -ex)
        bk_ = [P(s0, t0, 1), P(s1, t0, 1), P(s1, t1, 1), P(s0, t1, 1)]
        if back == "neon": W.add(bk_, [(0, 0)]*4, n)
        else: B.add(bk_, [back(a, b) for a, b in ((s0, t0), (s1, t0), (s1, t1), (s0, t1))], n)
        backs.append(bk_)
    return backs

def frame(O, ex, s0, s1, t0, t1, w, uv):
    """frame round all four sides, front faces only, in the plane through O"""
    for a, b, c, d in ((s0, s1, t0, t0+w), (s0, s1, t1-w, t1), (s0, s0+w, t0+w, t1-w), (s1-w, s1, t0+w, t1-w)): B.quad(O, ex, Z, a, b, c, d, uv)

# ---- walls: grey stone foot, dark diagonal tiles in two rows of big diamonds, white plaster on both floors
DK = .143/.7                                                           # one diamond 0.7 m wide and tall
WB = [(0, .35, "concrete", 0, 1, 1), (.35, 1.05, "storehouse", 0, 1, DK), (1.05, 1.75, "storehouse", 0, 1, DK),
      (1.75, 2.85, "white_plaster", VC0, VC1, 1), (2.85, ZT, "white_plaster", VC1, VC0, 1)]
door = lambda s, t: sheet_uv("dark_planks", s, .2+.8*(t-.35)/1.95)
XD = 1.0                                                               # door half width
WX = ((-1.35, -.75), (.75, 1.35)); WZ = (3.35, 4.0)                    # upper front windows
front = wall(Vector((-XW, YF, 0)), X, 2*XW, WB, [(XW-XD, XW+XD, .35, 2.3, .15, door, fw)]+[(XW+a, XW+b, *WZ, .1, "neon", pl) for a, b in WX])
wall(Vector((-XW, YB, 0)), -Y, YB-YF, WB, [])
wall(Vector((XW, YF, 0)), Y, YB-YF, WB, [])
wall(Vector((XW, YB, 0)), -X, 2*XW, WB, [])
for y0, sy in ((YF, -1), (YB, 1)):                                     # gable triangles up to the soffit
    a = Vector((-XW, y0, ZT)); b = Vector((XW, y0, ZT)); c = Vector((0, y0, rz(0)-.08))
    B.add([a, b, c], [pl(p.x, p.z) for p in (a, b, c)], (0, sy, 0))

# ---- door: dark posts, a centre line and two ring plates on the planks; two stone steps; lamps either side
yd = YF+.15                                                            # the door planks, 0.15 in
B.box(-XD-.15, -XD, YF-.05, YF, .35, 2.45, fw, "xXy"); B.box(XD, XD+.15, YF-.05, YF, .35, 2.45, fw, "xXy")
B.box(-XD-.15, XD+.15, YF-.05, YF, 2.3, 2.45, fw, "yz")
B.quad(Vector((0, yd-.003, 0)), X, Z, -.015, .015, .35, 2.3, bk)
for x in (-.14, .1): B.quad(Vector((0, yd-.003, 0)), X, Z, x, x+.04, 1.2, 1.32, bk)
st = lambda s, t: sheet_uv("concrete", s, t/.4)
B.box(-1.3, 1.3, YF-.4, YF-.2, .02, .17, st, "xXyZ"); B.box(-1.3, 1.3, YF-.2, YF, .02, .32, st, "xXyZ")
for x0 in (-1.6, 1.3): B.box(x0, x0+.3, YF-.4, YF, .02, .45, st, "xXyZ")                   # low stone blocks beside the steps
lamps = []
for sx in (-1, 1):
    x0 = sx*1.42-.07; W.box(x0, x0+.14, YF-.14, YF, 1.95, 2.17, wh, "xXyz"); B.box(x0-.01, x0+.15, YF-.15, YF, 2.17, 2.21, bk, "xXyzZ")
    lamps.append([Vector((x0, YF, 1.95)), Vector((x0+.14, YF, 1.95))])

# ---- tiled roofs: the door roof (top 2.8, eave 2.42, 0.9 out), a small roof over each window, the thin band between the floors
def pent(x0, x1, y0, zt, d, ze, sides=True, th=.08):
    """small tiled roof on the front wall: slope from (y0, zt) out to (y0-d, ze), a tile-end edge th tall, dark underside, closed ends"""
    ye = y0-d; s = hypot(d, zt-ze)
    B.add([(x0, ye, ze), (x1, ye, ze), (x1, y0, zt), (x0, y0, zt)], [sheet_uv("roof", x, t) for x, t in ((x0, 0), (x1, 0), (x1, s/3.3), (x0, s/3.3))], (0, -d, s))
    B.quad(Vector((0, ye, 0)), X, Z, x0, x1, ze-th, ze, lambda a, b: sheet_uv("tile_ends", a/4, (b-ze+th)/th))
    B.add([(x0, ye, ze-th), (x1, ye, ze-th), (x1, y0, zt-th), (x0, y0, zt-th)], [fw(0, 0)]*4, (0, -d, -s))
    if sides:
        for x, sx in ((x0, -1), (x1, 1)): B.add([(x, ye, ze-th), (x, ye, ze), (x, y0, zt), (x, y0, zt-th)], [fw(0, 0)]*4, (sx, 0, 0))
pent(-1.45, 1.45, YF, 2.8, .9, 2.42)
for xc in (-1.2, 1.2):                                                # two dark brackets under the door roof, lowest 2.33
    q = lambda x: [(x, YF, 2.4), (x, YF-.78, 2.37), (x, YF-.78, 2.45), (x, YF, 2.71)]
    for x, sx in ((xc-.05, -1), (xc+.05, 1)): B.add(q(x), [fw(0, 0)]*4, (sx, 0, 0))
    B.add([(xc-.05, YF, 2.4), (xc+.05, YF, 2.4), (xc+.05, YF-.78, 2.37), (xc-.05, YF-.78, 2.37)], [fw(0, 0)]*4, -Z)
    B.quad(Vector((0, YF-.78, 0)), X, Z, xc-.05, xc+.05, 2.37, 2.45, fw)
def roll(p0, p1, c, n, s):
    """a round tile roll from the eave p0 up the roof to p1 (c across it, n the roof normal, s its place on the roof strip), closed at the eave (as in Kiri_Shop)"""
    r, h = .075, .065; off = [c*-r, c*-.5*r+n*h, c*.5*r+n*h, c*r]; d = (p1-p0).length/3.3
    for o, q in zip(off, off[1:]): B.add([p0+o, p0+q, p1+q, p1+o], [sheet_uv("roof", s, t) for t in (0, 0, d, d)], (o+q).normalized())
    B.add([p0+o for o in off], [sheet_uv("tile_ends", s+2/14, .5)]*4, -(p1-p0))
nd = Vector((0, -.38, .9)).normalized()
for x in (k*4/14 for k in range(-4, 5)): roll(Vector((x, YF-.9, 2.42)), Vector((x, YF, 2.8)), X, nd, x)   # on the strip's channel crests
for a, b in WX:                                                        # heavy white surround 0.15 wide, 0.08 proud; a tiled roof 0.08 thick, 0.30 out
    a0, b0, z0, z1 = a-.15, b+.15, WZ[0]-.15, WZ[1]+.15; F = YF-.08
    frame(Vector((0, F, 0)), X, a0, b0, z0, z1, .15, pl)
    B.box(a0, b0, F, YF, z0, z1, pl, "xXzZ")
    for c, d_, e, g, nn in ((a, b, WZ[1], WZ[1], -Z), (a, b, WZ[0], WZ[0], Z)): B.add([(c, F, e), (d_, F, e), (d_, YF, g), (c, YF, g)], [pl(0, 0)]*4, nn)
    for x, sx in ((a, 1), (b, -1)): B.add([(x, F, WZ[0]), (x, F, WZ[1]), (x, YF, WZ[1]), (x, YF, WZ[0])], [pl(0, 0)]*4, (sx, 0, 0))
    pent(a0-.05, b0+.05, YF, 4.27, .3, 4.19)                            # sits just on the surround
for a, b in WX:                                                        # wide dark bars 2 cm in front of the glow: thin warm slits between them
    for j in range(5): xc = a+(b-a)*(j+.5)/5; B.quad(Vector((0, YF+.08, 0)), X, Z, xc-.048, xc+.048, WZ[0], WZ[1], fw)
for O, ex, L in ((Vector((-XW, YF, 0)), X, 2*XW), (Vector((XW, YF, 0)), Y, YB-YF), (Vector((XW, YB, 0)), -X, 2*XW), (Vector((-XW, YB, 0)), -Y, YB-YF)):
    n = ex.cross(Z); s0, s1 = (0, L) if ex != X else (0, XW-1.45)      # front: the band stops at the door roof
    for a, b in ((s0, s1),)+(((XW+1.45, L),) if ex == X else ()):
        B.add([O+ex*a+n*.08+Z*2.85, O+ex*b+n*.08+Z*2.85, O+ex*b+Z*2.95, O+ex*a+Z*2.95], [sheet_uv("roof", s, t) for s, t in ((a, 0), (b, 0), (b, .04), (a, .04))], n+Z)
        B.quad(O+n*.08, ex, Z, a, b, 2.8, 2.85, lambda s, t: sheet_uv("tile_ends", s/4, (t-2.8)/.05))

# ---- flat side windows (no roofs within the 0.10 side limit): lattice quad with a white frame, upper floor
for sx in (-1, 1):
    O, ex = Vector((sx*(XW+.003), 0, 0)), Y*sx
    B.quad(O, ex, Z, -.45, .45, 3.3, 3.9, lambda s, t: sheet_uv("lattice", s, (t-3.3)/.6)); frame(O+Vector((sx*.003, 0, 0)), ex, -.51, .51, 3.24, 3.96, .07, pl)

# ---- main roof: two tiled slopes from 0.10 past the sides up to the ridge, tile-end fascia at the eaves, thick white verges front and back, white soffits
y0, y1 = YF-YO, YB+YO; S = hypot(XO, XO*K)
for sx in (-1, 1):
    e0, e1 = Vector((sx*XO, y0, rz(XO))), Vector((sx*XO, y1, rz(XO)))
    B.add([e0, e1, (0, y1, rz(0)), (0, y0, rz(0))], [sheet_uv("roof", y0, 0), sheet_uv("roof", y1, 0), sheet_uv("roof", y1, S/3.3), sheet_uv("roof", y0, S/3.3)], (sx*K, 0, 1))
    B.quad(Vector((sx*XO, 0, 0)), Y*sx, Z, sx*y0 if sx > 0 else -y1, sx*y1 if sx > 0 else -y0, rz(XO)-.12, rz(XO), lambda s, t: sheet_uv("tile_ends", s, (t-rz(XO)+.12)/.12))
    B.add([(sx*XO, y0, rz(XO)-.12), (sx*XO, y1, rz(XO)-.12), (sx*XW, y1, ZT-.03), (sx*XW, y0, ZT-.03)], [wh(0, 0)]*4, -Z)     # eave underside
    for yv, sy in ((y0, -1), (y1, 1)):
        top = [Vector((sx*XO, yv, rz(XO))), Vector((0, yv, rz(0)))]; low = [p-Z*.3 for p in top]
        B.add([top[0], top[1], low[1], low[0]], [pl(p.x, p.z) for p in (top[0], top[1], low[1], low[0])], (0, sy, 0))        # thick white verge
        yi = yv-sy*.14
        B.add([low[0], low[1], Vector((0, yi, low[1].z)), Vector((sx*XO, yi, low[0].z))], [wh(0, 0)]*4, (0, 0, -1))
        yw = YF if sy < 0 else YB                                       # soffit from the verge back to the gable wall
        B.add([Vector((sx*XO, yi, low[0].z)), Vector((0, yi, low[1].z)), Vector((0, yw, rz(0)-.08)), Vector((sx*XW, yw, ZT-.03))], [wh(0, 0)]*4, (0, 0, -1))
        B.add([Vector((0, yi, low[1].z)), Vector((sx*XO, yi, low[0].z)), Vector((sx*XO, yi, rz(XO)-.12)), Vector((0, yi, rz(0)-.08))], [wh(0, 0)]*4, (0, -sy, 0))
dg = lambda s, t: sheet_uv("flat_dark_grey", .5, .5)
B.box(-.22, .22, y0, y1, rz(.22)-.02, 5.98, dg, "xXyYZ"); B.box(-.13, .13, y0, y1, 5.98, 6.07, dg, "xXyYZ")   # ridge in two steps
RC, RR = 6.01, .19                                                    # round ridge end tiles: top 6.20
ring = [(RR*cos(a), RC+RR*sin(a)) for a in (2*pi*i/8 for i in range(8))]; te = [sheet_uv("tile_ends", .5/14+.1*cos(a)/14, .5+.4*sin(a)) for a in (2*pi*i/8 for i in range(8))]
B.add([(x, y0-.08, z) for x, z in ring], te, -Y)                      # front: a solid disc 0.08 thick
for (xa, za), (xb, zb) in zip(ring, ring[1:]+ring[:1]): B.add([(xa, y0-.08, za), (xb, y0-.08, zb), (xb, y0, zb), (xa, y0, za)], [dg(0, 0)]*4, (xa+xb, 0, za+zb-2*RC))
B.add([(x, y1+.005, z) for x, z in ring], te, Y)                     # back: a flat disc

pipe = tube_along([(-XW-.03, YF+.12, .02), (-XW-.03, YF+.12, rz(XO)-.12)], .03, 4)   # drainpipe on the front left corner
pipe.data.uv_layers[0].data.foreach_set("uv", [c for l in pipe.data.loops for c in sheet_uv("flat_dark_grey", .5, .5)])

# ---- hidden joins: a triangle from an edge of every glowing piece to a point inside the house, so Windows is one connected mesh
HUB = Vector((0, 0, 2.5))
for e in [b[:2] for b in front[1:]]+lamps: W.add(list(e)+[HUB], [(0, 0)]*3, Z)

part("Body", [B.obj("Body"), pipe]); win = part("Windows", [W.obj("Windows")])
bm = bmesh.new(); bm.from_mesh(win.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(win.data); bm.free()
