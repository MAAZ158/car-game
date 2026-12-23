# Shin_NeonShops: dark eight-storey shop building, Shinbaya downtown (SHINBAYA_BUILDINGS.md), started from Shin_SlimShops. Walls 9.52 (X) x 12.88 (Y),
# 28.00 tall, front -Y, pivot foot. Shop floor 4.20, 6 floors of 3.50 to 25.20, a plain top band of 2.80; flat roof at 26.90 inside a parapet.
# Body (box, shared Shinbaya sheet from _Pipeline/shinbaya.py), Windows / Shops / Neon_A / Neon_B (neon): each one piece, joined by Hub slivers
# to the middle axis inside the building, at heights 5.0 and up so none crosses the open shop or the stair entrance (tops 3.80).
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "_Pipeline"), os.path.join(HERE, "..", "_ShinTowers")]
from lib import *
from shinbaya import cell, sheet
from tower import Hub, finish_
import kit; from kit import Faces
from math import ceil
kit.S = lambda s, a, b: cell(s, abs(a)*.24 % 1, .2+.6*b)               # kit bars (beam, rev caps) take their pattern from this sheet

XW, YW, H, SHOP, FL, ROOF = 4.76, 6.44, 28.00, 4.20, 3.50, 26.90
LIM = {"side": .12, "back": .40, "front": .30, "up": 3.0}
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
Q4 = ((0, 0), (1, 0), (1, 1), (0, 1))
class Glow(Hub): LEVELS, ROOF = (5.0, 8.7, 12.2, 15.7, 19.2, 22.7, 26.0), ROOF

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
BANDS = [(0, .7, lambda z: .2+z/FL, "tile"), (.7, SHOP, lambda z: 1-(SHOP-z)/FL, "tile")]+[(z0, min(z0+8.4, H), lambda z, z0=z0: (z-z0)/8.4, "stone") for z0 in (SHOP, SHOP+8.4, SHOP+16.8)]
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
for x0, x1, z0, z1 in ((-XW, -4.46, 0, SHOP), (4.46, XW, 0, SHOP), (.4, .6, 0, 3.8), (1.8, 2.0, 0, 3.8), (-4.46, 4.46, 3.8, SHOP), (-XW, XW, SHOP, H)): tiles(0, x0, x1, z0, z1)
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

# ---- front, left edge: seven square signs from z 5.0 to 27.5, from the top Neon_A, Neon_B, ...; symbols about 70 % of a sign
SHAPES = {"circle": [ring(.6)], "triangle": [[(-.6, -.5), (.6, -.5), (0, .6)]], "diamond": [[(0, -.62), (.55, 0), (0, .62), (-.55, 0)]], "square": [[(-.55, -.55), (.55, -.55), (.55, .55), (-.55, .55)]]}
SYMS = ("circle", "triangle", "diamond", "square", "circle", "triangle", "diamond")      # from the top
gap = (22.5-7*1.75)/6
for i in range(7):                                                     # i = 0 at the top
    F = A if i % 2 == 0 else C; s0, s1, d1 = -4.6, -2.85, YW+.28; h1 = 27.5-i*(1.75+gap); h0 = h1-1.75
    for c in "flr": box(F, 0, s0, s1, h0, h1, YW, d1, None, c)
    F.hub(pt(0, s0, h0, YW), pt(0, s0, h0, YW)+Z*.006); box(B, 0, s0, s1, h0, h1, YW, d1, "dark", "bt")
    symbol((s0+s1)/2, (h0+h1)/2, d1+.005, pt(0, (s0+s1)/2, h0, (YW+d1)/2), SHAPES[SYMS[i]])

# ---- front floors 2-7: a 6.2 x 1.9 window band right of the signs, 6 panes, 2 or 3 lit, one floor all dark
LIT = ((0, 1, 4), (2, 3), (1, 4, 5), (), (0, 3), (2, 4, 5))
for f in range(6):
    zf = SHOP+f*FL; x0, z0, z1 = -2.5, zf+.9, zf+2.8; pw = (6.2-.16)/6
    quad(B, 0, x0, x0+6.2, z0, z1, YW+FR, "dark", (.1, .1, .3, .3))
    for i in range(6):
        a, b = x0+.08+i*pw+.03, x0+.08+(i+1)*pw-.03
        if i in LIT[f]: glow(L, 0, a, b, z0+.08, z1-.08, YW+FR+.004)
        else: quad(B, 0, a, b, z0+.08, z1-.08, YW+FR+.004, "glass", GLASS)

# ---- top band, front: picture board (Neon_B face) with round dots, Neon_A ones and dark ones, each layer 0.01 in front of the last
bx0, bx1, bz0, bz1, bd = -2.2, 2.2, 25.7, 27.6, YW+.2
glow(C, 0, bx0, bx1, bz0, bz1, bd); box(B, 0, bx0, bx1, bz0, bz1, YW, bd, "dark", "lrbt")
DOTS = ((-1.3, 26.6, .55, A, 1), (.8, 26.8, .5, A, 1), (-.2, 26.15, .25, A, 1), (1.6, 26.2, .4, B, 1), (-1.0, 26.9, .22, B, 2), (.6, 26.5, .2, B, 2))
for x, z, r, F, lay in DOTS:
    pts = ring(r, 10, x, z); d = bd+.01*lay
    if F is A: A.add([pt(0, a, b, d) for a, b in pts], [(0, 0)]*10, -Y); A.hub(pt(0, *pts[0], d), pt(0, *pts[0], d)+Z*.006)
    else: symbol(0, 0, d, pt(0, x, bz0, (YW+bd)/2), [pts])

# ---- neon lines, 0.10 thick: Neon_A along the roof edge (front and right), Neon_B down the front right corner to z 4.4
box(A, 0, -XW, XW, 27.85, 27.95, YW, YW+.1, None, "fbt"); A.hub(pt(0, -XW, 27.85, YW+.1), pt(0, -XW, 27.85, YW+.1)+Z*.006)
box(A, 1, -YW, YW, 27.85, 27.95, XW, XW+.1, None, "fbt"); A.hub(pt(1, -YW, 27.85, XW+.1), pt(1, -YW, 27.85, XW+.1)+Z*.006)
box(C, 0, XW-.06, XW+.06, 4.4, 27.85, YW-.06, YW+.06, None, "frb"); C.hub(pt(0, XW-.06, 4.4, YW+.06), pt(0, XW-.06, 4.4, YW+.06)+Z*.006)   # one square bar on the corner

# ---- ground floor: ledge with the neon line; shop window (shelves in the lower 40 %, dim glow above), open stair entrance, grey shutter
box(B, 0, -XW, XW, 3.8, 4.15, YW, YW+.25, "dark", "fbtlr")
glow(A, 0, -XW+.05, 0, 3.93, 4.02, YW+.255); glow(C, 0, 0, XW-.05, 3.93, 4.02, YW+.255)
def recess(x0, x1, di):
    """the dark sides, ceiling and floor of an opening from the wall in to depth di"""
    for q, n in ((((x0, -di, .02), (x0, -YW, .02), (x0, -YW, 3.8), (x0, -di, 3.8)), X), (((x1, -di, .02), (x1, -YW, .02), (x1, -YW, 3.8), (x1, -di, 3.8)), -X),
                 (((x0, -di, 3.8), (x1, -di, 3.8), (x1, -YW, 3.8), (x0, -YW, 3.8)), -Z), (((x0, -di, .02), (x1, -di, .02), (x1, -YW, .02), (x0, -YW, .02)), Z)):
        B.add(q, [cell("dark", .5, .5)]*4, n)
DI = YW-1.0; w = .4+4.46                                               # shop: back wall 1 m in, 4.86 wide
quad(B, 0, -4.46, .4, .02, 1.53, DI, "inside", (0, 0, 1, .63)); recess(-4.46, .4, DI)
for x in (-4.46+w/3, -4.46+2*w/3): glow(SH, 0, x-.065, x+.065, .3, 1.5, DI+.01)
glow(SH, 0, -4.46, .4, 1.53, 3.78, DI+.005)
for x0, x1 in ((-4.46, -4.36), (-2.88, -2.8), (-1.26, -1.18), (.3, .4)): box(B, 0, x0, x1, .02, 3.8, YW-.06, YW+.02, "dark", "flr")
for z0, z1 in ((.02, .45), (3.0, 3.08), (3.7, 3.8)): box(B, 0, -4.36, .3, z0, z1, YW-.06, YW+.02, "dark", "fbt")
DS = YW-.8                                                             # stair entrance, 0.8 m deep: 6 steps up to 1.5 m, dim glow on the back wall above them
recess(.6, 1.8, DS); glow(SH, 0, .6, 1.8, 1.5, 3.8, DS+.005); quad(B, 0, .6, 1.8, .02, 1.5, DS, "dark")
for i in range(6):
    d0 = YW-.1-.7/6*i; quad(B, 0, .6, 1.8, .25*i+.02*(i == 0), .25*(i+1), d0, "metal")
    B.add([pt(0, .6, .25*(i+1), d0), pt(0, 1.8, .25*(i+1), d0), pt(0, 1.8, .25*(i+1), d0-.7/6 if i < 5 else DS), pt(0, .6, .25*(i+1), d0-.7/6 if i < 5 else DS)], [cell("metal", .3, .5)]*4, Z)
quad(B, 0, 2.0, 4.46, .02, 3.8, YW, "shutter")

# ---- sides and back: one small window a floor (right 3 lit, left 2 lit), back 5 small windows (2 lit), two pipes, zigzag fire stair
def window(k, x, z0, w, h, lit):
    quad(B, k, x-w/2-.08, x+w/2+.08, z0-.08, z0+h+.08, D[k]+FR, "dark", (.1, .1, .3, .3))
    if lit: glow(L, k, x-w/2, x+w/2, z0, z0+h, D[k]+FR+.004)
    else: quad(B, k, x-w/2, x+w/2, z0, z0+h, D[k]+FR+.004, "glass", GLASS)
for f in range(6):
    zf = SHOP+f*FL; window(1, -1.5, zf+1.1, 1.0, 1.3, f in (0, 2, 4)); window(3, 1.5, zf+1.1, 1.0, 1.3, f in (1, 4))
    if f < 5: window(2, -3.0, zf+1.4, .8, 1.0, f in (1, 3))
for x in (-1.2, -4.4): B.beam(pt(2, x, .1, YW+.06), pt(2, x, H-.1, YW+.06), (.12, .12), strip="metal", caps="1")
zs = [SHOP+i*FL for i in range(7)]
for i, z in enumerate(zs):                                             # landings at alternate ends; flights of 8 flat steps on an outer side beam
    x0, x1 = (.6, 1.4) if i % 2 == 0 else (3.5, 4.3); box(B, 2, x0, x1, z-.08, z, YW, YW+.38, "metal", "flrbt")
    if i < 6:
        a, b = (1.4, 3.5) if i % 2 == 0 else (3.5, 1.4); B.beam(pt(2, a, z-.04, YW+.37), pt(2, b, zs[i+1]-.04, YW+.37), (.04, .2), strip="metal", caps="", up=Z)
        for j in range(8):
            t = (j+.5)/8; x, zz = a+(b-a)*t, z-.04+3.5*t; B.add([pt(2, x-.1, zz, YW), pt(2, x+.1, zz, YW), pt(2, x+.1, zz, YW+.35), pt(2, x-.1, zz, YW+.35)], [cell("metal", .3, .5)]*4, Z)

# ---- roof: water tank on short legs (top in the roof cell), 2 AC boxes with fans, railing with posts about every 2.4 m
tx, ty = 1.6, 2.4
for a in (pi/4, 3*pi/4, 5*pi/4, 7*pi/4): B.beam((tx+.6*cos(a), ty+.6*sin(a), ROOF), (tx+.6*cos(a), ty+.6*sin(a), 28.25), (.12, .12), strip="metal", caps="")
B.rev([(.9, 28.2), (.9, 29.8)], 8, (tx, ty), "metal", cap0=True, uv=lambda a, z: cell("metal", a, (z-28.2)/1.6))
B.rev([(.9, 29.8), (.05, 30.3)], 8, (tx, ty), uv=lambda a, z: cell("roof", a, (z-29.8)/.5))
for x0 in (-3.6, -2.4): box(B, 0, x0, x0+.9, ROOF, ROOF+.65, 4.4, 4.75, "metal", "flrtk", front="fan")
for k in range(4):
    e = HW[k]-.1; B.beam(pt(k, -e, 29.0, D[k]-.1), pt(k, e, 29.0, D[k]-.1), (.05, .05), strip="metal", caps="")
    n = ceil(2*e/2.4)
    for j in range(n): x = -e+2*e*j/n; B.beam(pt(k, x, H, D[k]-.1), pt(k, x, 29.03, D[k]-.1), (.05, .05), strip="metal", caps="")

for F in (L, SH, A, C): F.chain()
v = np.array([p for F in (B, L, SH, A, C) for p in F.v]); e = 1e-4; foot = v[v[:, 2] < .01]      # the owner's limits (box collider, neighbours 0.33 m away)
assert v[:, 2].min() > -e and np.allclose([foot[:, 0].min(), foot[:, 0].max(), foot[:, 1].min(), foot[:, 1].max()], [-XW, XW, -YW, YW], atol=e), "only the walls on the ground"
assert np.abs(v[:, 0]).max() <= XW+LIM["side"]+e and v[:, 1].max() <= YW+LIM["back"]+e and -v[:, 1].min() <= YW+LIM["front"]+e and v[:, 2].max() <= H+LIM["up"]+e, "past the walls"
finish_(Body=B, Windows=L, Shops=SH, Neon_A=A, Neon_B=C)
