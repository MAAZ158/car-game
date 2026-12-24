# Deal_Garage: modern garage beside every dealership (brief.txt, DEALERSHIP_GARAGE.md). Origin = middle, front -Y, pivot foot.
# 8.96 x 8.68 x 4.28 m. Seen from the street the glass room is on the LEFT (-x), the workbench on the RIGHT (+x).
# Box helpers and hidden joins after Deal_Ext_City; own sheet made here like Deal_Ext_Harbour (strips in metres, never stretched).
# Hidden joins: thin sliver triangles from a corner of each piece to a hub at z 3.6 inside the solid roof / wall shell; they leave a piece only where it touches.
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "_Pipeline"), os.path.join(HERE, "..", "_ShinTowers")]
from lib import *
from tower import finish_
from kit import Faces
from math import ceil, floor, cos, sin, pi
import numpy as np

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
Q4 = ((0, 0), (1, 0), (1, 1), (0, 1))

# ---- own sheet: strips (bottom px, height px, metres across, metres tall); all repeat both ways
SHEET, N = "Deal_Garage_Sheet.png", 1024; STRIP = {}; _t = 0
for _n, _h, _m in (("conc", 192, 4), ("concw", 128, 4), ("wood", 128, 2), ("woodl", 64, 4), ("dwood", 128, 2), ("slat", 32, 4), ("floor", 224, 4),
                   ("metal", 32, 1), ("top", 32, 2), ("cup", 32, 2), ("flat", 32, 1)):
    STRIP[_n] = (_t, _h, _m, _m*_h/N); _t += _h
FLAT = ["joint", "card", "dbox", "olive", "red", "blue", "cream", "green", "steel"]
FLATC = [(.018, .018, .022), (.55, .40, .25), (.17, .16, .15), (.30, .33, .22), (.45, .13, .10), (.15, .22, .36), (.76, .71, .59), (.15, .26, .19), (.58, .58, .60)]

def garage_sheet():
    rgb, hgt, rgh = np.zeros((N, N, 3)), np.full((N, N), .5), np.full((N, N), .8)
    def soft(seed, h, gh, gw):                                          # soft patches 0..1, repeating both ways
        r = np.random.RandomState(seed).rand(gh, gw); y, x = np.arange(h)/h*gh, np.arange(N)/N*gw; i, j = y.astype(int), x.astype(int); a, b = y-i, x-j; a, b = (a*a*(3-2*a))[:, None], (b*b*(3-2*b))[None]
        k, l = (i+1) % gh, (j+1) % gw; return (r[i][:, j]*(1-b)+r[i][:, l]*b)*(1-a)+(r[k][:, j]*(1-b)+r[k][:, l]*b)*a
    def put(n, c, h, r): t, H, _, _ = STRIP[n]; s = slice(N-t-H, N-t); rgb[s], hgt[s], rgh[s] = c, h, r
    def concrete(n, base, seed):                                        # fair-faced concrete: soft clouds and a few pores
        H = STRIP[n][1]; g = .55*soft(seed, H, 4, 16)+.30*soft(seed+1, H, 12, 48)+.15*soft(seed+2, H, 40, 160); pr = (np.random.RandomState(seed).rand(H, N) > .996)
        put(n, np.array(base)*((.86+.28*g)*(1-.35*pr))[..., None], .5+.12*g-.3*pr, .82+.08*g)
    def boards(n, base, seed):                                          # two boards across the strip, grain along it, dark joint between
        H = STRIP[n][1]; y = np.arange(H)+.5; f = (y/H*2) % 1; k = np.clip((np.minimum(f, 1-f)*H/2-1)/1.5, 0, 1)[:, None]; b = (y/H*2).astype(int)
        gr = .6*soft(seed, H, 40, 10)+.4*soft(seed+1, H, 90, 36); tone = np.random.RandomState(seed).uniform(.9, 1.1, 2)[b][:, None]
        c = np.array(base)*(tone*(.85+.3*gr))[..., None]; put(n, c*k[..., None]+np.array(base)*.3*(1-k[..., None]), .3+.4*k+.05*gr, .7)
    def plain(n, base, seed, gh, gw, amp, r, bump=.05):
        H = STRIP[n][1]; g = soft(seed, H, gh, gw); put(n, np.array(base)*(1-amp+2*amp*g)[..., None], .5+bump*g, r)
    concrete("conc", (.31, .334, .38), 11); concrete("concw", (.43, .41, .38), 21)
    boards("wood", (.64, .48, .33), 31); boards("woodl", (.84, .62, .40), 36); boards("dwood", (.30, .20, .13), 41)
    plain("slat", (.21, .155, .11), 51, 24, 6, .12, .45); plain("floor", (.52, .50, .47), 61, 3, 14, .06, .30, .004)
    plain("metal", (.05, .05, .055), 71, 4, 32, .08, .45); plain("top", (.74, .72, .68), 81, 4, 32, .04, .55); plain("cup", (.105, .105, .11), 91, 1, 6, .03, .6)
    t, H, _, _ = STRIP["flat"]
    for k, c in enumerate(FLATC): rgb[N-t-H:N-t, k*64:(k+1)*64] = c
    maps(SHEET, np.dstack([rgb, np.ones((N, N))]), hgt, P["materials"]["sheet"], rough=rgh)
    G = 256; gl = np.ones((G, G, 4)); gl[..., :3] = (.86, .84, .80); gl[..., 3] = .22      # glass: clear, warm grey
    maps("Deal_Garage_Glass.png", gl, np.full((G, G), .5), P["materials"]["glass"], rough=np.full((G, G), .1))
def S(n, a, b): t, h, m, _ = STRIP[n]; e = 1.5; return (a/m, 1-(t+h-e-min(max(b, 0), 1)*(h-2*e))/N)      # a: metres sideways, b: 0..1 up the strip
def flat(n): return S("flat", (FLAT.index(n)*64+32)/N, .5)

garage_sheet()
B, BE, IN, ME, GL, LA, DE = (Faces() for _ in range(7))              # Body, Bench, Interior, Metal, Glass, Lamps, Details
FACES = {"x": (-X, 0), "X": (X, 0), "y": (-Y, 1), "Y": (Y, 1), "z": (-Z, 2), "Z": (Z, 2)}

def ab(F, x0, x1, y0, y1, z0, z1, nm, sides="xXyYzZ", along=None):
    """axis box (a zero-thick one gives a single face). Strips: pattern in metres along u, the face cut across at whole strip heights in
    world space, so the pattern runs on from face to face and is never stretched; flat colours: their swatch; None: 0..1"""
    lo, hi = (x0, y0, z0), (x1, y1, z1)
    for c in sides:
        n, ax = FACES[c]; d = (hi if c.isupper() else lo)[ax]; u, w = [a for a in range(3) if a != ax]
        if along == w or (along is None and hi[u]-lo[u] < hi[w]-lo[w]): u, w = w, u
        hm = STRIP[nm][3] if nm in STRIP else 1e9
        e = sorted({lo[w], hi[w]} | {k*hm for k in range(ceil(lo[w]/hm), floor(hi[w]/hm)+1) if lo[w]+1e-4 < k*hm < hi[w]-1e-4}) if hm < 1e8 else [lo[w], hi[w]]
        for w0, w1 in zip(e, e[1:]):
            q = []
            for a, b in Q4:
                p = [0, 0, 0]; p[ax] = d; p[u] = (lo[u], hi[u])[a]; p[w] = (w0, w1)[b]; q.append(p)
            k0 = floor((w0+w1)/2/hm) if hm < 1e8 else 0
            uv = Q4 if nm is None else [flat(nm)]*4 if nm in FLAT else [S(nm, p[u]+1.7*ax, (p[w]-k0*hm)/hm) for p in q]
            F.add(q, uv, n)
def link(F, a, b):
    """thin hidden triangle from point a to b"""
    a, b = Vector(a), Vector(b); d = b-a
    if d.length < 1e-6: return
    o = d.cross(Z) if d.cross(Z).length > 1e-6*d.length else Vector(X)
    o = o.normalized()*.006; F.add([a, a+o, b], [(0, 0)]*3, o.cross(d))
def chain(F, pts):
    for p, q in zip(pts, pts[1:]): link(F, p, q)
HUB = (0, 0, 3.6)                                                      # inside the roof slab: z 3.32..4.20 is solid all over
def up(F, p, *via):
    q = via[-1] if via else p; chain(F, [p, *via, (q[0], q[1], 3.6), HUB])
def can(F, cx, cy, z0, r, h, nm, cap="steel"):
    """eight-sided canister standing on z0"""
    P8 = [(cx+r*cos(pi*k/4+pi/8), cy+r*sin(pi*k/4+pi/8)) for k in range(8)]
    for k in range(8):
        (ax_, ay_), (bx, by) = P8[k], P8[(k+1) % 8]
        F.add([(ax_, ay_, z0), (bx, by, z0), (bx, by, z0+h), (ax_, ay_, z0+h)], [flat(nm)]*4, Vector(((ax_+bx)/2-cx, (ay_+by)/2-cy, 0)))
    F.add([(x, y, z0+h) for x, y in P8], [flat(cap)]*8, Z)
    return (cx+r*cos(pi/8), cy-r*sin(pi/8), z0)                         # a corner on its back edge

OX, OY = 4.476, 4.336                                                  # outer faces; joints and roof edge reach 4.48 / 4.34
IX, IYB, IYF, PF = 4.03, 4.04, -4.04, -4.29                            # inside of the side walls, back wall, back of the band, front of the piers
ZO, ZC, ZR, ZT, J, JI = 3.15, 3.30, 3.32, 4.20, .02, .004              # opening top, ceiling, roof underside, roof top, half an outside / inside joint

# ---- Body: separate closed concrete boxes, the inside stays empty, no floor
for s in (-1, 1):
    o, i = ("x", "X") if s < 0 else ("X", "x"); xa, xb = sorted((s*IX, s*OX))
    ab(B, xa, xb, PF, IYF, 0, ZO, "conc")                              # front pier
    ab(B, xa, xb, IYF, IYB, 0, ZT, "conc", o+"yYzZ"); ab(B, xa, xb, IYF, IYB, 0, ZT, "concw", i)      # side wall
ab(B, -OX, OX, IYB, OY, 0, ZT, "conc", "xXYzZ"); ab(B, -OX, OX, IYB, OY, 0, ZT, "concw", "y")        # back wall
ab(B, -OX, OX, -OY, IYF, ZO, ZT, "conc")                               # band, 0.05 in front of the piers
ab(B, -IX, IX, IYF, IYB, ZR, ZT, "conc")                               # roof slab above the ceiling
# joints: nearly black strips 0.04 wide, 4 mm in front of the panels, rows at 1.0 and 3.15, uprights about every 2.9 m
for s in (-1, 1):
    fx = s*4.48; f = "X" if s > 0 else "x"
    for h in (1.0, ZO): ab(B, fx, fx, PF, OY, h-J, h+J, "joint", f)
    for y in (-1.45, 1.45): ab(B, fx, fx, y-J, y+J, 0, ZT, "joint", f)
    ab(B, *sorted((s*4.10, s*OX)), PF-.004, PF-.004, 1.0-J, 1.0+J, "joint", "y")                          # pier front
    for x in (1.49,): ab(B, s*x-J, s*x+J, -4.34, -4.34, 3.21, ZT, "joint", "y"); ab(B, s*x-J, s*x+J, 4.34, 4.34, 0, ZT, "joint", "Y")
    ab(B, s*3.25-JI, s*3.25+JI, IYB-JI, IYB-JI, .02, ZC, "joint", "y")    # inside the back wall, beside the door
    ab(B, *sorted((s*2.42, s*IX)), IYB-JI, IYB-JI, 1.60-JI, 1.60+JI, "joint", "y")
for h in (1.0, ZO): ab(B, -OX, OX, 4.34, 4.34, h-J, h+J, "joint", "Y")

# ---- Interior: polished floor (0.02, flush with the opening), dark wood ceiling, light wood walls, shelves, back door, seat
ab(IN, -IX, IX, PF, IYB, 0, .02, "floor", "yZ")
ab(IN, -IX, IX, IYF, IYB, ZC, ZC, "dwood", "z", along=1)              # boards along y
ab(IN, 4.01, 4.01, -3.60, IYB, .90, ZC, "wood", "x", along=1)          # above the bench
ab(IN, -4.01, -4.01, -2.40, IYB, .02, ZC, "woodl", "X", along=1)       # inside the glass room: lighter, warmer wood
ab(IN, -4.01, -3.55, -1.20, 1.60, .02, .44, "cup", "XyYZ")              # low dark seat
for z in (1.55, 2.15): ab(IN, 3.66, 4.01, -3.50, 3.50, z, z+.05, "cup", "xyYzZ")
ab(IN, -2.30, 2.30, 4.035, 4.035, .02, 2.52, "joint", "y")             # dark back of the door
p = 2.5/14
for k in range(14): z0 = .02+k*p+.014; ab(IN, -2.30, 2.30, 4.005, 4.035, z0, z0+.15, "slat", "yzZ")     # 14 bronze slats, 0.03 relief

# ---- Bench: four plain smooth dark cupboard doors with thin black gaps and a pale top
ab(BE, 3.25, IX, -3.60, 3.60, .02, .86, "cup", "xyY"); ab(BE, 3.22, IX, -3.62, 3.62, .86, .90, "top", "xyYzZ")
for y in (-1.8, 0, 1.8): ab(BE, 3.25-JI, 3.25-JI, y-JI, y+JI, .02, .86, "joint", "x")

# ---- Details: nine simple objects on the bench and shelves, backs at x 4.00
objs = []
def bx(x0, y0, z0, dx, dy, dz, nm):
    ab(DE, 4.00-dx, 4.00, y0, y0+dy, z0, z0+dz, nm, "xXyYZ"); objs.append((4.00, y0, z0))
objs.append(can(DE, 4.00-.07, -2.75, .90, .07, .24, "olive")); objs.append(can(DE, 4.00-.06, -2.52, .90, .06, .18, "red"))
bx(0, -1.10, .90, .30, .38, .22, "card"); bx(0, 2.10, .90, .26, .26, .26, "dbox")
for k, c in enumerate(("blue", "cream", "green")): ab(DE, 3.78, 4.00, .40+k*.05, .45+k*.05, 1.60, 1.88-.03*k, c, "xXyYZ")
objs.append((4.00, .40, 1.60))
bx(0, -2.10, 1.60, .30, .40, .18, "card"); objs.append(can(DE, 4.00-.065, 2.55, 1.60, .065, .26, "olive"))
bx(0, -1.00, 2.20, .28, .46, .20, "dbox"); bx(0, 1.40, 2.20, .26, .26, .26, "card")
for q in objs: up(DE, q, (4.20, q[1], q[2]))

# ---- Metal: door frame, glass room frame, folded gate, lamp frames, opening trim, roof edge, spot frames
for s in (-1, 1): ab(ME, *sorted((s*2.30, s*2.42)), 3.98, 4.04, .02, 2.52, "metal", "xXy")
ab(ME, -2.42, 2.42, 3.98, 4.04, 2.52, 2.64, "metal", "xXyzZ"); up(ME, (2.42, 4.04, 2.64), (2.42, 4.19, 2.64))
GY = (-2.40, -.25, 1.90, 4.01)                                         # the glass room's four posts (car side, x -2.33)
PY = [(max(y-.03, -2.43), min(y+.03, IYB)) for y in GY]               # posts full height, rail pieces between them share their corners
for y0, y1 in PY: ab(ME, -2.36, -2.30, y0, y1, .02, ZC, "metal", "xXyYZ")
for z0, z1 in ((.02, .08), (3.22, ZC)):
    for (_, y0), (y1, _) in zip(PY, PY[1:]): ab(ME, -2.36, -2.30, y0, y1, z0, z1, "metal", "xXzZ")
    ab(ME, -IX, -2.36, -2.43, -2.37, z0, z1, "metal", "yYzZ")
ab(ME, -IX, -3.99, -2.43, -2.37, .08, 3.22, "metal", "Xy")             # channel at the wall
up(ME, (-2.30, IYB, ZC))
GX = np.linspace(-3.92, -2.24, 9); ge = [-IX]                           # gate: 9 bars full height, rail pieces between them share their corners
for x in GX: ab(ME, x-.02, x+.02, -3.82, -3.78, .05, 3.02, "metal", "xXyYzZ"); ge += [x-.02, x+.02]
for x0, x1 in zip(ge[::2], ge[1::2]):
    for z0, z1 in ((.05, .12), (2.95, 3.02)): ab(ME, x0, x1, -3.82, -3.78, z0, z1, "metal", "xyYzZ")
up(ME, (-IX, -3.82, 3.02), (-4.25, -3.82, 3.02)); up(ME, (-IX, -3.82, .05), (-4.25, -3.82, .05))
LX = (IX+OX)/2                                                         # wall lamps: middle of each pier
for s in (-1, 1):
    c = s*LX; Y0, Y1 = -OY, -4.24
    for a, b in ((-.08, -.05), (.05, .08)): ab(ME, c+a, c+b, Y0, Y1, 1.85, 2.95, "slat", "xXyzZ")
    for a, b in ((-.05, -.015), (.015, .05)): ab(ME, c+a, c+b, Y0, Y1, 1.85, 1.89, "slat", "yzZ"); ab(ME, c+a, c+b, Y0, Y1, 2.91, 2.95, "slat", "yzZ")      # halves share corners with the divider
    ab(ME, c-.015, c+.015, Y0, Y1, 1.85, 2.95, "slat", "xXyzZ")
    up(ME, (c-.08, Y1, 1.85), (c-.08, -4.15, 1.85))
    for a, b in ((-.05, -.015), (.015, .05)): ab(LA, c+a, c+b, -4.32, PF, 1.89, 2.91, None, "xXy"); up(LA, (c+a, PF, 1.89), (c+a, -4.15, 1.89))
    ab(ME, *sorted((s*IX, s*4.09)), PF-.006, PF-.006, 0, ZO, "metal", "y"); up(ME, (s*4.09, PF-.006, ZO), (s*4.09, -4.15, ZO-.05))
ab(ME, -4.09, 4.09, -4.34, -4.34, ZO, 3.21, "metal", "y"); up(ME, (-4.09, -4.34, 3.21), (-4.09, -4.20, 3.21))
for a, b, c_, d in ((-4.48, 4.48, -4.34, -4.28), (-4.48, 4.48, 4.28, 4.34), (-4.48, -4.42, -4.28, 4.28), (4.42, 4.48, -4.28, 4.28)):
    ab(ME, a, b, c_, d, ZT, 4.28, "metal", "xXyYZ")
up(ME, (-4.42, -4.28, ZT), (-4.30, -4.20, 3.9))
SPOTS = [(x, y) for x in (-1.0, 2.1) for y in (-2.7, -.9, .9, 2.7)]
for x, y in SPOTS:
    ab(ME, x-.13, x+.13, y-.13, y+.13, 3.27, ZC, "metal", "xXyYz"); up(ME, (x-.13, y-.13, ZC))
    ab(LA, x-.10, x+.10, y-.10, y+.10, 3.25, 3.25, None, "z"); up(LA, (x-.10, y-.10, 3.25))

# ---- Glass: clear panes along the car side and across the front end
ab(GL, -2.336, -2.324, -2.40, IYB, .08, 3.22, None); ab(GL, -IX, -2.33, -2.406, -2.394, .08, 3.22, None)

# ---- Lamps: light lines (ceiling along both sides, glass room, back wall, under the shelves), all joined above the ceiling / inside walls
for x0 in (3.90, -2.22, -3.25):
    y0 = -2.30 if x0 < -3 else -4.0; ab(LA, x0, x0+.06, y0, 3.95, 3.28, 3.28, None, "z"); up(LA, (x0, y0, 3.28))
ab(LA, -2.25, 3.85, 4.01, IYB, 3.22, 3.27, None, "xXyzZ"); up(LA, (-2.25, IYB, 3.27), (-2.25, 4.19, 3.27))
for y0 in (-1.75, 2.55): ab(LA, -4.01, -3.98, y0, y0+.05, .40, 2.90, None, "XyYzZ"); up(LA, (-4.01, y0, .40), (-4.25, y0, .40))      # glass room: two upright lines on the wood wall, joined inside the wall
for z in (1.53, 2.13): ab(LA, 3.70, 3.995, -3.40, 3.40, z, z, None, "z"); up(LA, (3.995, -3.40, z), (4.20, -3.40, z))

# ---- the owner's rules
PARTS = {"Body": B, "Bench": BE, "Interior": IN, "Metal": ME, "Glass": GL, "Lamps": LA, "Details": DE}
allv = np.vstack([np.array([tuple(p) for p in F.v]) for F in PARTS.values()]); x, y, z = allv.T; e = 1e-5
assert z.min() > -e and z.max() <= 4.28+e and np.abs(x).max() <= 4.48+e and np.abs(y).max() <= 4.34+e, "outside the size"
assert not ((z > .03+e) & (z < 3.10-e) & (x > -2.10+e) & (x < 3.20-e) & (y > -4.34+e) & (y < 2.50-e)).any(), "something in the car's free space"
assert not ((np.abs(x) < IX-e) & (y < IYF-e) & (z > .03) & (z < ZO-e)).any(), "something in the opening"
tris = {n: sum(len(f)-2 for f in F.f) for n, F in PARTS.items()}; print("TRIS", tris, sum(tris.values()))
assert sum(tris.values()) <= 4500, "over 4,500 triangles: %s" % tris

finish_(**PARTS)
