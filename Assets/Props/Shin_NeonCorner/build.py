# Shin_NeonCorner: square nine-storey corner building, Shinbaya downtown (SHINBAYA_BUILDINGS.md), started from Shin_NeonShops. Walls 12.32 x 12.32,
# 35.00 tall, front -Y, pivot foot. Shop floor 4.20, 8 floors of 3.50 to 32.20, a plain top band of 2.80; flat roof at 33.90 inside a parapet.
# The front (-Y) and the right side (+X) face streets; the street corner is x 6.16, y -6.16. Side coordinates: on the front x runs to the corner,
# on the right side x runs away from it (the corner is at x -6.16 there).
# Body (box, shared Shinbaya sheet from _Pipeline/shinbaya.py), Windows / Shops / Neon_A / Neon_B (neon): each one piece, joined by Hub slivers
# to the middle axis inside the building, at heights 5.0 and up so none crosses the open shop (top 3.80).
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "_Pipeline"), os.path.join(HERE, "..", "_ShinTowers")]
from lib import *
from shinbaya import cell, sheet
from tower import Hub, finish_
import kit; from kit import Faces
from math import ceil
kit.S = lambda s, a, b: cell(s, abs(a)*.24 % 1, .2+.6*b)               # kit bars (beam, rev caps) take their pattern from this sheet

XW, YW, H, SHOP, FL, ROOF = 6.16, 6.16, 35.00, 4.20, 3.50, 33.90
LIM = {"side": .12, "back": .40, "front": .30, "up": 3.0}
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
Q4 = ((0, 0), (1, 0), (1, 1), (0, 1))
class Glow(Hub): LEVELS, ROOF = (5.0, 8.7, 12.2, 15.7, 19.2, 22.7, 26.2, 29.7, 33.0), ROOF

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
def glow(F, k, x0, x1, z0, z1, d, at=0): q = quad(F, k, x0, x1, z0, z1, d); F.hub(q[at], q[at]+Z*.006); return q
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
BANDS = [(0, .7, lambda z: .2+z/FL, "tile"), (.7, SHOP, lambda z: 1-(SHOP-z)/FL, "tile")]+[(z0, min(z0+8.4, H), lambda z, z0=z0: (z-z0)/8.4, "stone") for z0 in (SHOP, SHOP+8.4, SHOP+16.8, SHOP+25.2)]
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
# the shop takes x -0.34..6.16 of the front and -6.16..0.34 of the right side; one shutter on the rest of each
for x0, x1, z0, z1 in ((-XW, -5.86, 0, SHOP), (-.64, -.34, 0, SHOP), (-5.86, -.64, 3.8, SHOP), (-.34, XW, 3.8, SHOP), (-XW, XW, SHOP, H)): tiles(0, x0, x1, z0, z1)
for x0, x1, z0, z1 in ((.34, .64, 0, SHOP), (5.86, YW, 0, SHOP), (-YW, .34, 3.8, SHOP), (.64, 5.86, 3.8, SHOP), (-YW, YW, SHOP, H)): tiles(1, x0, x1, z0, z1)
for k in (2, 3): tiles(k, -HW[k], HW[k], 0, H)
for k in range(4):                                                     # parapet: inner faces and caps; roof slab
    tiles(k, -(HW[k]-.2), HW[k]-.2, ROOF, H, D[k]-.2, True)
    B.add([pt(k, -(HW[k]-.2), H, D[k]-.2), pt(k, HW[k]-.2, H, D[k]-.2), pt(k, HW[k], H, D[k]), pt(k, -HW[k], H, D[k])], [cell("stone", a, .1*b) for a, b in Q4], Z)
B.add([(-XW+.2, -YW+.2, ROOF), (XW-.2, -YW+.2, ROOF), (XW-.2, YW-.2, ROOF), (-XW+.2, YW-.2, ROOF)], [cell("roof", *a) for a in Q4], Z)

def symbol(k, cx, cz, dd, q_, pts_list):
    """dark flat shapes on side k at depth dd, each with a hidden sliver to the Body point q_ so Body stays one piece"""
    u = [cell("dark", .5, .5)]
    for pts in pts_list:
        P_ = [pt(k, cx+x, cz+z, dd) for x, z in pts]; B.add(P_, u*len(P_), side[k][0]); B.add([P_[0], P_[0]+Z*.006, q_], u*3, side[k][1])
ring = lambda r, n=12, x=0, z=0: [(x+r*cos(2*pi*j/n), z+r*sin(2*pi*j/n)) for j in range(n)]

# ---- signs, 1.9 x 1.9, seven a stack from z 5.6 to 34.0, from the top Neon_A, Neon_B, ...; symbols about 70 % of a sign
# front: far left edge, 0.28 deep; right side: next to the street corner, 0.10 deep (the side limit is 0.12)
SHAPES = {"circle": [ring(.65)], "triangle": [[(-.65, -.55), (.65, -.55), (0, .65)]], "diamond": [[(0, -.67), (.6, 0), (0, .67), (-.6, 0)]], "square": [[(-.6, -.6), (.6, -.6), (.6, .6), (-.6, .6)]]}
SYMS = ("circle", "triangle", "diamond", "square", "circle", "triangle", "diamond")      # from the top
gap = (28.4-7*1.9)/6
for k, s0, depth in ((0, -6.0, .28), (1, -6.0, .10)):
    s1, d1 = s0+1.9, D[k]+depth
    for i in range(7):                                                 # i = 0 at the top
        F = A if i % 2 == 0 else C; h1 = 34.0-i*(1.9+gap); h0 = h1-1.9
        for c in "flr": box(F, k, s0, s1, h0, h1, D[k], d1, None, c)
        F.hub(pt(k, s1, h0, D[k]), pt(k, s1, h0, D[k])+Z*.006); box(B, k, s0, s1, h0, h1, D[k], d1, "dark", "bt")
        symbol(k, (s0+s1)/2, (h0+h1)/2, d1+.005, pt(k, (s0+s1)/2, h0, (D[k]+d1)/2), SHAPES[SYMS[i]])

# ---- window bands on floors 2-9, 1.9 high, 6 panes in 7.4 m right of / behind the signs; 2 or 3 lit (neighbours joined), one floor dark
LIT = {0: ((0, 1, 4), (2, 3, 5), (1, 4), (0, 2, 3), (), (3, 4, 5), (0, 5), (1, 2, 4)),
       1: ((2, 5), (0, 1, 3), (4, 5), (), (1, 2, 5), (0, 3), (2, 3, 4), (0, 4, 5))}
for k in (0, 1):
    for f in range(8):
        zf = SHOP+f*FL; x0, z0, z1 = -3.6, zf+.9, zf+2.8; pw = (7.4-.16)/6; pane = lambda i: (x0+.08+i*pw+.03, x0+.08+(i+1)*pw-.03)
        quad(B, k, x0, x0+7.4, z0, z1, D[k]+FR, "dark", (.1, .1, .3, .3)); lit = LIT[k][f]; i = 0
        while i < 6:
            if i in lit:
                j = i
                while j+1 in lit: j += 1
                glow(L, k, pane(i)[0], pane(j)[1], z0+.08, z1-.08, D[k]+FR+.004); i = j+1
            else: quad(B, k, *pane(i), z0+.08, z1-.08, D[k]+FR+.004, "glass", GLASS); i += 1
        for i in range(1, 6): xb = x0+.08+i*pw; quad(B, k, xb-.03, xb+.03, z0+.08, z1-.08, D[k]+FR+.006, "dark", (.1, .1, .3, .3))   # thin bar between panes, over joined glow too

# ---- neon: one square bar on the street corner, 0.12 thick, Neon_B below and Neon_A above; Neon_A lines along the roof edge, front and right
ZM = (4.4+34.85)/2
box(C, 0, XW-.06, XW+.06, 4.4, ZM, YW-.06, YW+.06, None, "frb"); C.hub(pt(0, XW-.06, 4.4, YW+.06), pt(0, XW-.06, 4.4, YW+.06)+Z*.006)
box(A, 0, XW-.06, XW+.06, ZM, 34.85, YW-.06, YW+.06, None, "fr"); A.hub(pt(0, XW-.06, ZM, YW+.06), pt(0, XW-.06, ZM, YW+.06)+Z*.006)
box(A, 0, -XW, XW, 34.85, 34.95, YW, YW+.1, None, "fbt"); A.hub(pt(0, -XW, 34.85, YW+.1), pt(0, -XW, 34.85, YW+.1)+Z*.006)
box(A, 1, -YW, YW, 34.85, 34.95, XW, XW+.1, None, "fbt"); A.hub(pt(1, YW, 34.85, XW+.1), pt(1, YW, 34.85, XW+.1)+Z*.006)

# ---- ground floor: dark ledge round both street sides with a thin line (Neon_A front, Neon_B right side); shop round the corner
box(B, 0, -XW, XW+.1, 3.8, 4.15, YW, YW+.25, "dark", "fbtl"); glow(A, 0, -XW+.05, XW+.1, 3.93, 4.02, YW+.255)
box(B, 1, -YW-.25, YW, 3.8, 4.15, XW, XW+.1, "dark", "fbtr"); glow(C, 1, -YW-.25, YW-.05, 3.93, 4.02, XW+.105, at=1)
DI = 1.2                                                               # shop: 1.2 m deep behind both street sides, open at the corner
IF, IR = YW-DI, XW-DI                                                  # inner walls: front part at y = -IF, right part at x = IR
for k, a0, a1, cut in ((0, -.34, IR, .16), (1, -IF, .34, -.16)):       # inner wall (seen from the street): shelves on 4.8 m, dim glow above and between
    s0, s1 = (cut, a1) if k == 0 else (a0, cut); d = D[k]-DI
    quad(B, k, s0, s1, .02, 1.53, d, "inside", (0, 0, 1, .63)); quad(B, k, *((a0, cut) if k == 0 else (cut, a1)), .02, 1.53, d, "inside", (1-.5/4.8, 0, 1, .63) if k == 0 else (0, 0, .5/4.8, .63))   # shelves on to the outer end, cell unstretched
    for x in (s0+1.6, s0+3.2): glow(SH, k, x-.065, x+.065, .3, 1.5, d+.01)
    glow(SH, k, a0, a1, 1.53, 3.78, d+.005)
u = [cell("dark", .5, .5)]*4
for z, n in ((3.8, -Z), (.02, Z)):                                     # ceiling and floor, L-shaped as two pieces
    B.add([(-.34, -YW, z), (XW, -YW, z), (XW, -IF, z), (-.34, -IF, z)], u, n); B.add([(IR, -IF, z), (XW, -IF, z), (XW, .34, z), (IR, .34, z)], u, n)
B.add([(-.34, -YW, .02), (-.34, -IF, .02), (-.34, -IF, 3.8), (-.34, -YW, 3.8)], u, X); B.add([(XW, .34, .02), (IR, .34, .02), (IR, .34, 3.8), (XW, .34, 3.8)], u, -Y)
box(B, 0, XW-.16, XW, .02, 3.8, YW-.16, YW, "dark", "frlk")             # slim corner post
for x0, x1 in ((-.34, -.24), (.86, .94), (2.6, 2.68), (4.3, 4.38)): box(B, 0, x0, x1, .02, 3.8, YW-.06, YW+.02, "dark", "flr")
for x0, x1, z0, z1 in ((.94, XW-.16, .02, .45), (-.24, .86, .02, .2), (-.24, .86, 2.3, 2.38), (.94, XW-.16, 3.0, 3.08), (-.24, XW-.16, 3.7, 3.8)): box(B, 0, x0, x1, z0, z1, YW-.06, YW+.02, "dark", "fbt")
box(B, 0, .8, .86, 1.0, 1.4, YW+.02, YW+.06, "metal", "flrbt")       # handle of the glass door, on its frame
for x0, x1 in ((-4.4, -4.32), (-2.6, -2.52), (-.8, -.72), (.24, .34)): box(B, 1, x0, x1, .02, 3.8, XW-.06, XW+.02, "dark", "flr")
for z0, z1 in ((.02, .45), (3.0, 3.08), (3.7, 3.8)): box(B, 1, -YW+.16, .24, z0, z1, XW-.06, XW+.02, "dark", "fbt")
quad(B, 0, -5.86, -.64, .02, 3.8, YW, "shutter"); quad(B, 1, .64, 5.86, .02, 3.8, XW, "shutter")

# ---- left side and back: one small window a floor, 3 lit on each; two pipes on the back
def window(k, x, z0, w, h, lit):
    quad(B, k, x-w/2-.08, x+w/2+.08, z0-.08, z0+h+.08, D[k]+FR, "dark", (.1, .1, .3, .3))
    if lit: glow(L, k, x-w/2, x+w/2, z0, z0+h, D[k]+FR+.004)
    else: quad(B, k, x-w/2, x+w/2, z0, z0+h, D[k]+FR+.004, "glass", GLASS)
for f in range(8):
    zf = SHOP+f*FL; window(3, -1.5, zf+1.1, 1.0, 1.3, f in (1, 4, 6)); window(2, 1.5, zf+1.2, .9, 1.1, f in (0, 3, 7))
for x in (-.6, 3.6): B.beam(pt(2, x, .1, YW+.06), pt(2, x, H-.1, YW+.06), (.12, .12), strip="metal", caps="1")

# ---- roof: water tank on short legs (top in the roof cell), 2 AC boxes with fans, railing with a post about every 3 m
tx, ty = -2.0, 2.4
for a in (pi/4, 3*pi/4, 5*pi/4, 7*pi/4): B.beam((tx+.6*cos(a), ty+.6*sin(a), ROOF), (tx+.6*cos(a), ty+.6*sin(a), 35.25), (.12, .12), strip="metal", caps="")
B.rev([(.9, 35.2), (.9, 36.8)], 8, (tx, ty), "metal", cap0=True, uv=lambda a, z: cell("metal", a, (z-35.2)/1.6))
B.rev([(.9, 36.8), (.05, 37.3)], 8, (tx, ty), uv=lambda a, z: cell("roof", a, (z-36.8)/.5))
for x0 in (1.8, 3.0): box(B, 0, x0, x0+.9, ROOF, ROOF+.65, 5.6, 5.95, "metal", "flrtk", front="fan")
for k in range(4):
    e = HW[k]-.1; B.beam(pt(k, -e, 36.0, D[k]-.1), pt(k, e, 36.0, D[k]-.1), (.05, .05), strip="metal", caps="")
    n = ceil(2*e/3.0)
    for j in range(n): x = -e+2*e*j/n; B.beam(pt(k, x, H, D[k]-.1), pt(k, x, 36.03, D[k]-.1), (.05, .05), strip="metal", caps="")

for F in (L, SH, A, C): F.chain()
v = np.array([p for F in (B, L, SH, A, C) for p in F.v]); e = 1e-4; foot = v[v[:, 2] < .01]      # the owner's limits (box collider, neighbours 0.33 m away)
assert v[:, 2].min() > -e and np.allclose([foot[:, 0].min(), foot[:, 0].max(), foot[:, 1].min(), foot[:, 1].max()], [-XW, XW, -YW, YW], atol=e), "only the walls on the ground"
assert np.abs(v[:, 0]).max() <= XW+LIM["side"]+e and v[:, 1].max() <= YW+LIM["back"]+e and -v[:, 1].min() <= YW+LIM["front"]+e and v[:, 2].max() <= H+LIM["up"]+e, "past the walls"
finish_(Body=B, Windows=L, Shops=SH, Neon_A=A, Neon_B=C)
