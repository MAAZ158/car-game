# Deal_Ext_Neon: neon dealership exterior, Shinbaya (style 4 of DEALERSHIP_EXTERIORS.md). Origin = middle of the building, front -Y, pivot foot.
# A hollow black metal shell round the game's room (14.56 x 22.40 m); the game makes floor, ceiling, glass and the name on the sign.
# V1 ground floor (5.32), V2 upper floor (3.92), V3 roof with a blank sign. Parts in every variant: Body (precise), Trim, Sign (blank, near-black),
# Neon_A, Neon_B (white). Sign: V1 the header over the door, V2 a small plate on the top beam, V3 the big panel and its struts.
# Neon_B (cyan in the picture): right 60 % of the front (x > -1.55), front half of the right side, front right corner post, door portal,
# parapet line. Neon_A (magenta): the rest and the sign frame. Lines of one colour are joined by thin hidden triangles inside posts, plinth,
# beams and bands only (spines below), never through an opening.
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "_Pipeline"), os.path.join(HERE, "..", "_ShinTowers")]
from lib import *
from shinbaya import cell, sheet
from tower import finish_
import kit; from kit import Faces
kit.S = lambda s, a, b: cell(s, abs(a)*.24 % 1, .2+.6*b)               # kit bars take their pattern from this sheet

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
Q4 = ((0, 0), (1, 0), (1, 1), (0, 1))
XI, YI = 7.30, 11.22                                                   # hollow inside (V1, V2): no vertex with |x| < XI and |y| < YI
XC, YC = 7.60, 11.45                                                   # core ring, the only thing at z 0
SPLIT = -1.55                                                          # front: Neon_B right of this (60 % seen from the street)

sheet()
B, T, S, A, C = Faces(), Faces(), Faces(), Faces(), Faces()           # Body, Trim, Sign, Neon_A, Neon_B
FACES = {"x": (-X, 0), "X": (X, 0), "y": (-Y, 1), "Y": (Y, 1), "z": (-Z, 2), "Z": (Z, 2)}

def ab(F, x0, x1, y0, y1, z0, z1, nm="dark", sides="xXyYzZ"):
    """axis box; small pieces take a corner of the named cell, neon gets plain uvs"""
    lo, hi = (x0, y0, z0), (x1, y1, z1)
    for c in sides:
        n, ax = FACES[c]; v = (hi if c.isupper() else lo)[ax]; u, w = [a for a in range(3) if a != ax]
        q = []
        for a, b in Q4:
            p = [0, 0, 0]; p[ax] = v; p[u] = (lo[u], hi[u])[a]; p[w] = (lo[w], hi[w])[b]; q.append(p)
        F.add(q, [cell(nm, .1+.2*a, .1+.2*b) for a, b in Q4] if nm else Q4, n)
def mir(F, xa, xb, y0, y1, z0, z1, nm="dark", sides="xXyYzZ"):
    """the box at +x (xa..xb) and its mirror at -x; sides as seen on the +x one"""
    ab(F, xa, xb, y0, y1, z0, z1, nm, sides)
    ab(F, -xb, -xa, y0, y1, z0, z1, nm, sides.translate(str.maketrans("xX", "Xx")))
def metal(F, x0, x1, y0, y1, z0, z1, n):
    """flat wall face in the "metal" cell (4.17 m across), cut so nothing is stretched; n: outward normal (X, -X or Y)"""
    along = 1 if abs(n.x) > .5 else 0; a0, a1 = (y0, y1) if along else (x0, x1); k = int(np.ceil((a1-a0)/4.17-1e-6)); e = np.linspace(a0, a1, k+1)
    d = (x1 if n.x > 0 else x0) if along else y1
    for c0, c1 in zip(e, e[1:]):
        q = [(d, c0, z0), (d, c1, z0), (d, c1, z1), (d, c0, z1)] if along else [(c0, d, z0), (c1, d, z0), (c1, d, z1), (c0, d, z1)]
        F.add(q, [cell("metal", (c-c0)/4.17, (z-z0)/(z1-z0)) for c, z in ((c0, z0), (c1, z0), (c1, z1), (c0, z1))], n)
def link(F, a, b):
    """thin hidden triangle from point a (a vertex of a line, or a spine point) to b"""
    a, b = Vector(a), Vector(b); d = b-a; o = d.cross(Z) if d.cross(Z).length > 1e-6*d.length else Vector(X)
    o = o.normalized()*.006; F.add([a, a+o, b], [(0, 0)]*3, o.cross(d))
def chain(F, pts):
    for p, q in zip(pts, pts[1:]): link(F, p, q)

def ring(F, xo, yf, yb, z0, z1, nm="dark", xi=XI, yif=-YI, yib=YI):
    """band round the room: outer |x| xo, front yf (< 0), back yb; inner |x| xi, front yif, back yib"""
    ab(F, -xo, xo, yf, yif, z0, z1, nm, "yzZ"); ab(F, -xo, xo, yib, yb, z0, z1, nm, "YzZ")               # front, back
    mir(F, xi, xo, yif, yib, z0, z1, nm, "XzZ")                                                           # sides
    ab(F, -xi, xi, yf, yif, z0, z1, nm, "Y"); ab(F, -xi, xi, yib, yb, z0, z1, nm, "y"); mir(F, xi, xo, yif, yib, z0, z1, nm, "x")   # inner faces
    mir(F, xi, xo, yf, yif, z0, z1, nm, "X"); mir(F, xi, xo, yib, yb, z0, z1, nm, "X")                   # outer side faces of the front and back strips
def corners(z0, z1):
    """four corner posts, two metal strips each: front 0.85 on the front / 0.45 on the side; back the same (L-shaped, outside the room)"""
    for xa, xb in ((6.90, 7.30), (7.35, 7.75)): mir(B, xa, xb, -11.70, -11.25, z0, z1, "dark", "xXyYZ")
    mir(B, 7.30, 7.35, -11.62, -11.25, z0, z1, "dark", "y")                                            # groove between the strips
    mir(B, 6.90, 7.75, YI, 11.45, z0, z1, "dark", "xXYZ"); mir(B, 7.30, 7.75, 11.00, YI, z0, z1, "dark", "XyZ")
def walls(z0, z1):
    """closed walls: the back, and both sides from y -0.60 to the back; standing ribs about every 1.4 m, 0.08 deep; slim post at the open side"""
    for sx in (-1, 1):
        metal(B, *sorted((sx*7.30, sx*7.50)), -.60, 11.00, z0, z1, X*sx); ab(B, *sorted((sx*7.30, sx*7.50)), -.60, 11.00, z0, z1, "dark", "yZ")
        ab(B, *sorted((sx*7.30, sx*7.62)), -.85, -.60, z0, z1, "dark", "xXyYZ")                       # slim post where the open side meets the wall
        for y in np.arange(.1, 10.95, 1.4): ab(T, *sorted((sx*7.50, sx*7.58)), y-.03, y+.03, z0, z1, "dark", ("X" if sx > 0 else "x")+"yY")
    metal(B, -6.90, 6.90, YI, 11.42, z0, z1, Y); ab(B, -6.90, 6.90, YI, 11.42, z0, z1, "dark", "Z")
    for x in np.arange(-6.3, 6.35, 1.4): ab(T, x-.03, x+.03, 11.42, 11.50, z0, z1, "dark", "xXY")
def uprights(z0, z1):
    """upright neon on the outer edge of every corner post, on the front (or back) and on the side; front right one Neon_B"""
    for sx in (-1, 1):
        F = C if sx > 0 else A; s = "xX" if sx > 0 else "Xx"
        ab(F, *sorted((sx*7.70, sx*7.80)), -11.75, -11.70, z0, z1, None, s[0]+s[1]+"yzZ"); ab(F, *sorted((sx*7.75, sx*7.80)), -11.70, -11.60, z0, z1, None, s[1]+"YzZ")
        ab(A, *sorted((sx*7.70, sx*7.80)), 11.45, 11.50, z0, z1, None, s[0]+s[1]+"YzZ"); ab(A, *sorted((sx*7.75, sx*7.80)), 11.35, 11.45, z0, z1, None, s[1]+"yzZ")
def band(z0=.02, z1=.55):
    """floor band, the widest part, with one neon line in the middle of its height; a core ring under it reaches z 0"""
    ring(B, XC, -YC, YC, 0, z0, "dark"); ring(B, 7.78, -11.70, YC, z0, z1, "dark")
    l0, l1 = (z0+z1)/2-.05, (z0+z1)/2+.05
    ab(A, -7.83, SPLIT, -11.75, -11.70, l0, l1, None, "xyzZ"); ab(C, SPLIT, 7.83, -11.75, -11.70, l0, l1, None, "XyzZ")
    ab(C, 7.78, 7.83, -11.70, 0, l0, l1, None, "XzZ"); ab(A, 7.78, 7.83, 0, YC, l0, l1, None, "XzZ")
    ab(A, -7.83, -7.78, -11.70, YC, l0, l1, None, "xzZ"); ab(A, -7.83, 7.83, YC, 11.50, l0, l1, None, "xXYzZ")
    m = (z0+z1)/2
    chain(A, [(SPLIT, -11.70, l0), (SPLIT, -11.46, m)]); chain(C, [(SPLIT, -11.70, l0), (SPLIT, -11.46, m), (7.54, -11.46, m)])
    return m

if VARIANT == 1:
    # ---- ground floor: plinth (the core ring, open at the door), corner posts, walls, slim front posts, door portal, top beam
    for x0, x1 in ((-XC, -1.26), (1.26, XC)): ab(B, x0, x1, -YC, -YI, 0, .25, "dark", "xXyYZ")
    ab(B, -XC, XC, YI, YC, 0, .25, "dark", "xXyYZ"); mir(B, XI, XC, -YI, YI, 0, .25, "dark", "xXZ")
    corners(.02, 4.82); walls(.25, 4.82)
    for xa in (1.26, 2.54): mir(B, xa, xa+.12, -11.45, -11.25, .25, 4.82, "dark", "xXyY")          # slim posts at x +-1.3 (door) and +-2.6
    ab(B, -1.38, 1.38, -11.45, -11.25, 3.36, 3.48, "dark", "yYz")                                    # portal top bar (opening 2.52 x 3.36), held by the door posts
    ab(S, -1.70, 1.70, -11.58, -11.25, 3.48, 4.82, None, "xXyz")                                     # Sign: flat dark header up to the beam
    ring(T, 7.70, -11.62, YC, 4.82, 5.32, "dark")                                                    # dark beam all round
    uprights(.02, 5.32)
    # plinth line, broken at the door; portal line (Neon_B)
    ab(A, -6.90, SPLIT, -11.50, -11.45, .10, .20, None, "yzZ"); ab(C, SPLIT, -1.26, -11.50, -11.45, .10, .20, None, "XyzZ"); ab(C, 1.26, 6.90, -11.50, -11.45, .10, .20, None, "xyzZ")
    ab(C, XC, 7.65, -11.25, 0, .10, .20, None, "XzZ"); ab(A, XC, 7.65, 0, 11.00, .10, .20, None, "XzZ"); ab(A, -7.65, -XC, -11.25, 11.00, .10, .20, None, "xzZ")
    ab(A, -7.55, 7.55, YC, 11.50, .10, .20, None, "xXYzZ")
    for sx in (-1, 1): ab(C, *sorted((sx*1.27, sx*1.37)), -11.50, -11.45, .02, 3.47, None, "xXyz")
    ab(C, -1.37, 1.37, -11.50, -11.45, 3.37, 3.47, None, "yzZ")
    # hidden joins: inside the plinth, corner posts, door posts and the beam
    LF, LB, RB, RF = (-7.1, -11.40), (-7.5, 11.33), (7.5, 11.33), (7.1, -11.40)
    chain(A, [(*LF, .125), (*LF, 5.07), (-7.5, -11.40, 5.07), (*LB, 5.07), (*LB, .125)]); chain(A, [(*LB, 5.07), (*RB, 5.07), (*RB, .125)])
    for v, s in (((-7.70, -11.70, .02), LF), ((-7.70, 11.45, .02), LB), ((7.70, 11.45, .02), RB), ((-6.90, -11.45, .10), LF), ((-XC, -11.25, .10), LF),
                 ((-7.55, YC, .10), LB), ((XC, 11.00, .10), RB)): link(A, v, (*s, .125))
    chain(C, [(-1.32, -11.35, .125), (-1.32, -11.35, 5.07), (1.32, -11.35, 5.07), (*RF, 5.07), (*RF, .125)]); chain(C, [(1.32, -11.35, 5.07), (1.32, -11.35, .125)])
    for v, s in (((7.70, -11.70, .02), RF), ((6.90, -11.45, .10), RF), ((XC, -11.25, .10), RF)): link(C, v, (*s, .125))
    link(C, (1.37, -11.45, .02), (1.32, -11.35, .125))
    TOP = 5.32
elif VARIANT == 2:
    # ---- upper floor: floor band with neon, corner posts, walls, slim front posts at +-2.6, top beam; uprights in line with V1
    m = band(); corners(.55, 3.57); walls(.55, 3.57)
    mir(B, 2.54, 2.66, -11.45, -11.25, .55, 3.57, "dark", "xXyY")
    ring(T, 7.70, -11.62, YC, 3.57, 3.92, "dark")
    ab(S, -.60, .60, -11.66, -11.62, 3.625, 3.865, None, "xXyzZ")                                    # Sign: small blank plate 1.20 x 0.24 on the beam
    uprights(.55, 3.92)
    chain(A, [(SPLIT, -11.46, m), (-7.54, -11.46, m), (-7.54, 11.335, m), (7.54, 11.335, m)])
    for v, s in (((-7.70, -11.70, .55), (-7.54, -11.46)), ((-7.70, 11.45, .55), (-7.54, 11.335)), ((7.70, 11.45, .55), (7.54, 11.335))): link(A, v, (*s, m))
    link(C, (7.70, -11.70, .55), (7.54, -11.46, m))
    TOP = 3.92
else:
    # ---- roof: floor band with neon, set-back parapet with a neon line on top (Neon_B), flat roof at 0.60, sign, AC units and a duct
    m = band()
    ab(B, -7.35, 7.35, -11.27, 11.10, .60, .60, "roof", "Z")                                         # flat roof (one face)
    ab(B, -7.20, 7.20, -YI, -11.10, .55, .60, "dark", "zY"); ab(B, -7.20, 7.20, 11.10, YI, .55, .60, "dark", "zy")
    mir(B, 7.20, XI, -YI, YI, .55, .60, "dark", "zx")                                                # underside closed outside |x| 7.2, |y| 11.1
    ring(T, 7.55, -11.47, 11.30, .55, 1.15, "dark", 7.35, -11.27, 11.10)                                    # set-back parapet (Trim) (inner faces face the roof)
    ab(C, -7.55, -3.12, -11.52, -11.47, 1.03, 1.13, None, "xyzZ"); ab(C, 3.12, 7.55, -11.52, -11.47, 1.03, 1.13, None, "XyzZ")
    mir(C, 7.55, 7.60, -11.47, 11.30, 1.03, 1.13, None, "XzZ"); ab(C, -7.55, 7.55, 11.30, 11.35, 1.03, 1.13, None, "YzZ")
    # sign: blank black panel 6.00 x 1.30 facing -Y, 0.35 deep, finished back, two struts to the roof; Neon_A frame 0.12 wide round it
    ab(S, -3.0, 3.0, -11.60, -11.25, 1.05, 2.35, None)                                               # Sign: the big panel
    for x in (-2.0, 2.0): S.beam((x, -11.30, 1.9), (x, -10.30, .60), (.08, .08), strip="metal", caps="")
    ab(A, -3.12, 3.12, -11.65, -11.32, .93, 1.05, None, "xXyzY"); ab(A, -3.12, 3.12, -11.65, -11.32, 2.35, 2.47, None, "xXyZY")
    ab(A, -3.12, -3.0, -11.65, -11.32, 1.05, 2.35, None, "xyY"); ab(A, 3.0, 3.12, -11.65, -11.32, 1.05, 2.35, None, "XyY")
    # roof units: two low AC units with fans on top, one flat duct
    for x0 in (-4.6, -3.0):
        ab(B, x0, x0+1.2, 2.0, 3.2, .60, 1.20, "louvre", "xXyY"); B.add([(x0, 2.0, 1.2), (x0+1.2, 2.0, 1.2), (x0+1.2, 3.2, 1.2), (x0, 3.2, 1.2)], [cell("fan", a, b) for a, b in Q4], Z)
    ab(B, -1.8, 4.0, 2.4, 2.8, .60, .85, "metal", "xXyYZ")
    # hidden joins: band, parapet, sign
    chain(A, [(SPLIT, -11.46, m), (-3.0, -11.46, m), (-3.0, -11.37, .80), (-3.12, -11.32, .93)])
    chain(C, [(7.54, -11.46, m), (7.45, -11.40, m), (7.45, -11.40, .80), (7.55, -11.47, 1.03)])
    TOP = None

# ---- the owner's rules
v = {n: np.array([tuple(p) for p in F.v]) for n, F in (("Body", B), ("Trim", T), ("Sign", S), ("Neon_A", A), ("Neon_B", C))}
allv = np.vstack(list(v.values())); e = 1e-5
assert allv[:, 2].min() > -e and np.abs(allv[:, 0]).max() <= 7.83+e and allv[:, 1].min() >= -11.75-e and allv[:, 1].max() <= 11.50+e, "outside the limits"
low = allv[allv[:, 2] < .01]; assert np.abs(low[:, 0]).max() <= XC+e and np.abs(low[:, 1]).max() <= 11.48+e, "only the core ring may touch z 0"
if VARIANT in (1, 2):
    assert not ((np.abs(allv[:, 0]) < XI-e) & (np.abs(allv[:, 1]) < YI-e)).any(), "V1/V2 must be hollow"
    assert abs(allv[:, 2].max()-TOP) < e, "top must be exactly %.2f" % TOP
    open_side = (np.abs(allv[:, 0]) > XI-e) & (allv[:, 1] > -10.75+e) & (allv[:, 1] < -.85-e); assert not open_side.any(), "sides must stay open"
if VARIANT == 1:
    door = (np.abs(allv[:, 0]) < 1.26-e) & (allv[:, 1] < -YI+e) & (allv[:, 2] < 3.36-e); assert not door.any(), "something in the door"
tris = {n: sum(len(f)-2 for f in F.f) for n, F in (("Body", B), ("Trim", T), ("Sign", S), ("Neon_A", A), ("Neon_B", C))}
assert sum(tris.values()) <= (2000, 1200, 2500)[VARIANT-1], "over this variant's own limit: %s" % tris
finish_(Body=B, Trim=T, Sign=S, Neon_A=A, Neon_B=C)
