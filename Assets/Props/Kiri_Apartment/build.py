# Kiri_Apartment: small old Japanese apartment block, three floors (Kirigaoka wide avenues). Lot exactly 12.88 x 8.96 m, front -Y, centred
# on the origin; house x -6.44..4.84, y -2.0..4.48; walkways y -3.2..-2.0 on floors 2 and 3; staircase x 4.84..6.32, y -3.2..0.6.
# Body (box collider, Kirigaoka sheet): plaster walls with floor joints, door and window recesses, frames, bars, curtains, walkway slabs, posts,
# railings, staircase (flights, landings, beams, railings), roof, block walls, gate, AC units, meter boxes, letterboxes, drainpipe, bush.
# Windows (neon, one warm colour): 9 of the 12 front windows, side windows, 6 wall lamps; joined by triangles hidden inside the house.
# Helpers (Faces, wall, frame, leaf_uv) as in Kiri_ModernHouse. Only the house walls and block walls touch z = 0.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from lib import *
import bmesh

kirigaoka_sheet()
X0, X1, YF, YB, HW = -6.44, 4.84, -2.0, 4.48, 8.95                     # house walls, top under the roof
FL = (.15, 2.95, 5.75)                                                 # floor levels
YW, SX1 = -3.2, 6.32                                                   # walkway front, staircase strip's outer side (inside the right block wall)
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
flat = lambda c: (lambda s, t: sheet_uv("flat_"+c, .5, .5))
fw, bk, br, lg, pa, gl = flat("dark_wood"), flat("black"), flat("brown"), flat("light_grey"), flat("paper"), flat("glass")
VC0, VC1 = .17, .28                                                    # the plaster strip's clean middle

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
    """wall face O + ex*s + Z*t in height bands (t0, t1, strip, v0, v1); each column between hole edges is one quad per piece of the band
    the holes leave. Holes (s0, s1, t0, t1, depth, back, sides): back "neon" gives a glowing back panel (Windows), else a uv"""
    for t0, t1, reg, v0, v1 in bands:
        hs = [h for h in holes if h[2] < t1 and h[3] > t0]; sc = sorted({0, L}|{h[i] for h in hs for i in (0, 1)})
        for s0, s1 in zip(sc, sc[1:]):
            z = t0
            for a, b in sorted((max(h[2], t0), min(h[3], t1)) for h in hs if h[0] < (s0+s1)/2 < h[1])+[(t1, t1)]:
                if a > z: B.quad(O, ex, Z, s0, s1, z, a, lambda s, t, t0=t0, t1=t1, reg=reg, v0=v0, v1=v1: sheet_uv(reg, s, v0+(v1-v0)*(t-t0)/(t1-t0)))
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

def frame(O, ex, s0, s1, t0, t1, w=.06):
    """dark frame round all four sides, front faces only, in the plane through O"""
    for a, b, c, d in ((s0, s1, t0, t0+w), (s0, s1, t1-w, t1), (s0, s0+w, t0+w, t1-w), (s1-w, s1, t0+w, t1-w)): B.quad(O, ex, Z, a, b, c, d, fw)

# ---- walls: concrete foot, aged beige plaster per floor (dirty foot only at the bottom), a thin dark joint at each floor
WB = [(0, .15, "concrete", 0, 1), (.15, 2.95, "cream_plaster", 0, VC1), (2.95, 5.75, "cream_plaster", VC1, VC0), (5.75, HW, "cream_plaster", VC0, VC1)]
DARK = {2, 6, 11}                                                       # 3 of the 12 front windows unlit
CUR = [(.35, .3), (.55, 0), (.2, .45), (0, .5), (.4, .15), (.3, .3)]   # curtain widths, left and right, as a share of the window
holes, wins = [], []
for f, fz in enumerate(FL):
    for i in range(4):
        x0 = X0+2.82*i-X0; k = 4*f+i
        holes += [(x0+.35, x0+1.2, fz, fz+2.0, .1, br, fw), (x0+1.4, x0+2.7, fz+.9, fz+2.1, .1, gl if k in DARK else "neon", fw)]
        wins.append((k, X0+x0+1.4, X0+x0+2.7, fz+.9, fz+2.1))
front = wall(Vector((X0, YF, 0)), X, X1-X0, WB, holes)
left = wall(Vector((X0, YB, 0)), -Y, YB-YF, WB, [(2.78, 3.98, fz+.9, fz+2.0, .1, "neon", fw) for fz in FL])
right = wall(Vector((X1, YF, 0)), Y, YB-YF, WB, [(4.0, 5.2, fz+.9, fz+2.0, .1, "neon", fw) for fz in FL])
wall(Vector((X1, YB, 0)), -X, X1-X0, WB, [])
for z in (2.95, 5.75):
    for O, ex, s0, s1 in ((Vector((X0-.002, 0, 0)), -Y, -YB, -YF), (Vector((X1+.002, 0, 0)), Y, YF, YB), (Vector((0, YB+.002, 0)), -X, -X1, -X0)):
        B.quad(O, ex, Z, s0, s1, z-.02, z+.02, fw)
gy = YF+.1                                                             # front glow plane
for k, a, b, z0, z1 in wins:                                           # frame, centre bar and curtains 3 cm / 0.4 cm in front of the glow
    frame(Vector((0, gy-.03, 0)), X, a, b, z0, z1); xm = (a+b)/2; B.quad(Vector((0, gy-.03, 0)), X, Z, xm-.02, xm+.02, z0+.06, z1-.06, fw)
    if k not in DARK:
        cl, cr = CUR[k % len(CUR)]; w = b-a
        if cl: B.quad(Vector((0, gy-.004, 0)), X, Z, a, a+cl*w, z0, z1, pa)
        if cr: B.quad(Vector((0, gy-.004, 0)), X, Z, b-cr*w, b, z0, z1, pa)
for fz in FL:                                                          # side windows: frame and centre bar
    frame(Vector((X0+.07, 0, 0)), -Y, -1.7, -.5, fz+.9, fz+2.0); B.quad(Vector((X0+.07, 0, 0)), -Y, Z, -1.12, -1.08, fz+.96, fz+1.94, fw)
    frame(Vector((X1-.07, 0, 0)), Y, 2.0, 3.2, fz+.9, fz+2.0); B.quad(Vector((X1-.07, 0, 0)), Y, Z, 2.58, 2.62, fz+.96, fz+1.94, fw)
    for xc in (-5.0, -2.2, .6, 3.4):                                   # back: flat sliding windows, no glow (frames cut for the budget)
        B.quad(Vector((0, YB+.002, 0)), -X, Z, -xc-.65, -xc+.65, fz+.9, fz+2.1, lambda s, t, fz=fz: sheet_uv("sliding_doors", s, (t-fz-.9)/1.2))

# ---- walkways on floors 2 and 3 (and the stair landings beside them): slab, deep dark edge, light underside; slim posts ground to roof
for fz in FL[1:]:
    B.add([(X0, YW, fz), (SX1, YW, fz), (SX1, YF, fz), (X0, YF, fz)], [sheet_uv("concrete", x, t) for x, t in ((X0, 0), (SX1, 0), (SX1, 1), (X0, 1))], Z)
    B.add([(X0, YW+.1, fz-.15), (SX1, YW+.1, fz-.15), (SX1, YF, fz-.15), (X0, YF, fz-.15)], [lg(0, 0)]*4, -Z)
    B.box(X0, SX1, YW, YW+.1, fz-.33, fz+.02, fw, "xXyYzZ")
    for x in (X0, SX1): B.add([(x, YW+.1, fz-.15), (x, YF, fz-.15), (x, YF, fz), (x, YW+.1, fz)], [lg(0, 0)]*4, (1 if x > 0 else -1, 0, 0))
for x0 in (X0, -.84, SX1-.08): B.box(x0, x0+.08, YW, YW+.08, .02, HW, fw, "yxX")

# ---- railings 1.1 high: dark brown top rail 0.08 and bottom rail 0.06, bars 0.045 wide and 0.25 apart (front faces only); also at the walkway ends
def railing(O, ex, s0, s1, z0, step=.25):
    B.quad(O, ex, Z, s0, s1, z0+1.02, z0+1.1, fw); B.quad(O-ex.cross(Z)*.005, ex, Z, s0, s1, z0+.08, z0+.14, fw)
    n = max(1, round((s1-s0)/step))
    for j in range(1, n): s = s0+(s1-s0)*j/n; B.quad(O, ex, Z, s-.0225, s+.0225, z0+.02, z0+1.02, fw)
for fz in FL[1:]:
    railing(Vector((0, YW-.002, 0)), X, X0, SX1, fz)
    railing(Vector((X0-.002, 0, 0)), -Y, -YF, -YW, fz); railing(Vector((SX1+.002, 0, 0)), Y, YW, YF, fz)

# ---- staircase: per floor two half flights side by side (outer lane up to a landing at the back, inner lane up to the next walkway);
# open steps (top and front faces), side beams, railings with bars; dark brown metal
LI, LO = (4.86, 5.58), (5.60, 6.30); RUN = 2.0/7
def beam(x, ya, za, yb, zb):
    for sx in (-1, 1): B.add([(x, ya, za-.25), (x, yb, zb-.25), (x, yb, zb), (x, ya, za)], [fw(0, 0)]*4, (sx, 0, 0))
def srail(x, ya, za, yb, zb, n):
    """stair railing in the plane x along a slope from (ya, za) to (yb, zb), facing +X: top rail and n bars"""
    B.add([(x, ya, za+1.0), (x, yb, zb+1.0), (x, yb, zb+1.08), (x, ya, za+1.08)], [fw(0, 0)]*4, X)
    for j in range(n+2):                                               # end bars too, so the rail's corners touch them
        t = j/(n+1); y, z = ya+(yb-ya)*t, za+(zb-za)*t; B.add([(x, y-.0225, z), (x, y+.0225, z), (x, y+.0225, z+1.0), (x, y-.0225, z+1.0)], [fw(0, 0)]*4, X)
for f0 in FL[:2]:
    mid = f0+1.4
    for k in range(1, 7):                                              # outer lane, up towards the back
        ya = YF+RUN*(k-1); z = f0+.2*k
        B.quad(Vector((0, ya, z)), X, Y, LO[0], LO[1], 0, RUN, fw); B.quad(Vector((0, ya, 0)), X, Z, LO[0], LO[1], z-.04, z, fw)
    for k in range(1, 7):                                              # inner lane, up towards the front
        yb = -RUN-RUN*(k-1); z = mid+.2*k
        B.quad(Vector((0, yb-RUN, z)), X, Y, LI[0], LI[1], 0, RUN, fw); B.add([(LI[0], yb, z-.04), (LI[1], yb, z-.04), (LI[1], yb, z), (LI[0], yb, z)], [fw(0, 0)]*4, Y)
    for x in LO: beam(x, YF, f0+.25, -RUN, mid+.05)
    for x in LI: beam(x, YF, f0+2.85, -RUN, mid+.25)
    srail(LO[1], YF, f0+.2, -RUN, mid, 6); srail(LI[1]+.005, -RUN, mid+.2, YF, f0+2.8, 6)
    B.box(LI[0], LO[1], -RUN, .6, mid-.12, mid, fw, "XyYzZ")            # landing at the back
    railing(Vector((0, .6+.002, 0)), -X, -LO[1], -LI[0], mid, .3); railing(Vector((LO[1]+.002, 0, 0)), Y, -RUN, .6, mid, .3)
B.box(LO[1]-.06, LO[1], .54, .6, .02, FL[1]+1.4-.12, fw, "xXyY")         # post under the landings

# ---- roof: almost flat, falling to the back, concrete; a thick dark brown edge; light underside over the walkways
RX0, RX1, RY0, RY1 = X0-.1, 6.5, YW-.3, YB+.3; rz = lambda y: 9.25-.15*(y-RY0)/(RY1-RY0)   # roof also covers the staircase strip
for j in range(4):
    ya, yb = RY0+(RY1-RY0)*j/4, RY0+(RY1-RY0)*(j+1)/4
    B.add([(RX0, ya, rz(ya)), (RX1, ya, rz(ya)), (RX1, yb, rz(yb)), (RX0, yb, rz(yb))], [sheet_uv("concrete", x, t) for x, t in ((RX0, 0), (RX1, 0), (RX1, 1), (RX0, 1))], (0, .02, 1))
B.add([(RX0, RY0, HW), (RX1, RY0, HW), (RX1, RY1, HW), (RX0, RY1, HW)], [lg(0, 0)]*4, -Z)
B.add([(RX0, RY0, HW), (RX1, RY0, HW), (RX1, RY0, rz(RY0)), (RX0, RY0, rz(RY0))], [fw(0, 0)]*4, -Y)
B.add([(RX0, RY1, HW), (RX1, RY1, HW), (RX1, RY1, rz(RY1)), (RX0, RY1, rz(RY1))], [fw(0, 0)]*4, Y)
for x, sx in ((RX0, -1), (RX1, 1)): B.add([(x, RY0, HW), (x, RY1, HW), (x, RY1, rz(RY1)), (x, RY0, rz(RY0))], [fw(0, 0)]*4, (sx, 0, 0))

# ---- block walls: 1.3 m at the street with joint lines, a low dark metal gate in the middle, open in front of the stairs; one along the right side
cc = lambda a, b: sheet_uv("concrete", a, b/1.3)
B.box(X0, -1.8, -4.48, -4.28, 0, 1.3, cc, "xXyYZ"); B.box(1.8, X1, -4.48, -4.28, 0, 1.3, cc, "xXyYZ")
B.box(SX1, 6.44, -4.48, YB, 0, 1.3, cc, "xXyYZ")
for x0, x1 in ((X0, -1.8), (1.8, X1)):
    for z in (.43, .87): B.quad(Vector((0, -4.482, 0)), X, Z, x0, x1, z-.008, z+.008, fw)
    for j in range(1, round((x1-x0)/.9)): x = x0+(x1-x0)*j/round((x1-x0)/.9); B.quad(Vector((0, -4.482, 0)), X, Z, x-.008, x+.008, 0, 1.3, fw)
for z in (.43, .87):                                                   # right block wall: same joints on its front and outer faces
    B.quad(Vector((0, -4.482, 0)), X, Z, SX1, 6.44, z-.008, z+.008, fw); B.quad(Vector((6.442, 0, 0)), Y, Z, -4.48, YB, z-.008, z+.008, fw)
for j in range(1, 10): y = -4.48+8.96*j/10; B.quad(Vector((6.442, 0, 0)), Y, Z, y-.008, y+.008, 0, 1.3, fw)
railing(Vector((0, -4.385, 0)), X, -1.8, 1.8, 0, .15)                  # gate: same rails and bars, 1.1 high

# ---- small things: AC units, wall lamps beside every second door, meter boxes, letterboxes, drainpipe, bush
def ac(x0, y0, y1, z0, face):
    B.box(x0, x0+.7, y0, y1, z0, z0+.5, lg, "xXzZ"+face); yy = y0-.005 if face == "y" else y1+.005
    B.add([(x0+.45+.15*cos(a), yy, z0+.25+.15*sin(a)) for a in (2*pi*i/8 for i in range(8))], [flat("dark_grey")(0, 0)]*8, (0, -1 if face == "y" else 1, 0))
ac(-4.2, YF-.3, YF, FL[1], "y"); ac(2.0, YB, YB+.28, 3.6, "Y")
lamps = []
for f, fz in enumerate(FL):
    for i in range(4):
        if (4*f+i) % 2 == 0:
            x = X0+2.82*i+.12; W.box(x, x+.13, YF-.12, YF, fz+1.9, fz+2.1, pa, "xXyzZ"); B.box(x-.01, x+.14, YF-.13, YF, fz+2.1, fz+2.14, fw, "xXyzZ")
            lamps.append([Vector((x, YF, fz+1.9)), Vector((x+.13, YF, fz+1.9))])
for y0 in (-1.6, -1.0): B.box(X1, X1+.12, y0, y0+.3, 1.2, 1.6, lg, "XyYzZ")   # meter boxes under the stairs
for j in range(4): y0 = -4.1+.19*j; B.box(SX1-.14, SX1, y0, y0+.17, .9, 1.2, bk, "xyYzZ")   # letterboxes on the right wall, by the stairs
pipe = tube_along([(X0+.08, YF-.04, .02), (X0+.08, YF-.04, HW)], .04, 4)
pipe.data.uv_layers[0].data.foreach_set("uv", [c for l in pipe.data.loops for c in sheet_uv("flat_dark_grey", .5, .5)])
def leaf_uv(o):
    me = o.data; uv = []
    for f in me.polygons:
        ax = max(range(3), key=lambda k: abs(f.normal[k])); u, v = [k for k in range(3) if k != ax]
        uv += [c for li in f.loop_indices for c in sheet_uv("leaves", .5+me.vertices[me.loops[li].vertex_index].co[u]/1.5, .5+me.vertices[me.loops[li].vertex_index].co[v]/1.5)]
    me.uv_layers[0].data.foreach_set("uv", uv)
bush = lathe([(.45, .02), (.38, .4), (0, .62)], 6); leaf_uv(bush); bush.location = (-5.4, -3.95, 0)

# ---- hidden joins: a triangle from an edge of every glowing piece to a point inside the house, so Windows is one connected mesh
HUB = Vector((-.8, 1.24, 4.35))
for bk_ in [b for b, h in zip(front, holes) if h[5] == "neon"]+left+right: W.add([bk_[0], bk_[1], HUB], [(0, 0)]*3, Z)
for e in lamps: W.add(e+[HUB], [(0, 0)]*3, Z)

part("Body", [B.obj("Body"), pipe, bush]); win = part("Windows", [W.obj("Windows")])
bm = bmesh.new(); bm.from_mesh(win.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(win.data); bm.free()
