# Shin_Hotel: calm dark eleven-storey city hotel, Shinbaya downtown (SHINBAYA_BUILDINGS.md), started from Shin_NeonShops. Walls 12.88 x 12.88,
# 42.00 tall, front -Y, pivot foot. Lobby 4.20, 10 floors of 3.50 to 39.20, a plain top band of 2.80; flat roof at 40.90 inside a parapet.
# Body (box, shared Shinbaya sheet from _Pipeline/shinbaya.py), Windows / Shops / Neon_A / Neon_B (neon): each one piece, joined by Hub slivers
# to the middle axis inside the building, at heights 5.0 and up so none crosses the open lobby (tops 3.80).
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "_Pipeline"), os.path.join(HERE, "..", "_ShinTowers")]
from lib import *
from shinbaya import cell, sheet
from tower import Hub, finish_
import kit; from kit import Faces
from math import ceil, hypot
kit.S = lambda s, a, b: cell(s, abs(a)*.24 % 1, .2+.6*b)               # kit bars (beam, rev caps) take their pattern from this sheet

XW, YW, H, SHOP, FL, ROOF, NF = 6.44, 6.44, 42.00, 4.20, 3.50, 40.90, 10
LIM = {"side": .12, "back": .40, "front": .30, "up": 3.0}
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
Q4 = ((0, 0), (1, 0), (1, 1), (0, 1))
class Glow(Hub): LEVELS, ROOF = (5.0, 8.7, 12.2, 15.7, 19.2, 22.7, 26.2, 29.7, 33.2, 36.7, 40.0), ROOF

sheet()
B, L, SH, A, C = Faces(), Glow(), Glow(), Glow(), Glow()               # Body, Windows, Shops, Neon_A, Neon_B
side = [(Matrix.Rotation(k*pi/2, 3, 'Z')@-Y, Matrix.Rotation(k*pi/2, 3, 'Z')@X) for k in range(4)]      # outward, right seen from outside: 0 front, 1 right, 2 back, 3 left
HW, D = (XW, YW, XW, YW), (YW, XW, YW, XW)                             # half width and distance from the axis of each side
pt = lambda k, x, z, d: side[k][0]*d+side[k][1]*x+Z*z
GLASS = (3.1/12, (7+1.2)/17.5, 3.9/12, (7+3.2)/17.5)                   # one dark pane of the "glass" cell
FR = .008                                                              # flat window frames: under 1 cm off the wall, so no side faces are needed

def quad(F, k, x0, x1, z0, z1, d, name=None, uv=(0, 0, 1, 1), inward=False):
    q = [pt(k, x0, z0, d), pt(k, x1, z0, d), pt(k, x1, z1, d), pt(k, x0, z1, d)]
    F.add(q, [cell(name, uv[0]+(uv[2]-uv[0])*a, uv[1]+(uv[3]-uv[1])*b) for a, b in Q4] if name else Q4, -side[k][0] if inward else side[k][0]); return q
def glow(F, k, x0, x1, z0, z1, d): q = quad(F, k, x0, x1, z0, z1, d); F.hub(q[0], q[0]+Z*.006); return q
def box(F, k, x0, x1, z0, z1, d0, d1, name="dark", faces="flrbt", front=None):
    """box on side k between depths d0 (wall) and d1 (out); faces: f front, k back, l r b t; small pieces take a corner of the cell"""
    n, r = side[k]; p = lambda a, b, c: pt(k, (x0, x1)[a], (z0, z1)[b], (d0, d1)[c])
    for c, q, m in (("f", (p(0, 0, 1), p(1, 0, 1), p(1, 1, 1), p(0, 1, 1)), n), ("k", (p(0, 0, 0), p(1, 0, 0), p(1, 1, 0), p(0, 1, 0)), -n), ("l", (p(0, 0, 0), p(0, 0, 1), p(0, 1, 1), p(0, 1, 0)), -r),
                    ("r", (p(1, 0, 0), p(1, 0, 1), p(1, 1, 1), p(1, 1, 0)), r), ("b", (p(0, 0, 0), p(1, 0, 0), p(1, 0, 1), p(0, 0, 1)), -Z), ("t", (p(0, 1, 0), p(1, 1, 0), p(1, 1, 1), p(0, 1, 1)), Z)):
        if c not in faces: continue
        nm = front if c == "f" and front else name; F.add(q, Q4 if nm is None else [cell(nm, a, b) for a, b in Q4] if nm == front and front else [cell(nm, .1+.2*a, .1+.2*b) for a, b in Q4], m)
    return F

# ---- walls: ground floor in the "tile" cell (one floor, 3.50 x 3.55 m, joint along its top); upper floors in the "stone" cell's big panels
# (8.76 x 8.40 m), bands of 8.40; columns no wider than the cell, so nothing is stretched
BANDS = [(0, .7, lambda z: .2+z/FL, "tile"), (.7, SHOP, lambda z: 1-(SHOP-z)/FL, "tile")]+[(z0, min(z0+8.4, H), lambda z, z0=z0: (z-z0)/8.4, "stone") for z0 in np.arange(SHOP, H, 8.4)]
CW = {"tile": 3.55, "stone": 8.76}
def tiles(k, x0, x1, z0, z1, d=None, inward=False):
    d = D[k] if d is None else d
    for b0, b1, vf, nm in BANDS:
        e = np.linspace(-HW[k], HW[k], ceil(2*HW[k]/CW[nm])+1)
        for c0, c1 in zip(e, e[1:]):
            a0, a1, h0, h1 = max(x0, c0), min(x1, c1), max(z0, b0), min(z1, b1)
            if a1-a0 > 1e-6 and h1-h0 > 1e-6:
                q = [pt(k, a0, h0, d), pt(k, a1, h0, d), pt(k, a1, h1, d), pt(k, a0, h1, d)]
                B.add(q, [cell(nm, (x-c0)/CW[nm], vf(z)) for x, z in ((a0, h0), (a1, h0), (a1, h1), (a0, h1))], -side[k][0] if inward else side[k][0])
OPEN = ((-5.6, -1.6), (-1.1, 1.1), (1.6, 5.6))                         # lobby: wide window, double glass door, wide window; tops 3.80
for x0, x1, z0, z1 in ((-XW, -5.6, 0, 3.8), (-1.6, -1.1, 0, 3.8), (1.1, 1.6, 0, 3.8), (5.6, XW, 0, 3.8), (-5.6, 5.6, 3.8, SHOP), (-XW, XW, SHOP, H)): tiles(0, x0, x1, z0, z1)
for k in (1, 2, 3): tiles(k, -HW[k], HW[k], 0, H)
for k in range(4):                                                     # parapet: inner faces and caps; roof slab
    tiles(k, -(HW[k]-.2), HW[k]-.2, ROOF, H, D[k]-.2, True)
    B.add([pt(k, -(HW[k]-.2), H, D[k]-.2), pt(k, HW[k]-.2, H, D[k]-.2), pt(k, HW[k], H, D[k]), pt(k, -HW[k], H, D[k])], [cell("stone", a, .1*b) for a, b in Q4], Z)
B.add([(-XW+.2, -YW+.2, ROOF), (XW-.2, -YW+.2, ROOF), (XW-.2, YW-.2, ROOF), (-XW+.2, YW-.2, ROOF)], [cell("roof", *a) for a in Q4], Z)

def symbol(cx, cz, dd, q_, pts_list):
    """dark flat shapes at depth dd, each with a hidden sliver to the Body point q_ so Body stays one piece"""
    u = [cell("dark", .5, .5)]
    for pts in pts_list:
        P_ = [pt(0, cx+x, cz+z, dd) for x, z in pts]; B.add(P_, u*len(P_), -Y); B.add([P_[0], P_[0]+Z*.006, q_], u*3, X)
ring = lambda r, n=12, x=0, z=0: [(x+r*cos(2*pi*j/n), z+r*sin(2*pi*j/n)) for j in range(n)]

# ---- front, right edge: tall upright sign, dark board 1.7 wide x 0.12 deep from z 14 to 36, five glowing panels 1.5 x 3.9, 0.28 deep in all,
# from the top Neon_A, Neon_B, ...; dark symbols about 1.4 wide
STAR = [((.75 if j % 2 == 0 else .3125)*cos(pi/2+pi*j/5), (.75 if j % 2 == 0 else .3125)*sin(pi/2+pi*j/5)) for j in range(10)]
SHAPES = {"circle": [ring(.6875)], "triangle": [[(-.6875, -.6), (.6875, -.6), (0, .725)]], "diamond": [[(0, -.775), (.625, 0), (0, .775), (-.625, 0)]],
          "square": [[(-.625, -.625), (.625, -.625), (.625, .625), (-.625, .625)]], "star": [STAR]}
SYMS = ("circle", "triangle", "diamond", "square", "star")              # from the top
b0, b1, bd = XW-1.8, XW-.1, YW+.12
box(B, 0, b0, b1, 14.0, 36.0, YW, bd, "dark", "flrbt")
gap = .35; m = (22.0-5*3.9-4*gap)/2
for i in range(5):                                                     # i = 0 at the top
    F = A if i % 2 == 0 else C; s0, s1, d1 = b0+.1, b1-.1, YW+.28; h1 = 36.0-m-i*(3.9+gap); h0 = h1-3.9
    for c in "flr": box(F, 0, s0, s1, h0, h1, bd, d1, None, c)
    F.hub(pt(0, s0, h0, bd), pt(0, s0, h0, bd)+Z*.006); box(B, 0, s0, s1, h0, h1, bd, d1, "dark", "bt")
    symbol((s0+s1)/2, (h0+h1)/2, d1+.005, pt(0, (s0+s1)/2, h0, (bd+d1)/2), SHAPES[SYMS[i]])

# ---- front floors 2-11: three windows a floor in straight columns, 1.7 / 2.3 / 1.7 wide, 1.6 high, dark frame, one centre bar; 10 of 30 lit
COLS = ((-4.75, -3.05), (-2.05, .25), (1.25, 2.95))
LIT = ((1,), (0, 2), (), (1,), (0,), (2,), (0, 1), (), (2,), (1,))
for f in range(NF):
    z0 = SHOP+f*FL+1.0; z1 = z0+1.6
    for i, (x0, x1) in enumerate(COLS):
        quad(B, 0, x0-.08, x1+.08, z0-.08, z1+.08, YW+FR, "dark", (.1, .1, .3, .3))
        if i in LIT[f]: glow(L, 0, x0, x1, z0, z1, YW+FR+.004)
        else: quad(B, 0, x0, x1, z0, z1, YW+FR+.004, "glass", GLASS)
        if i in LIT[f]: xc = (x0+x1)/2; quad(B, 0, xc-.03, xc+.03, z0, z1, YW+FR+.006, "dark", (.1, .1, .3, .3))

# ---- neon line, 0.10 thick, Neon_A round the roof edge on all four sides (front and back ones run over the corners)
for k in range(4):
    e = HW[k]+(.1 if k % 2 == 0 else 0)
    box(A, k, -e, e, 41.85, 41.95, D[k], D[k]+.1, None, "fbtlr" if k % 2 == 0 else "fbt"); A.hub(pt(k, -e, 41.85, D[k]+.1), pt(k, -e, 41.85, D[k]+.1)+Z*.006)

# ---- lobby: three openings 1.0 m deep with dark frames, dim glow on the whole back wall, reception desk and two potted plants; canopy above
def recess(x0, x1, di):
    """the dark sides, ceiling and floor of an opening from the wall in to depth di"""
    for q, n in ((((x0, -di, .02), (x0, -YW, .02), (x0, -YW, 3.8), (x0, -di, 3.8)), X), (((x1, -di, .02), (x1, -YW, .02), (x1, -YW, 3.8), (x1, -di, 3.8)), -X),
                 (((x0, -di, 3.8), (x1, -di, 3.8), (x1, -YW, 3.8), (x0, -YW, 3.8)), -Z), (((x0, -di, .02), (x1, -di, .02), (x1, -YW, .02), (x0, -YW, .02)), Z)):
        B.add(q, [cell("dark", .5, .5)]*4, n)
DI = YW-1.0
for j, (x0, x1) in enumerate(OPEN):
    recess(x0, x1, DI); glow(SH, 0, x0, x1, .02, 3.8, DI)
    door = j == 1; xm = (x0+x1)/2
    for p0, p1 in ((x0, x0+.1), (xm-.04, xm+.04), (x1-.1, x1)): box(B, 0, p0, p1, .02, 3.8, YW-.06, YW+.02, "dark", "flr")
    for z0, z1, fc in (((.02, .1, "ft"), (2.7, 2.78, "fbt"), (3.7, 3.8, "fb")) if door else ((.02, .45, "ft"), (3.0, 3.08, "fbt"), (3.7, 3.8, "fb"))):
        box(B, 0, x0+.1, x1-.1, z0, z1, YW-.06, YW+.02, "dark", fc)
box(B, 0, -4.4, -2.2, .02, 1.05, DI+.25, DI+.7, "dark", "flrt")       # reception desk
for x in (-5.1, 5.1):                                                  # square pots and simple dark plants
    c_ = (x, -(DI+.45))
    B.rev([(.18, .02), (.24, .5)], 4, c_, uv=lambda a, z: cell("metal", a, z))
    B.rev([(.24, .5), (.38, 1.0), (.02, 1.5)], 4, c_, uv=lambda a, z: cell("dark", .5, .5))
box(B, 0, -XW, XW, 3.8, 4.1, YW, YW+.29, "dark", "fbtlr")              # canopy with one thin Neon_B line
glow(C, 0, -XW+.05, XW-.05, 3.91, 3.99, YW+.295)

# ---- sides and back: one small window a floor (3 lit each side); back windows (3 lit), one pipe, long zigzag fire stair (second pipe and dark-window bars cut for triangles)
def window(k, x, z0, w, h, lit):
    quad(B, k, x-w/2-.08, x+w/2+.08, z0-.08, z0+h+.08, D[k]+FR, "dark", (.1, .1, .3, .3))
    if lit: glow(L, k, x-w/2, x+w/2, z0, z0+h, D[k]+FR+.004)
    else: quad(B, k, x-w/2, x+w/2, z0, z0+h, D[k]+FR+.004, "glass", GLASS)
for f in range(NF):
    zf = SHOP+f*FL; window(1, 0, zf+1.1, 1.0, 1.3, f in (1, 4, 8)); window(3, 0, zf+1.1, 1.0, 1.3, f in (2, 6, 9))
    window(2, -1.5, zf+1.2, .9, 1.2, f in (0, 3, 7))
for x in (-6.1,): B.beam(pt(2, x, .1, YW+.06), pt(2, x, H-.1, YW+.06), (.12, .12), strip="metal", caps="1")
zs = [SHOP+i*FL for i in range(NF+1)]
DZ, m1 = .25*hypot(3.1, FL)/3.1, [cell("metal", .3, .5)]*4             # flights: solid slanted boards 0.35 deep, 0.25 thick (DZ: that thickness measured upright)
for i, z in enumerate(zs):                                             # thin landings at alternate ends; the flights meet at the landing's edge, so the zigzag is one line
    x0, x1 = (1.0, 1.8) if i % 2 == 0 else (4.9, 5.7); box(B, 2, x0, x1, z-.08, z, YW, YW+.38, "metal", "fbt")
    a, b, o = (1.8, 4.9, -1) if i % 2 == 0 else (4.9, 1.8, 1); w0, w1 = YW, YW+.35
    B.add([pt(2, a, z-DZ, w0), pt(2, a, z-DZ, w1), pt(2, a, z, w1), pt(2, a, z, w0)], m1, side[2][1]*o)      # the end below the landing
    if i < NF:
        n = side[2][1]*(-FL*(b-a)/3.1)+Z*3.1                           # square to the flight, upwards
        B.add([pt(2, a, z-DZ, w1), pt(2, b, z+FL-DZ, w1), pt(2, b, z+FL, w1), pt(2, a, z, w1)], m1, side[2][0])
        for h, o in ((0, 1), (-DZ, -1)): B.add([pt(2, a, z+h, w0), pt(2, b, z+FL+h, w0), pt(2, b, z+FL+h, w1), pt(2, a, z+h, w1)], m1, n*o)

# ---- roof: water tank on short legs (top in the roof cell), 2 AC boxes with fans, small dark stair house, railing with posts about every 3 m
tx, ty = 2.5, 2.5
for a in (pi/4, 3*pi/4, 5*pi/4, 7*pi/4): B.beam((tx+.6*cos(a), ty+.6*sin(a), ROOF), (tx+.6*cos(a), ty+.6*sin(a), H+.25), (.12, .12), strip="metal", caps="")
B.rev([(.9, H+.2), (.9, H+1.8)], 8, (tx, ty), "metal", cap0=True, uv=lambda a, z: cell("metal", a, (z-H-.2)/1.6))
B.rev([(.9, H+1.8), (.05, H+2.3)], 8, (tx, ty), uv=lambda a, z: cell("roof", a, (z-H-1.8)/.5))
for x0 in (2.2, 3.4): box(B, 0, x0, x0+.9, ROOF, ROOF+.65, 5.3, 5.65, "metal", "flrtk", front="fan")
box(B, 0, -4.6, -2.8, ROOF, ROOF+2.3, -1.0, 1.0, "dark", "flrtk")
for k in range(4):
    e = HW[k]-.1; B.beam(pt(k, -e, H+1.0, D[k]-.1), pt(k, e, H+1.0, D[k]-.1), (.05, .05), strip="metal", caps="")
    n = ceil(2*e/3.0)
    for j in range(n): x = -e+2*e*j/n; B.beam(pt(k, x, H, D[k]-.1), pt(k, x, H+1.03, D[k]-.1), (.05, .05), strip="metal", caps="")

for F in (L, SH, A, C): F.chain()
v = np.array([p for F in (B, L, SH, A, C) for p in F.v]); e = 1e-4; foot = v[v[:, 2] < .01]      # the owner's limits (box collider, neighbours 0.33 m away)
assert v[:, 2].min() > -e and np.allclose([foot[:, 0].min(), foot[:, 0].max(), foot[:, 1].min(), foot[:, 1].max()], [-XW, XW, -YW, YW], atol=e), "only the walls on the ground"
assert np.abs(v[:, 0]).max() <= XW+LIM["side"]+e and v[:, 1].max() <= YW+LIM["back"]+e and -v[:, 1].min() <= YW+LIM["front"]+e and v[:, 2].max() <= H+LIM["up"]+e, "past the walls"
finish_(Body=B, Windows=L, Shops=SH, Neon_A=A, Neon_B=C)
