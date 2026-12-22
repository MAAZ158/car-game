# Kiri_Shop: small old Japanese shop with a home above (Kirigaoka shopping street). Walls exactly 5.60 x 8.40 m, front -Y, centred on the origin.
# Body (box collider, Kirigaoka sheet): walls with recessed openings, lattice bars, timber band and sign, hip-and-gable roof (ridge along the street) with a
# heavy edge and round tile rolls in front, corner posts, drainpipe, window frame, deep entrance and shelves of goods, counters, banner, standing sign, lantern caps, pots.
# Windows (neon, one warm colour): shop displays, upstairs and side windows, both lanterns, joined by
# triangles hidden inside the walls so they are one connected mesh. Awning: light cloth from the sheet, tinted navy (SurfaceAppearance.Color).
# Big shapes only; detail is in the sheet. Only the walls touch z = 0.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from lib import *
from math import hypot, atan2
import bmesh

kirigaoka_sheet()
XW, YF, YB, HW = 2.8, -4.2, 4.2, 5.43                                  # walls: half width, front, back, top (under the soffit)
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
flat = lambda c: (lambda s, t: sheet_uv("flat_"+c, .5, .5))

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
    """wall face O + ex*s + Z*t (s 0..L, t 0..HW) in sheet strips by height band, with recessed holes (s0, s1, t0, t1, depth, neon);
    neon holes get a glowing back panel (Windows), the others are left for the caller; returns the back panels' corners"""
    sc = sorted({0, L}|{h[i] for h in holes for i in (0, 1)}); tc = sorted({0, HW}|{b[i] for b in bands for i in (0, 1)}|{h[i] for h in holes for i in (2, 3)})
    for s0, s1 in zip(sc, sc[1:]):
        for t0, t1 in zip(tc, tc[1:]):
            sm, tm = (s0+s1)/2, (t0+t1)/2
            if any(h[0] < sm < h[1] and h[2] < tm < h[3] for h in holes): continue
            b0, b1, reg = next(b for b in bands if b[0] <= tm <= b[1]); B.quad(O, ex, Z, s0, s1, t0, t1, lambda a, b, b0=b0, b1=b1, reg=reg: sheet_uv(reg, a, (b-b0)/(b1-b0)))
    backs, n = [], ex.cross(Z)
    for s0, s1, t0, t1, d, neon, *strip in holes:                      # strip: the recess walls in that sheet strip (deep recesses), else dark wood
        P = lambda a, b, k=0: O+ex*a+Z*b-n*d*k; fw = flat("dark_wood")
        sw = (lambda a, b: sheet_uv(strip[0], a, b)) if strip else lambda a, b: fw(0, 0)
        B.add([P(s0, t1), P(s1, t1), P(s1, t1, 1), P(s0, t1, 1)], [sw(a, b) for a, b in ((s0, 0), (s1, 0), (s1, 1), (s0, 1))], -Z)
        if t0 > 0: B.add([P(s0, t0), P(s1, t0), P(s1, t0, 1), P(s0, t0, 1)], [fw(0, 0)]*4, Z)
        B.add([P(s0, t0), P(s0, t1), P(s0, t1, 1), P(s0, t0, 1)], [sw(a, b) for a, b in ((0, 0), (0, 1), (d, 1), (d, 0))], ex)
        B.add([P(s1, t0), P(s1, t1), P(s1, t1, 1), P(s1, t0, 1)], [sw(a, b) for a, b in ((0, 0), (0, 1), (d, 1), (d, 0))], -ex)
        back = [P(s0, t0, 1), P(s1, t0, 1), P(s1, t1, 1), P(s0, t1, 1)]
        if neon: W.add(back, [(0, 0)]*4, n)
        backs.append(back)
    return backs

# ---- walls: plinth, dark timber ground floor and band, cream plaster upstairs; front openings recessed 0.12-0.15
FB = [(0, .25, "concrete"), (.25, 2.85, "dark_planks"), (2.85, 3.95, "dark_planks"), (3.95, HW, "cream_plaster")]
SB = [(0, .25, "concrete"), (.25, 3.0, "cream_plaster"), (3.0, 3.3, "dark_planks"), (3.3, HW, "cream_plaster")]
front = wall(Vector((-XW, YF, 0)), X, 2*XW, FB, [(.25, 1.95, .55, 2.65, .12, True), (2.1, 3.5, 0, 2.65, 1.2, False, "dark_planks"), (3.65, 5.35, .55, 2.65, .12, True), (1.3, 4.3, 4.15, 5.2, .12, True)])
left = wall(Vector((-XW, YB, 0)), -Y, 2*YB, SB, [(5.0, 7.4, 4.15, 5.15, .12, True), (5.0, 6.2, 1.2, 2.0, .1, True)])
right = wall(Vector((XW, YF, 0)), Y, 2*YB, SB, [(1.0, 3.4, 4.15, 5.15, .12, True), (2.2, 3.4, 1.2, 2.0, .1, True)])
wall(Vector((XW, YB, 0)), -X, 2*XW, SB, [])
ye = YF+1.2                                                            # entrance: 1.2 m deep, wooden floor, a back wall of shelved goods, curtain over its top 0.45 m
B.add([(-.7, YF, .02), (.7, YF, .02), (.7, ye, .02), (-.7, ye, .02)], [sheet_uv("light_planks", a, b) for a, b in ((-.7, 0), (.7, 0), (.7, 1), (-.7, 1))], Z)
for z0, z1 in ((.02, 1.1), (1.1, 2.2)): B.quad(Vector((-.7, ye, 0)), X, Z, 0, 1.4, z0, z1, lambda a, b, z0=z0, z1=z1: sheet_uv("goods", a/1.4, (b-z0)/(z1-z0)))
B.quad(Vector((-.7, ye, 0)), X, Z, 0, 1.4, 2.2, 2.65, flat("interior"))
for z in (.55, 1.1, 1.65, 2.2): B.box(-.7, .7, ye-.2, ye, z-.03, z, flat("wood"), "yZ")
CB = (.28, .62)                                                         # door curtain: the crest part of the cell at its own aspect (round), plain cloth either side
B.quad(Vector((-.44, YF+.03, 0)), X, Z, 0, .88, 2.2, 2.65, lambda a, b: sheet_uv("curtain", a/.88, CB[0]+(CB[1]-CB[0])*(b-2.2)/.45))
for x0 in (-.7, .44): B.quad(Vector((x0, YF+.03, 0)), X, Z, 0, .26, 2.2, 2.65, lambda a, b: sheet_uv("curtain", .03+.15*a/.26, CB[0]+(CB[1]-CB[0])*(b-2.2)/.45))

# ---- lattice bars in the window recesses, a rail across each
fw = flat("dark_wood")
for k in range(1, 30): x = -1.5+.1*k; B.box(x-.011, x+.011, YF+.03, YF+.09, 4.15, 5.2, fw, "xXy")
B.box(-1.5, 1.5, YF+.03, YF+.09, 4.88, 4.92, fw, "yzZ")
for sx in (-1, 1):
    x0, x1 = sorted((sx*(XW-.03), sx*(XW-.09)))
    for y0, y1, z0, z1, n in ((-3.2, -.8, 4.15, 5.15, 12), (-2.0, -.8, 1.2, 2.0, 6)):
        for k in range(1, n): y = y0+(y1-y0)*k/n; B.box(x0, x1, y-.022, y+.022, z0, z1, fw, "yY"+("x" if sx < 0 else "X"))
    B.box(x0, x1, -3.2, -.8, 4.88, 4.92, fw, "zZ"+("x" if sx < 0 else "X"))

# ---- big cream sign on the timber band (invented symbols), 0.12 proud of the wall
B.box(-1.75, 1.75, YF-.12, YF, 3.0, 3.85, fw, "xXyzZ", front=lambda a, b: sheet_uv("sign", a, b))

# ---- roof: ridge left to right (parallel to the street) at mid depth; big slopes front and back, small side gables above a narrow hip skirt.
# Eaves 0.10 past the sides, 0.45 in front, 0.30 at the back; a 0.27 m edge; round tile rolls on the front slope; a low ridge cap, 7.0 m on top
Z0, ZF, XE, YE0, YE1, HD = 5.55, 5.28, XW+.1, YF-.45, YB+.3, .6; YR = (YE0+YE1)/2; Z2 = 6.75; K = (Z2-Z0)/(YR-YE0)
XG, Z1, YG0, YG1 = XE-HD, Z0+K*HD, YE0+HD, YE1-HD
sl = lambda d: d*hypot(1, K)/3.3                                       # slope metres -> roof strip (3.3 m up the strip)
TE = lambda a, b: sheet_uv("tile_ends", a+2/14, b)                     # tile-end discs under the rolls (rolls sit on the strip's channel crests)
for sy, ye_, yg in ((-1, YE0, YG0), (1, YE1, YG1)):
    ym = (ye_+YR)/2; zm = (Z0+Z2)/2                                     # two bands up the slope: each fits the 3.3 m roof strip
    low = [(-XE, ye_, Z0), (XE, ye_, Z0), (XG, yg, Z1), (XG, ym, zm), (-XG, ym, zm), (-XG, yg, Z1)]
    B.add(low, [sheet_uv("roof", x, sl(abs(y-ye_))) for x, y, z in low], (0, sy*K, 1))
    B.add([(-XG, ym, zm), (XG, ym, zm), (XG, YR, Z2), (-XG, YR, Z2)], [sheet_uv("roof", x, sl(abs(y-ym))) for x, y in ((-XG, ym), (XG, ym), (XG, YR), (-XG, YR))], (0, sy*K, 1))
    B.add([(-XE, ye_, ZF), (XE, ye_, ZF), (XE, ye_, Z0), (-XE, ye_, Z0)], [TE(x, t) for x, t in ((-XE, 0), (XE, 0), (XE, 1), (-XE, 1))], (0, sy, 0))
    B.add([(-XW, sy*YB, HW), (XW, sy*YB, HW), (XE, ye_, ZF), (-XE, ye_, ZF)], [sheet_uv("dark_planks", x, t) for x, t in ((-XW, 1), (XW, 1), (XE, 0), (-XE, 0))], -Z)
for sx in (-1, 1):
    B.add([(sx*XE, YE0, Z0), (sx*XE, YE1, Z0), (sx*XG, YG1, Z1), (sx*XG, YG0, Z1)], [sheet_uv("roof", y, t) for y, t in ((YE0, 0), (YE1, 0), (YG1, sl(HD)), (YG0, sl(HD)))], (sx*K, 0, 1))
    B.add([(sx*XG, YG0, Z1), (sx*XG, YG1, Z1), (sx*XG, YR, Z2)], [sheet_uv("cream_plaster", y, (z-Z1)/(Z2-Z1)) for y, z in ((YG0, Z1), (YG1, Z1), (YR, Z2))], (sx, 0, 0))   # side gable: plaster,
    for yg in (YG0, YG1):                                              # dark boards along its sloping edges
        p0, p1 = Vector((sx*XG, yg, Z1)), Vector((sx*XG, YR, Z2)); o, dn = Vector((sx*.03, 0, 0)), Vector((0, 0, -.18))
        B.add([p0+o, p1+o, p1+o+dn, p0+o+dn], [fw(0, 0)]*4, (sx, 0, 0)); B.add([p0, p1, p1+o, p0+o], [fw(0, 0)]*4, (0, 0, 1))
    B.add([(sx*XE, YE0, ZF), (sx*XE, YE1, ZF), (sx*XE, YE1, Z0), (sx*XE, YE0, Z0)], [TE(y, t) for y, t in ((YE0, 0), (YE1, 0), (YE1, 1), (YE0, 1))], (sx, 0, 0))
    B.add([(sx*XW, YF, HW), (sx*XW, YB, HW), (sx*XE, YE1, ZF), (sx*XE, YE0, ZF)], [sheet_uv("dark_planks", y, t) for y, t in ((YF, 1), (YB, 1), (YE1, 0), (YE0, 0))], -Z)
    B.add([(sx*XW, YF, 3.33), (sx*XW, YB, 3.33), (sx*XE, YB, 3.22), (sx*XE, YF, 3.22)], [sheet_uv("roof", y, t) for y, t in ((YF, .035), (YB, .035), (YB, 0), (YF, 0))], (sx, 0, 1))   # side pent eave
    B.add([(sx*XE, YF, 3.16), (sx*XE, YB, 3.16), (sx*XE, YB, 3.22), (sx*XE, YF, 3.22)], [TE(y, t) for y, t in ((YF, 0), (YB, 0), (YB, 1), (YF, 1))], (sx, 0, 0))
    B.add([(sx*XW, YF, 3.16), (sx*XW, YB, 3.16), (sx*XE, YB, 3.16), (sx*XE, YF, 3.16)], [flat("dark_wood")(0, 0)]*4, -Z)
def roll(p0, p1, c, n, s):
    """a round tile roll from the eave p0 up the roof to p1 (c across it, n the roof normal, s its place on the roof strip), closed at the eave"""
    r, h = .075, .065; off = [c*-r, c*-.5*r+n*h, c*.5*r+n*h, c*r]; d = min(sl((p1-p0).length), .72)   # stays inside the roof strip
    for o, q in zip(off, off[1:]): B.add([p0+o, p0+q, p1+q, p1+o], [sheet_uv("roof", s, t) for t in (0, 0, d, d)], (o+q).normalized())
    B.add([p0+o for o in off], [TE(s, .5)]*4, -(p1-p0))
nf = Vector((0, -K, 1)).normalized()
for x in (k*4/14 for k in range(-10, 11)):                             # on the strip's channel crests, every 0.29 m; up to the ridge or the hip line
    y1 = YR if abs(x) <= XG else YE0+XE-abs(x)
    if y1-YE0 > .2: roll(Vector((x, YE0, Z0)), Vector((x, y1, Z0+K*(y1-YE0))), X, nf, x)
dg = flat("dark_grey")
B.box(-XG, XG, YR-.15, YR+.15, Z2-.04, 7.0, dg, "xXyYZ")       # low ridge cap (0.25 m) with small round end tiles
for sx in (-1, 1):
    B.add([(sx*(XG+.005), YR+.12*cos(a), 6.88+.12*sin(a)) for a in (2*pi*i/8 for i in range(8))], [dg(0, 0)]*8, (sx, 0, 0))

# ---- shopfront: wooden counters with goods, standing sign, red banner, lanterns (left one glows), pots
lw = lambda a, b: sheet_uv("light_planks", a, b)
for x0, x1 in ((-2.48, -1.73), (-1.6, -.88), (.88, 1.6), (1.73, 2.48)):
    B.quad(Vector((x0, YF-.65, .02)), X, Z, 0, x1-x0, 0, .7, lambda a, b: lw(a, b/.7)); B.box(x0, x1, YF-.65, YF, .02, .72, flat("wood"), "xXZ")
    p = [(x0, YF-.6, .72), (x1, YF-.6, .72), (x1, YF-.1, 1.0), (x0, YF-.1, 1.0)]
    B.add(p, [sheet_uv("goods", a, b) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], (0, -1, 1.8))
    B.add([(x0, YF-.1, .72), (x1, YF-.1, .72), (x1, YF-.1, 1.0), (x0, YF-.1, 1.0)], [flat("wood")(0, 0)]*4, Y)
    for x, sx in ((x0, -1), (x1, 1)): B.add([(x, YF-.6, .72), (x, YF-.1, .72), (x, YF-.1, 1.0)], [flat("wood")(0, 0)]*3, (sx, 0, 0))
B.box(-2.76, -2.5, YF-.22, YF, .02, 1.4, flat("black"), "xXyZ", front=lambda a, b: sheet_uv("standing_sign", a, b))
B.box(2.13, 2.17, YF-.25, YF, 2.72, 2.76, flat("dark_grey"), "xXyzZ")
B.box(1.95, 2.35, YF-.27, YF-.25, 1.15, 2.72, flat("red"), "xXyYz", front=lambda a, b: sheet_uv("banner", a, b))
lantern_edges = []
for x0, x1 in ((-2.76, -2.58), (2.58, 2.76)):                          # both lanterns glow
    W.box(x0, x1, YF-.22, YF, 1.95, 2.4, flat("paper"), "xXyzZ"); bk = flat("black")
    B.box(x0-.01, x1+.01, YF-.23, YF, 2.4, 2.46, bk, "xXyzZ"); B.box(x0-.01, x1+.01, YF-.23, YF, 1.89, 1.95, bk, "xXyzZ")         # caps
    for xa, xb in ((x0-.005, x0+.015), (x1-.015, x1+.005)): B.box(xa, xb, YF-.225, YF-.2, 1.95, 2.4, bk, "yxX")      # thin frame
    B.box(x0, x1, YF-.225, YF-.215, 2.165, 2.185, bk, "yzZ")
    lantern_edges.append([Vector((x0, YF, 1.95)), Vector((x1, YF, 1.95))])
for sx in (-1, 1):                                                     # dark timber corner posts on the ground floor, 0.04 proud
    for sy in (-1, 1):
        x0, x1 = sorted((sx*(XW-.1), sx*(XW+.04))); y0, y1 = sorted((sy*(YB-.1), sy*(YB+.04)))
        B.box(x0, x1, y0, y1, .02, 3.0, fw, "Z"+("X" if sx > 0 else "x")+("Y" if sy > 0 else "y")+("x" if sx > 0 else "X")+("y" if sy > 0 else "Y"))
pipe = tube_along([(XW+.04, YF+.08, .02), (XW+.04, YF+.08, HW)], .04, 6)   # drainpipe at the front right corner, up into the soffit
pipe.data.uv_layers[0].data.foreach_set("uv", [c for l in pipe.data.loops for c in sheet_uv("flat_metal", .5, .5)])
B.box(-1.62, 1.62, YF-.1, YF, 4.07, 4.15, fw, "xXyzZ"); B.box(-1.62, 1.62, YF-.1, YF, 5.2, 5.3, fw, "xXyzZ")   # frame round the upstairs lattice: sill, top board,
B.box(-1.62, -1.5, YF-.06, YF, 4.15, 5.2, fw, "xyX"); B.box(1.5, 1.62, YF-.06, YF, 4.15, 5.2, fw, "xyX")         # and jambs
for sx in (-1, 1):                                                     # the same frame round the upstairs side windows, 0.08 proud (side limit 0.10)
    x0, x1 = sorted((sx*XW, sx*(XW+.08))); o = "X" if sx > 0 else "x"
    B.box(x0, x1, -3.32, -.68, 4.07, 4.15, fw, o+"yYzZ"); B.box(x0, x1, -3.32, -.68, 5.15, 5.25, fw, o+"yYzZ")
    B.box(x0, x1, -3.32, -3.2, 4.15, 5.15, fw, o+"yY"); B.box(x0, x1, -.8, -.68, 4.15, 5.15, fw, o+"yY")
g = seeded("shelves")
for x0, x1 in ((-2.55, -.85), (.85, 2.55)):                            # shop inside: three shelves of boxes and packets in front of each lit panel
    for z in (1.15, 1.7, 2.25):
        B.box(x0, x1, YF+.02, YF+.12, z-.03, z, flat("wood"), "yZ"); x = x0+g.uniform(.02, .05); sp = min(.55, 2.65-z)   # room up to the next shelf
        while True:                                                    # packets side by side, 2-5 cm apart, 60-90 % of the room: about a third of the light shows
            w = g.uniform(.12, .24)
            if x+w > x1-.02: break
            i, j = g.randrange(4), g.randrange(3); h = sp*g.uniform(.6, .9)
            B.box(x, x+w, YF+.04, YF+.11, z, z+h, flat("beige"), "yZ", front=lambda a, b, i=i, j=j: sheet_uv("goods", (i+a)/4, (j+b)/3)); x += w+g.uniform(.02, .05)
pots = []
for x, y, k in ((2.62, YF-.16, 1), (-.78, YF-.16, .85)):
    pot = lathe([(.13*k, .02), (.17*k, .45*k)], 8); top = lathe([(0, .45*k), (.2*k, .45*k), (.17*k, .68*k), (0, .8*k)], 8)
    for o, uv in ((pot, lambda co: sheet_uv("flat_terracotta", .5, .5)), (top, lambda co: sheet_uv("leaves", (atan2(co.y, co.x)/(2*pi)) % 1, min(1, co.z/(.8*k))))):
        o.data.uv_layers[0].data.foreach_set("uv", [c for l in o.data.loops for c in uv(o.data.vertices[l.vertex_index].co)]); o.location = (x, y, 0); pots.append(o)

# ---- awning: sloped cloth with a front valance, 1.6 m out, lowest edge 2.34 m
cl = lambda a, b: sheet_uv("cloth", a, b); Y1 = YF-1.6
A.add([(-2.75, YF, 2.97), (2.75, YF, 2.97), (2.75, Y1, 2.62), (-2.75, Y1, 2.62)], [cl(0, 1), cl(1, 1), cl(1, 0), cl(0, 0)], (0, -.22, 1))
A.add([(-2.75, YF, 2.93), (2.75, YF, 2.93), (2.75, Y1+.02, 2.58), (-2.75, Y1+.02, 2.58)], [cl(0, 1), cl(1, 1), cl(1, 0), cl(0, 0)], (0, .22, -1))
A.quad(Vector((-2.75, Y1, 2.34)), X, Z, 0, 5.5, 0, .28, lambda a, b: cl(a/5.5, b/.28)); A.quad(Vector((2.75, Y1+.02, 2.34)), -X, Z, 0, 5.5, 0, .24, lambda a, b: cl(a/5.5, b/.24))
A.add([(-2.75, Y1, 2.34), (2.75, Y1, 2.34), (2.75, Y1+.02, 2.34), (-2.75, Y1+.02, 2.34)], [cl(0, 0)]*4, -Z)
for sx in (-1, 1):
    side = [(sx*2.75, YF, 2.97), (sx*2.75, Y1, 2.62), (sx*2.75, Y1, 2.34), (sx*2.75, Y1+.02, 2.34), (sx*2.75, Y1+.02, 2.58), (sx*2.75, YF, 2.93)]
    A.add(side, [cl((y-Y1)/1.6, (z-2.34)/.63) for x, y, z in side], (sx, 0, 0))

# ---- hidden joins: one triangle from an edge of every glowing piece to a point inside the building, so Windows is one connected mesh
HUB = Vector((0, 0, 3.4))
for back in front[:1]+front[2:]+left+right: W.add([back[0], back[1], HUB] if back[0].z > 3 else [back[3], back[2], HUB], [(0, 0)]*3, Z)
for e in lantern_edges: W.add(e+[HUB], [(0, 0)]*3, Z)

body = part("Body", [B.obj("Body"), pipe]+pots); win = part("Windows", [W.obj("Windows")]); part("Awning", [A.obj("Awning")])
bm = bmesh.new(); bm.from_mesh(win.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(win.data); bm.free()
