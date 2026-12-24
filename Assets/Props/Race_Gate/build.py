# Race_Gate: start and finish gate, two black lattice towers, truss beam, one long blank sign with a white light frame.
# 20.00 x 1.20 x 8.00 m, origin in the middle, front -Y, pivot foot. Plain palette colours, no sheet. Box helpers and hidden joins after
# Deal_Ext_Neon; every separate piece is tied by thin hidden slivers (inside columns, feet, collars, bars, plate, sign) to its part's hub.
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "_Pipeline"), os.path.join(HERE, "..", "_ShinTowers")]
from lib import *
from tower import finish_
from kit import Faces

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
Q4 = ((0, 0), (1, 0), (1, 1), (0, 1))
FACES = {"x": (-X, 0), "X": (X, 0), "y": (-Y, 1), "Y": (Y, 1), "z": (-Z, 2), "Z": (Z, 2)}
PL, PR, BM, SG, NE = Faces(), Faces(), Faces(), Faces(), Faces()      # Post_L, Post_R, Beam, Sign, Neon

def ab(F, x0, x1, y0, y1, z0, z1, sides="xXyYzZ"):
    lo, hi = (x0, y0, z0), (x1, y1, z1)
    for c in sides:
        n, ax = FACES[c]; v = (hi if c.isupper() else lo)[ax]; u, w = [a for a in range(3) if a != ax]; q = []
        for a, b in Q4:
            p = [0, 0, 0]; p[ax] = v; p[u] = (lo[u], hi[u])[a]; p[w] = (lo[w], hi[w])[b]; q.append(p)
        F.add(q, Q4, n)
def link(F, a, b):
    """thin hidden triangle from point a to b"""
    a, b = Vector(a), Vector(b); d = b-a
    if d.length < 1e-6: return
    o = d.cross(Z) if d.cross(Z).length > 1e-6*d.length else Vector(X)
    o = o.normalized()*.006; F.add([a, a+o, b], [(0, 0)]*3, o.cross(d))
def chain(F, pts):
    for p, q in zip(pts, pts[1:]): link(F, p, q)
def fbar(F, P, a0, z0, a1, z1, w=.09, t=.03):
    """flat bar seen from both sides; P(a, z, d): point a along the face, z up it, d out of it. Returns a corner at each end"""
    L = ((a1-a0)**2+(z1-z0)**2)**.5; oa, oz = -(z1-z0)/L*w/2, (a1-a0)/L*w/2; n = P(0, 0, 1)-P(0, 0, 0)
    for d in (t/2, -t/2):
        F.add([P(a0+oa, z0+oz, d), P(a0-oa, z0-oz, d), P(a1-oa, z1-oz, d), P(a1+oa, z1+oz, d)], Q4, n if d > 0 else -n)
    return P(a0+oa, z0+oz, t/2), P(a1+oa, z1+oz, t/2)

# ---- towers: four columns, X-braces and level bars on all four sides, collar, top band, cap, tapered foot
LV = (.70, 2.025, 3.35, 4.675, 6.00)                                   # foot top, three level bars, collar
for s, F in ((-1, PL), (1, PR)):
    xc = s*9.5; H = (xc, 0, .35)                                       # hub inside the foot
    b = [(xc-.5, -.6, 0), (xc+.5, -.6, 0), (xc+.5, .6, 0), (xc-.5, .6, 0)]; t = [(xc-.42, -.5, .7), (xc+.42, -.5, .7), (xc+.42, .5, .7), (xc-.42, .5, .7)]
    F.add(b, Q4, -Z); F.add(t, Q4, Z)
    for i in range(4): F.add([b[i], b[(i+1) % 4], t[(i+1) % 4], t[i]], Q4, Vector(((b[i][0]+b[(i+1) % 4][0])/2-xc, (b[i][1]+b[(i+1) % 4][1])/2, 0)))
    link(F, H, b[0])                                                  # sliver width at the hub end, so nothing pokes out of the foot
    cols = [(xc+i*.34, j*.34) for i in (-1, 1) for j in (-1, 1)]
    for cx, cy in cols: ab(F, cx-.08, cx+.08, cy-.08, cy+.08, .70, 7.70, "xXyY"); link(F, (cx, cy, .65), H)
    ab(F, xc-.42, xc+.42, -.42, .42, 7.70, 7.90)                       # top band: shares its corners with the columns
    link(F, (xc-.34+.08, -.34+.08, .70), (cols[0][0], cols[0][1], .65))
    ab(F, xc-.46, xc+.46, -.46, .46, 6.00, 6.20); ab(F, xc-.46, xc+.46, -.46, .46, 7.90, 8.00, "xXyYZz")     # collar, cap
    def tie(v):
        v = Vector(v); cx, cy = xc+.34*(1 if v.x > xc else -1), .34*(1 if v.y > 0 else -1); chain(F, [v, (cx, cy, v.z), (cx, cy, .65)])
    tie((xc-.46, -.46, 6.00)); chain(F, [(xc-.46, -.46, 7.90), (xc-.42, -.42, 7.90)])
    sides = [lambda a, z, d: Vector((xc+a, -.38-d, z)), lambda a, z, d: Vector((xc+a, .38+d, z)),
             lambda a, z, d: Vector((xc-.38-d, a, z)), lambda a, z, d: Vector((xc+.38+d, a, z))]
    for P in sides:
        for k in range(4):
            for a0, a1 in ((-.34, .34), (.34, -.34)): tie(fbar(F, P, a0, LV[k], a1, LV[k+1])[0])
        for z in LV[1:4]: tie(fbar(F, P, -.34, z, .34, z)[0])

# ---- beam: two long bars at the top and two at the bottom, zigzag of 14 bars on the back, lighter zigzag underneath, back plate, struts
for y0, y1 in ((-.05, .05), (.30, .40)):
    for z0, z1 in ((6.10, 6.20), (7.70, 7.80)): ab(BM, -9.16, 9.16, y0, y1, z0, z1, "yYzZ")
XS = list(np.linspace(-9.08, 9.08, 15)); SP = [-9.12]+XS+[9.12]
for yy, zz in ((0, 6.15), (.35, 6.15), (0, 7.75), (.35, 7.75)): chain(BM, [(x, yy, zz) for x in SP])     # spines inside the four bars
for s in (-1, 1): chain(BM, [(s*9.12, 0, 6.15), (s*9.12, .35, 6.15), (s*9.12, .35, 7.75), (s*9.12, 0, 7.75)])   # inside collar, column, top band
for i in range(14):
    zb, zt = (6.15, 7.75) if i % 2 == 0 else (7.75, 6.15)
    link(BM, fbar(BM, lambda a, z, d: Vector((a, .35-d, z)), XS[i], zb, XS[i+1], zt, .08)[0], (XS[i], .35, zb))
    yb, yt = (.35, 0) if i % 2 == 0 else (0, .35)
    link(BM, fbar(BM, lambda a, z, d: Vector((a, z, 6.15-d)), XS[i], yb, XS[i+1], yt, .05)[0], (XS[i], yb, 6.15))
ab(BM, -8.75, 8.75, -.05, -.02, 6.20, 7.70, "xXyY"); link(BM, (8.75, -.05, 6.20), (9.12, 0, 6.15))      # plain dark back plate
for x in (-6, 0, 6):
    for z in (6.75, 7.45): ab(BM, x-.04, x+.04, -.44, -.05, z-.04, z+.04, "xXzZ"); chain(BM, [(x-.04, -.05, z-.04), (x, -.035, z), (8.75, -.05, 6.20)])

# ---- sign: one blank panel, front face at y -0.56, 0.12 deep
ab(SG, -8.75, 8.75, -.56, -.44, 6.35, 7.80)

# ---- neon: frame round the sign (0.03 in front of it), upright lines on all columns, broken at the collar; joined inside columns,
# collars, bars, plate, struts and the sign
for z0, z1 in ((6.22, 6.32), (7.83, 7.93)): ab(NE, -8.88, 8.88, -.59, -.47, z0, z1)
for s in (-1, 1): ab(NE, *sorted((s*8.78, s*8.88)), -.59, -.47, 6.32, 7.83, "xXyY")
chain(NE, [(8.78, -.47, 6.32), (8.70, -.50, 6.40), (6.0, -.50, 6.75), (6.0, -.035, 6.75), (6.0, -.035, 6.21), (6.0, 0, 6.15)])
chain(NE, [(-9.5, 0, 6.15), (-6.0, 0, 6.15), (6.0, 0, 6.15), (9.5, 0, 6.15)])
for s in (-1, 1):
    xc = s*9.5
    for cx in (xc-.34, xc+.34):
        for cy, y0, y1, f in ((-.34, -.44, -.42, "y"), (.34, .42, .44, "Y")):
            yi = -.42 if cy < 0 else .42; link(NE, (cx, cy, 6.1), (xc, 0, 6.15))
            for z0, z1 in ((.80, 6.00), (6.20, 7.70)): ab(NE, cx-.035, cx+.035, y0, y1, z0, z1, "xXz"+f); chain(NE, [(cx-.035, yi, z0), (cx, cy, z0), (cx, cy, 6.1)])

# ---- the owner's rules
PARTS = {"Post_L": PL, "Post_R": PR, "Beam": BM, "Sign": SG, "Neon": NE}
allv = np.vstack([np.array([tuple(p) for p in F.v]) for F in PARTS.values()]); x, y, z = allv.T; e = 1e-5
assert z.min() > -e and z.max() <= 8+e and np.abs(x).max() <= 10+e and np.abs(y).max() <= .6+e, "outside the size"
assert not ((np.abs(x) < 9.0-e) & (z < 6.0-e)).any(), "something in the passage"
tris = {n: sum(len(f)-2 for f in F.f) for n, F in PARTS.items()}
assert sum(tris.values()) <= 1500, "over 1,500 triangles: %s" % tris
finish_(**PARTS)
