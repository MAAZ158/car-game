# Deal_Ext_City: elegant city dealership exterior (style 5 of DEALERSHIP_EXTERIORS.md), started from Deal_Ext_Neon (same variants, stacking
# heights, hollow room, open sides, door, limits, hidden joins and asserts). Origin = middle of the building, front -Y, pivot foot.
# Cream marble corner piers, slim bronze edges, warm light lines; shared Deal_Sheet (_Deal/deal.py), patterns in metres, never stretched.
# Parts in every variant: Body (precise), Trim, Sign (blank, near-black), Neon_A (white; the game colours it warm). No Body piece above the door;
# V1's front sill, posts and portal are Trim so the portal hangs on the rest of Trim (piers and walls keep the collision).
# Sign: V1 the small header over the door, V2 a small plate on the top beam, V3 the big panel. Light lines are joined by thin hidden
# triangles inside piers, sill, band and beam only, never through an opening.
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "_Pipeline"), os.path.join(HERE, "..", "_ShinTowers"), os.path.join(HERE, "..", "_Deal")]
from lib import *
from tower import finish_
import deal; from deal import S as SV, M, CELL, N
from kit import Faces
from math import ceil

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
Q4 = ((0, 0), (1, 0), (1, 1), (0, 1))
XI, YI = 7.30, 11.22                                                   # hollow inside (V1, V2): no vertex with |x| < XI and |y| < YI
XC, YC = 7.60, 11.45                                                   # core ring, the only thing at z 0

deal.sheet()
B, T, S, A = Faces(), Faces(), Faces(), Faces()                        # Body, Trim, Sign, Neon_A
FACES = {"x": (-X, 0), "X": (X, 0), "y": (-Y, 1), "Y": (Y, 1), "z": (-Z, 2), "Z": (Z, 2)}

def ab(F, x0, x1, y0, y1, z0, z1, nm="bronze", sides="xXyYzZ"):
    """axis box. Strips: pattern in metres along the longer side, the face cut across so the strip is never stretched; flat colours: their swatch"""
    lo, hi = (x0, y0, z0), (x1, y1, z1)
    for c in sides:
        n, ax = FACES[c]; d = (hi if c.isupper() else lo)[ax]; u, w = [a for a in range(3) if a != ax]
        if hi[u]-lo[u] < hi[w]-lo[w]: u, w = w, u
        hm = CELL[nm][4]*CELL[nm][3]/N*.999 if nm and CELL[nm][4] else 1e9
        e = np.linspace(lo[w], hi[w], max(1, ceil((hi[w]-lo[w])/hm))+1)
        for w0, w1 in zip(e, e[1:]):
            q = []
            for a, b in Q4:
                p = [0, 0, 0]; p[ax] = d; p[u] = (lo[u], hi[u])[a]; p[w] = (w0, w1)[b]; q.append(p)
            uv = Q4 if nm is None else [SV(nm, .5, .5)]*4 if CELL[nm][4] is None else [M(nm, p[u]-lo[u]+1.7*ax, p[w]-w0) for p in q]
            F.add(q, uv, n)
def mir(F, xa, xb, y0, y1, z0, z1, nm="bronze", sides="xXyYzZ"):
    """the box at +x (xa..xb) and its mirror at -x; sides as seen on the +x one"""
    ab(F, xa, xb, y0, y1, z0, z1, nm, sides)
    ab(F, -xb, -xa, y0, y1, z0, z1, nm, sides.translate(str.maketrans("xX", "Xx")))
def link(F, a, b):
    """thin hidden triangle from point a (a vertex of a line, or a spine point) to b"""
    a, b = Vector(a), Vector(b); d = b-a; o = d.cross(Z) if d.cross(Z).length > 1e-6*d.length else Vector(X)
    o = o.normalized()*.006; F.add([a, a+o, b], [(0, 0)]*3, o.cross(d))
def chain(F, pts):
    for p, q in zip(pts, pts[1:]): link(F, p, q)
def ring(F, xo, yf, yb, z0, z1, nm="bronze", xi=XI, yif=-YI, yib=YI, tb="zZ"):
    """band round the room: outer |x| xo, front yf (< 0), back yb; inner |x| xi, front yif, back yib; tb: which of bottom / top to make"""
    ab(F, -xo, xo, yf, yif, z0, z1, nm, "y"+tb); ab(F, -xo, xo, yib, yb, z0, z1, nm, "Y"+tb)
    mir(F, xi, xo, yif, yib, z0, z1, nm, "X"+tb)
    ab(F, -xi, xi, yf, yif, z0, z1, nm, "Y"); ab(F, -xi, xi, yib, yb, z0, z1, nm, "y"); mir(F, xi, xo, yif, yib, z0, z1, nm, "x")
    mir(F, xi, xo, yf, yif, z0, z1, nm, "X"); mir(F, xi, xo, yib, yb, z0, z1, nm, "X")

def piers(z0, z1, lz0, lz1, hub_z):
    """four L-shaped cream marble piers outside the room: 1.30 on the front (|x| 6.45..7.75), 0.95 on the side; two light lines on every
    outer face, 0.12 in from its edges, 0.08 wide, 0.05 in front of the stone; each line joined inside the pier to the pier's hub"""
    mir(B, 6.45, 7.75, -11.70, -11.25, z0, z1, "marble", "xXyY"); mir(B, 7.30, 7.75, -11.25, -10.75, z0, z1, "marble", "xXY")
    mir(B, 6.45, 7.75, YI, 11.42, z0, z1, "marble", "xXyY"); mir(B, 7.30, 7.75, 10.75, YI, z0, z1, "marble", "xXy")
    hubs = []
    for sx in (-1, 1):
        o, i = ("x", "X") if sx < 0 else ("X", "x")
        for yf, yl, ys, back in ((-11.75, -11.70, ((-11.58, -11.50), (-10.95, -10.87)), False), (11.42, 11.47, ((10.87, 10.95), (11.22, 11.30)), True)):
            h = (sx*7.52, 11.32 if back else -11.47, hub_z); hubs.append(h)
            for xa, xb in ((6.57, 6.65), (7.55, 7.63)):
                ab(A, *sorted((sx*xa, sx*xb)), min(yf, yl), max(yf, yl), lz0, lz1, None, "xXzZ"+("Y" if back else "y")); link(A, (sx*xa, 11.42 if back else -11.70, lz0), h)
            for ya, yb in ys:
                ab(A, *sorted((sx*7.75, sx*7.80)), ya, yb, lz0, lz1, None, o+"yYzZ"); link(A, (sx*7.75, ya if back else yb, lz0), h)
    return hubs
def walls(z0, z1):
    """closed walls at the back and the back part of the sides: one large marble panel each, set back 0.08 inside a bronze frame 0.18 wide"""
    for sx in (-1, 1):
        o = "X" if sx > 0 else "x"
        ab(B, *sorted((sx*7.30, sx*7.50)), -.60, 10.75, z0, z1, "marble", "xXy")
        for a, b, c, d, s in ((-.60, 10.75, z0, z0+.18, "yYZ"), (-.60, 10.75, z1-.18, z1, "yYz"), (-.60, -.42, z0+.18, z1-.18, "yY"), (10.57, 10.75, z0+.18, z1-.18, "yY")):
            ab(T, *sorted((sx*7.50, sx*7.58)), a, b, c, d, "bronze", o+s)
    ab(B, -6.45, 6.45, YI, 11.42, z0, z1, "marble", "yY")
    for a, b, c, d, s in ((-6.45, 6.45, z0, z0+.18, "xXZ"), (-6.45, 6.45, z1-.18, z1, "xXz"), (-6.45, -6.27, z0+.18, z1-.18, "xX"), (6.27, 6.45, z0+.18, z1-.18, "xX")):
        ab(T, a, b, 11.42, 11.50, c, d, "bronze", "Y"+s)
def opening(z0, z1):
    """slim dark bronze frame inside the front opening, along the piers and under the beam (Trim)"""
    mir(T, 6.35, 6.45, -11.62, -11.32, z0, z1-.10, "bronze", "xyY"); ab(T, -6.45, 6.45, -11.62, -11.32, z1-.10, z1, "bronze", "yYz")

if VARIANT == 1:
    # ---- ground floor: bronze sill (the core ring, open at the door), piers on bronze feet, walls, posts at +-2.6, door portal, beam
    for x0, x1 in ((-XC, -1.26), (1.26, XC)): ab(T, x0, x1, -YC, -YI, 0, .20, "bronze", "xXyYZ")        # front sill in Trim: it holds the portal to the frame
    ab(B, -XC, XC, YI, YC, 0, .20, "bronze", "xXyYZ"); mir(B, XI, XC, -YI, YI, 0, .20, "bronze", "xXZ")
    mir(B, 6.42, 7.78, -11.73, -11.25, .02, .25, "bronze", "xXyYZ"); mir(B, 7.30, 7.78, -11.25, -10.75, .02, .25, "bronze", "xXYZ")      # pier feet
    mir(B, 6.42, 7.78, YI, YC, .02, .25, "bronze", "xXyYZ"); mir(B, 7.30, 7.78, 10.75, YI, .02, .25, "bronze", "xXyZ")
    hubs = piers(.25, 4.90, .37, 4.78, .37); walls(.20, 4.90); opening(.20, 4.90)
    mir(T, 2.54, 2.66, -11.45, -11.25, .20, 4.90, "bronze", "xXyY")                                  # slim posts at x +-2.6 (Trim, on the Trim sill)
    mir(T, 1.26, 1.38, -11.45, -11.25, .20, 3.47, "bronze", "xXyY"); ab(T, -1.38, 1.38, -11.45, -11.25, 3.36, 3.47, "bronze", "yYzZ")   # portal round 2.52 x 3.36
    ab(S, -1.60, 1.60, -11.55, -11.25, 3.48, 3.95, None)                                             # Sign: small dark header
    ring(T, 7.78, -11.72, YC, 4.90, 5.32, "bronze")                                                  # bronze beam all round
    mir(A, 1.28, 1.36, -11.50, -11.45, .20, 3.46, None, "xXy"); ab(A, -1.36, 1.36, -11.50, -11.45, 3.38, 3.46, None, "yzZ")      # light line round the portal
    for h in hubs: link(A, h, (h[0], h[1], 5.11))
    chain(A, [(-7.52, -11.47, 5.11), (7.52, -11.47, 5.11), (7.52, 11.32, 5.11), (-7.52, 11.32, 5.11)])                      # inside the beam
    chain(A, [(1.36, -11.45, .20), (1.32, -11.35, .10), (7.0, -11.35, .10), (7.0, -11.35, .37), (7.52, -11.47, .37)])          # sill, foot, pier
    TOP = 5.32
elif VARIANT == 2:
    # ---- upper floor: bronze ledge (widest), marble band with a light line above the ledge, piers, walls, posts at +-2.6, beam, small plate
    ring(B, XC, -YC, YC, 0, .02, "bronze", tb="z"); ring(B, 7.82, -11.75, 11.50, .02, .20, "bronze")
    ring(B, 7.75, -11.70, 11.42, .20, .55, "marble", tb="Z")
    ab(A, -7.80, 7.80, -11.75, -11.70, .22, .32, None, "xXyzZ"); mir(A, 7.75, 7.80, -11.70, 11.42, .22, .32, None, "XzZ"); ab(A, -7.80, 7.80, 11.42, 11.47, .22, .32, None, "xXYzZ")
    hubs = piers(.55, 3.62, .67, 3.50, .67); walls(.55, 3.62); opening(.55, 3.62)
    mir(B, 2.54, 2.66, -11.45, -11.25, .55, 3.62, "bronze", "xXyY")
    ring(T, 7.78, -11.72, YC, 3.62, 3.92, "bronze")
    ab(S, -.60, .60, -11.75, -11.72, 3.65, 3.89, None, "xXyzZ")                                      # Sign: small blank plate 1.20 x 0.24 on the beam
    for h in hubs: link(A, h, (h[0], h[1], .375))
    chain(A, [(7.75, -11.70, .22), (7.52, -11.47, .375), (-7.52, -11.47, .375), (-7.52, 11.32, .375), (7.52, 11.32, .375), (7.52, -11.47, .375)])   # inside the band
    TOP = 3.92
else:
    # ---- roof: ledge, plain marble parapet set back 0.10 with a light line at its foot and a bronze cap, taupe roof at 0.60, sign, AC units, duct
    ring(B, XC, -YC, YC, 0, .02, "bronze", tb="z"); ring(B, 7.82, -11.75, 11.50, .02, .20, "bronze")
    ring(B, 7.65, -11.60, 11.32, .20, 1.75, "marble", 7.40, -11.35, 11.10, tb="")
    ring(B, 7.68, -11.63, 11.35, 1.75, 1.83, "bronze", 7.37, -11.32, 11.07)
    ab(B, -7.40, 7.40, -11.35, 11.10, .60, .60, "taupe", "Z")                                        # flat roof
    ab(B, -7.20, 7.20, -11.35, -11.10, .55, .60, "taupe", "zY"); mir(B, 7.20, 7.40, -11.35, 11.10, .55, .60, "taupe", "zx")   # closed underside outside |x| 7.2, |y| 11.1
    ab(A, -7.70, 7.70, -11.65, -11.60, .22, .32, None, "xXyzZ"); mir(A, 7.65, 7.70, -11.60, 11.32, .22, .32, None, "XzZ"); ab(A, -7.70, 7.70, 11.32, 11.37, .22, .32, None, "xXYzZ")
    # sign: blank near-black panel 6.00 x 1.30 facing -Y in front of the parapet, finished back; bronze frame 0.10 wide round it (Trim)
    ab(S, -3.0, 3.0, -11.72, -11.63, .75, 2.05, None)
    ab(T, -3.10, 3.10, -11.75, -11.63, .65, .75, "bronze", "xXyYz"); ab(T, -3.10, 3.10, -11.75, -11.63, 2.05, 2.15, "bronze", "xXyYZ")
    mir(T, 3.0, 3.10, -11.75, -11.63, .75, 2.05, "bronze", "XyY")
    # roof units, lower than the parapet: two AC units (bronze sides, dark top) and a flat dark duct
    for x0 in (-4.6, -3.0): ab(B, x0, x0+1.2, 2.0, 3.2, .60, 1.20, "bronze", "xXyY"); ab(B, x0, x0+1.2, 2.0, 3.2, .60, 1.20, "dark", "Z")
    ab(B, -1.8, 4.0, 2.4, 2.8, .60, .85, "dark", "xXyYZ")
    TOP = None

# ---- the owner's rules
v = {n: np.array([tuple(p) for p in F.v]) for n, F in (("Body", B), ("Trim", T), ("Sign", S), ("Neon_A", A))}
allv = np.vstack(list(v.values())); e = 1e-5
assert allv[:, 2].min() > -e and np.abs(allv[:, 0]).max() <= 7.83+e and allv[:, 1].min() >= -11.75-e and allv[:, 1].max() <= 11.50+e, "outside the limits"
low = allv[allv[:, 2] < .01]; assert np.abs(low[:, 0]).max() <= XC+e and np.abs(low[:, 1]).max() <= 11.48+e, "only the core ring may touch z 0"
if VARIANT in (1, 2):
    assert not ((np.abs(allv[:, 0]) < XI-e) & (np.abs(allv[:, 1]) < YI-e)).any(), "V1/V2 must be hollow"
    assert abs(allv[:, 2].max()-TOP) < e, "top must be exactly %.2f" % TOP
    open_side = (np.abs(allv[:, 0]) > XI-e) & (allv[:, 1] > -10.75+e) & (allv[:, 1] < -.85-e); assert not open_side.any(), "sides must stay open"
if VARIANT == 1:
    door = (np.abs(allv[:, 0]) < 1.26-e) & (allv[:, 1] < -YI+e) & (allv[:, 2] < 3.36-e); assert not door.any(), "something in the door"
    b = v["Body"]; assert not ((np.abs(b[:, 0]) < 1.26-e) & (b[:, 1] < -YI+e)).any(), "a Body piece crosses above the door"
tris = {n: sum(len(f)-2 for f in F.f) for n, F in (("Body", B), ("Trim", T), ("Sign", S), ("Neon_A", A))}
assert sum(tris.values()) <= (2000, 1200, 2500)[VARIANT-1], "over this variant's own limit: %s" % tris
finish_(Body=B, Trim=T, Sign=S, Neon_A=A)
