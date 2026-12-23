# Shin_Office: plain dark fourteen-storey office block, Shinbaya downtown (SHINBAYA_BUILDINGS.md), started from Shin_NeonShops. Walls 16.80 (X) x 15.68 (Y),
# 53.20 tall, front -Y, pivot foot. Lobby 4.20, 13 floors of 3.50 to 49.70, a plain top band of 3.50; flat roof at 52.10 inside a parapet.
# Body (box, shared Shinbaya sheet from _Pipeline/shinbaya.py), Windows / Shops / Neon_A / Neon_B (neon): each one piece, joined by Hub slivers
# to the middle axis inside the building, at heights 5.0 and up so none crosses the open lobby (tops 3.80).
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "_Pipeline"), os.path.join(HERE, "..", "_ShinTowers")]
from lib import *
from shinbaya import cell, sheet
from tower import Hub, finish_
import kit; from kit import Faces
from math import ceil
kit.S = lambda s, a, b: cell(s, abs(a)*.24 % 1, .2+.6*b)               # kit bars (beam, rev caps) take their pattern from this sheet

XW, YW, H, SHOP, FL, ROOF, NF = 8.40, 7.84, 53.20, 4.20, 3.50, 52.10, 13
LIM = {"side": .12, "back": .40, "front": .30, "up": 3.0}
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
Q4 = ((0, 0), (1, 0), (1, 1), (0, 1))
class Glow(Hub): LEVELS, ROOF = (5.0,)+tuple(8.7+3.5*i for i in range(12))+(51.2,), ROOF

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
LX0, LX1, SX0, SX1 = -8.0, 2.4, 3.0, 8.0                               # lobby glass front (left two thirds), shutter (right third); tops 3.80
for x0, x1, z0, z1 in ((-XW, LX0, 0, 3.8), (LX1, SX0, 0, 3.8), (SX1, XW, 0, 3.8), (LX0, SX1, 3.8, SHOP), (-XW, XW, SHOP, H)): tiles(0, x0, x1, z0, z1)
for k in (1, 2, 3): tiles(k, -HW[k], HW[k], 0, H)
for k in range(4):                                                     # parapet: inner faces and caps; roof slab
    tiles(k, -(HW[k]-.2), HW[k]-.2, ROOF, H, D[k]-.2, True)
    B.add([pt(k, -(HW[k]-.2), H, D[k]-.2), pt(k, HW[k]-.2, H, D[k]-.2), pt(k, HW[k], H, D[k]), pt(k, -HW[k], H, D[k])], [cell("stone", a, .1*b) for a, b in Q4], Z)
B.add([(-XW+.2, -YW+.2, ROOF), (XW-.2, -YW+.2, ROOF), (XW-.2, YW-.2, ROOF), (-XW+.2, YW-.2, ROOF)], [cell("roof", *a) for a in Q4], Z)

# ---- front, left and right, floors 2-14: two flat window bands a floor (glass cell, frames and panes in the texture), 1.9 high;
# no band behind the small sign (front, floor 2, left); about a third lit over the full length, never two lit on top of each other, with 5 thin dark bars so they read as 6 panes
BX = {0: ((-7.8, -.6), (.6, 7.8)), 1: ((-7.2, -.6), (.6, 7.2)), 3: ((-7.2, -.6), (.6, 7.2))}
LIT = {0: ({1, 4, 8, 11}, {0, 3, 6, 10, 12}), 1: ({2, 5, 9, 12}, {0, 3, 7, 10, 12}), 3: ({0, 4, 7, 11}, {2, 5, 7, 9, 12})}
assert all(f+1 not in s for c in LIT.values() for s in c for f in s), "two lit bands on top of each other"
for k, cols in BX.items():
    for f in range(NF):
        z0 = SHOP+f*FL+.8; z1 = z0+1.9
        for c, (x0, x1) in enumerate(cols):
            if (k, f, c) == (0, 0, 0): continue                             # plain wall behind the small sign
            if f in LIT[k][c]:
                glow(L, k, x0, x1, z0, z1, D[k]+FR-.004)              # glow under the bars, so the bars stay under 1 cm off the wall
                for i in range(1, 6): xb = x0+(x1-x0)*i/6; quad(B, k, xb-.03, xb+.03, z0, z1, D[k]+FR, "dark", (.1, .1, .3, .3))
            else:
                u0 = .07*((3*f+5*c+k) % 9); v0 = ((f+2*c) % 5*FL+1.2)/17.5
                quad(B, k, x0, x1, z0, z1, D[k]+FR, "glass", (u0, v0, u0+(x1-x0)/17.52, v0+1.9/17.5))

# ---- slim ribs, 0.35 wide and 0.10 deep, from the lobby to under the roof line: one round each corner, one in the middle of front, left and right
for k in (0, 2):
    for x0, x1, fc in ((XW-.35, XW+.1, "flrbt"), (-XW-.1, -XW+.35, "flrbt")): box(B, k, x0, x1, SHOP, H-.25, D[k]-.35, D[k]+.1, "dark", fc)
for k in (0, 1, 3): box(B, k, -.175, .175, SHOP, H-.25, D[k], D[k]+.1, "dark", "flrbt")

# ---- neon line, 0.10 thick, Neon_A round the roof edge on all four sides (front and back ones run over the corners)
for k in range(4):
    e = HW[k]+(.1 if k % 2 == 0 else 0)
    box(A, k, -e, e, H-.2, H-.1, D[k], D[k]+.1, None, "fbtlr" if k % 2 == 0 else "fbt"); A.hub(pt(k, -e, H-.2, D[k]+.1), pt(k, -e, H-.2, D[k]+.1)+Z*.006)

# ---- lobby: warm glass front 1.0 m deep with dark frames, double glass door in the middle, dim glow on the whole back wall, reception desk;
# wide grey shutter on the right third; dark canopy, full width, with a small square Neon_B sign above the lobby's middle
def recess(x0, x1, di):
    """the dark sides, ceiling and floor of an opening from the wall in to depth di"""
    for q, n in ((((x0, -di, .02), (x0, -YW, .02), (x0, -YW, 3.8), (x0, -di, 3.8)), X), (((x1, -di, .02), (x1, -YW, .02), (x1, -YW, 3.8), (x1, -di, 3.8)), -X),
                 (((x0, -di, 3.8), (x1, -di, 3.8), (x1, -YW, 3.8), (x0, -YW, 3.8)), -Z), (((x0, -di, .02), (x1, -di, .02), (x1, -YW, .02), (x0, -YW, .02)), Z)):
        B.add(q, [cell("dark", .5, .5)]*4, n)
DI = YW-1.0; xm = (LX0+LX1)/2                                          # door centre -2.8
recess(LX0, LX1, DI); glow(SH, 0, LX0, LX1, .02, 3.8, DI)
for p0, p1 in ((LX0, LX0+.1), (-5.94, -5.86), (xm-1.14, xm-1.06), (xm-.04, xm+.04), (xm+1.06, xm+1.14), (.31, .39), (LX1-.1, LX1)): box(B, 0, p0, p1, .02, 3.8, YW-.06, YW+.02, "dark", "flr")
for z0, z1, fc in ((.02, .12, "ft"), (2.7, 2.78, "fbt"), (3.7, 3.8, "fb")): box(B, 0, LX0+.1, LX1-.1, z0, z1, YW-.06, YW+.02, "dark", fc)
box(B, 0, -.9, 1.5, .02, 1.05, DI+.25, DI+.7, "dark", "flrt")         # reception desk
quad(B, 0, SX0, SX1, .02, 3.8, YW, "shutter")
box(B, 0, -XW, XW, 3.8, 4.1, YW, YW+.29, "dark", "fbtlr")
s0, s1, h0, h1, d1 = xm-.75, xm+.75, 4.4, 5.9, YW+.28
for c in "flr": box(C, 0, s0, s1, h0, h1, YW, d1, None, c)
C.hub(pt(0, s0, h0, YW), pt(0, s0, h0, YW)+Z*.006); box(B, 0, s0, s1, h0, h1, YW, d1, "dark", "bt")
P_ = [pt(0, xm+x, (h0+h1)/2+z, d1+.005) for x, z in ((-.5, -.42), (.5, -.42), (0, .5))]; u = [cell("dark", .5, .5)]
B.add(P_, u*3, -Y); B.add([P_[0], P_[0]+Z*.006, pt(0, xm, h0, (YW+d1)/2)], u*3, X)      # dark triangle, hidden sliver to the sign's underside

# ---- back: two columns of small windows (4 lit), four long pipes, a metal door, two vents
def window(k, x, z0, w, h, lit):
    quad(B, k, x-w/2-.08, x+w/2+.08, z0-.08, z0+h+.08, D[k]+FR, "dark", (.1, .1, .3, .3))
    if lit: glow(L, k, x-w/2, x+w/2, z0, z0+h, D[k]+FR+.004)
    else: quad(B, k, x-w/2, x+w/2, z0, z0+h, D[k]+FR+.004, "glass", GLASS)
for f in range(NF):
    zf = SHOP+f*FL; window(2, -2.6, zf+1.1, .9, 1.2, f in (2, 8)); window(2, 2.6, zf+1.1, .9, 1.2, f in (5, 11))
for x in (-7.2, -6.7, 6.7, 7.2): B.beam(pt(2, x, .1, YW+.06), pt(2, x, H-.3, YW+.06), (.12, .12), strip="metal", caps="1")
quad(B, 2, 4.0, 5.1, .02, 2.3, YW+FR, "door")
for x in (-4.6, -1.0): quad(B, 2, x-.3, x+.3, 2.5, 3.1, YW+FR, "vent")

# ---- roof: machine room 6 x 4 x 2.4 with a door, two large AC blocks (fan cell on top, louvre on the sides), railing with posts about every 4 m
box(B, 0, 1.5, 7.5, ROOF, ROOF+2.4, -7.3, -3.3, "metal", "flrtk")
quad(B, 0, 3.0, 4.0, ROOF, ROOF+2.0, -3.3+FR, "door")
for x0 in (-7.0, -4.5):
    box(B, 0, x0, x0+2.2, ROOF, ROOF+1.4, -1.0, 1.2, "louvre", "flrk", front="louvre")
    B.add([pt(0, x0, ROOF+1.4, 1.2), pt(0, x0+2.2, ROOF+1.4, 1.2), pt(0, x0+2.2, ROOF+1.4, -1.0), pt(0, x0, ROOF+1.4, -1.0)], [cell("fan", a, b) for a, b in Q4], Z)
for k in range(4):
    e = HW[k]-.1; B.beam(pt(k, -e, H+1.0, D[k]-.1), pt(k, e, H+1.0, D[k]-.1), (.05, .05), strip="metal", caps="")
    n = ceil(2*e/4.0)
    for j in range(n): x = -e+2*e*j/n; B.beam(pt(k, x, H, D[k]-.1), pt(k, x, H+1.03, D[k]-.1), (.05, .05), strip="metal", caps="")

for F in (L, SH, A, C): F.chain()
v = np.array([p for F in (B, L, SH, A, C) for p in F.v]); e = 1e-4; foot = v[v[:, 2] < .01]      # the owner's limits (box collider, neighbours 0.33 m away)
assert v[:, 2].min() > -e and np.allclose([foot[:, 0].min(), foot[:, 0].max(), foot[:, 1].min(), foot[:, 1].max()], [-XW, XW, -YW, YW], atol=e), "only the walls on the ground"
assert np.abs(v[:, 0]).max() <= XW+LIM["side"]+e and v[:, 1].max() <= YW+LIM["back"]+e and -v[:, 1].min() <= YW+LIM["front"]+e and v[:, 2].max() <= H+LIM["up"]+e, "past the walls"
finish_(Body=B, Windows=L, Shops=SH, Neon_A=A, Neon_B=C)
