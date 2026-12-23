# Shin_SlimShops: narrow dark five-storey shop building, Shinbaya downtown (SHINBAYA_BUILDINGS.md). Walls 7.28 (X) x 10.64 (Y), 20.16 tall,
# front -Y, pivot foot. Shop floor 4.20, 4 floors of 3.50, a plain edge; flat roof at 19.10 inside a parapet.
# Body (box, shared Shinbaya sheet from _Pipeline/shinbaya.py), Windows / Shops / Neon_A / Neon_B (neon): each one piece, joined by Hub slivers
# to the middle axis inside the building, at heights 5.0 and up so none crosses the open shop (top 3.80).
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "_Pipeline"), os.path.join(HERE, "..", "_ShinTowers")]
from lib import *
from shinbaya import cell, sheet
from tower import Hub, finish_
import kit; from kit import Faces
kit.S = lambda s, a, b: cell(s, abs(a)*.24 % 1, .2+.6*b)               # kit bars (beam, rev caps) take their pattern from this sheet

XW, YW, H, SHOP, FL, ROOF = 3.64, 5.32, 20.16, 4.20, 3.50, 19.10
LIM = {"side": .12, "back": .40, "front": .30, "up": 3.0}
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
Q4 = ((0, 0), (1, 0), (1, 1), (0, 1))
class Glow(Hub): LEVELS, ROOF = (5.0, 8.8, 12.4, 15.9, 18.4), ROOF

sheet()
B, L, SH, A, C = Faces(), Glow(), Glow(), Glow(), Glow()               # Body, Windows, Shops, Neon_A, Neon_B
side = [(Matrix.Rotation(k*pi/2, 3, 'Z')@-Y, Matrix.Rotation(k*pi/2, 3, 'Z')@X) for k in range(4)]      # outward, right seen from outside: 0 front, 1 right, 2 back, 3 left
HW, D = (XW, YW, XW, YW), (YW, XW, YW, XW)                             # half width and distance from the axis of each side
pt = lambda k, x, z, d: side[k][0]*d+side[k][1]*x+Z*z
GLASS = (3.1/12, (7+1.2)/17.5, 3.9/12, (7+3.2)/17.5)                   # one dark pane of the "glass" cell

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
# (8.76 x 8.40 m: one column on the 7.28 m sides, two of 5.32 m on the 10.64 m sides, bands of 8.40 m), never stretched
BANDS = [(0, .7, lambda z: .2+z/FL, "tile"), (.7, SHOP, lambda z: 1-(SHOP-z)/FL, "tile"), (SHOP, SHOP+8.4, lambda z: (z-SHOP)/8.4, "stone"), (SHOP+8.4, H, lambda z: (z-SHOP-8.4)/8.4, "stone")]
def tiles(k, x0, x1, z0, z1, d=None, inward=False):
    d = D[k] if d is None else d
    for b0, b1, vf, nm in BANDS:
        n = (2 if k % 2 == 0 else 3) if nm == "tile" else (1 if k % 2 == 0 else 2); e = np.linspace(-HW[k], HW[k], n+1)
        for c0, c1 in zip(e, e[1:]):
            a0, a1, h0, h1 = max(x0, c0), min(x1, c1), max(z0, b0), min(z1, b1); cw = c1-c0 if nm == "tile" else 8.76
            if a1-a0 > 1e-6 and h1-h0 > 1e-6:
                q = [pt(k, a0, h0, d), pt(k, a1, h0, d), pt(k, a1, h1, d), pt(k, a0, h1, d)]
                B.add(q, [cell(nm, (x-c0)/cw, vf(z)) for x, z in ((a0, h0), (a1, h0), (a1, h1), (a0, h1))], -side[k][0] if inward else side[k][0])
for x0, x1, z0, z1 in ((-XW, -3.34, 0, SHOP), (3.34, XW, 0, SHOP), (1.4, 1.6, 0, 3.8), (-3.34, 3.34, 3.8, SHOP), (-XW, XW, SHOP, H)): tiles(0, x0, x1, z0, z1)
for k in (1, 2, 3): tiles(k, -HW[k], HW[k], 0, H)
for k in range(4):                                                     # parapet: inner faces and caps; roof slab
    tiles(k, -(HW[k]-.2), HW[k]-.2, ROOF, H, D[k]-.2, True)
    B.add([pt(k, -(HW[k]-.2), H, D[k]-.2), pt(k, HW[k]-.2, H, D[k]-.2), pt(k, HW[k], H, D[k]), pt(k, -HW[k], H, D[k])], [cell("stone", a, .1*b) for a, b in Q4], Z)
B.add([(-XW+.2, -YW+.2, ROOF), (XW-.2, -YW+.2, ROOF), (XW-.2, YW-.2, ROOF), (-XW+.2, YW-.2, ROOF)], [cell("roof", *a) for a in Q4], Z)

# ---- front floors 2-5: a 4.6 x 1.9 window band on the left (dark frame behind 5 panes, about 2 lit); four square signs on the right
LIT = ((0, 1), (2, 4), (1, 3), (3, 4))
SIGNS = ((C, "four"), (A, "diamond"), (C, "waves"), (A, "flower"))       # floors 2-5; from the top: A flower, B waves, A diamond, B four-leaf
for f in range(4):
    zf = SHOP+f*FL; x0, z0, z1 = -3.34, zf+.9, zf+2.8
    box(B, 0, x0, x0+4.6, z0, z1, YW, YW+.02, "dark")                 # frame: a flat box on the wall
    for i in range(5):
        a, b = x0+.08+i*.888, x0+.08+i*.888+.82
        if i in LIT[f]: glow(L, 0, a, b, z0+.08, z1-.08, YW+.025)
        else: quad(B, 0, a, b, z0+.08, z1-.08, YW+.025, "glass", GLASS)
    F, sym = SIGNS[f]; s0, s1, h0, h1, d1 = 2.1, 3.35, zf+.95, zf+2.2, YW+.28
    for c in "flr": box(F, 0, s0, s1, h0, h1, YW, d1, None, c)
    F.hub(pt(0, s0, h0, YW), pt(0, s0, h0, YW)+Z*.006); box(B, 0, s0, s1, h0, h1, YW, d1, "dark", "bt")
    cx, cz, dd, u = (s0+s1)/2, (h0+h1)/2, d1+.005, [cell("dark", .5, .5)]
    P_ = lambda x, z: pt(0, cx+1.2*x, cz+1.2*z, dd); q_ = pt(0, cx, h0, (YW+d1)/2)
    def poly(pts): B.add([P_(*p) for p in pts], u*len(pts), -Y); B.add([P_(*pts[0]), P_(*pts[0])+Z*.006, q_], u*3, X)   # sliver inside the sign to its underside: Body stays one piece
    if sym == "flower":                                                # 5 round-ish petals round a gap
        for j in range(5): t = 2*pi*j/5+pi/2; c_, s_ = cos(t), sin(t); poly([(.08*c_-.07*s_, .08*s_+.07*c_), (.08*c_+.07*s_, .08*s_-.07*c_), (.36*c_+.09*s_, .36*s_-.09*c_), (.4*c_, .4*s_), (.36*c_-.09*s_, .36*s_+.09*c_)])
    elif sym == "waves":
        for zo in (.14, -.14):
            xs = [-.4+.2*j for j in range(5)]; zs = [zo+(.08 if j % 2 else -.08) for j in range(5)]
            for j in range(4): poly([(xs[j], zs[j]-.04), (xs[j+1], zs[j+1]-.04), (xs[j+1], zs[j+1]+.04), (xs[j], zs[j]+.04)])
    elif sym == "diamond": poly([(0, -.4), (.3, 0), (0, .4), (-.3, 0)])
    else:
        for t in (pi/4, 3*pi/4, 5*pi/4, 7*pi/4): c_, s_ = cos(t), sin(t); poly([(.03*c_, .03*s_), (.22*c_+.13*s_, .22*s_-.13*c_), (.4*c_, .4*s_), (.22*c_-.13*s_, .22*s_+.13*c_)])

# ---- shop: ledge with the neon line, open shop (window and glass door) with shelves and dim glow inside, grey shutter, drainpipe
box(B, 0, -XW, XW, 3.8, 4.15, YW, YW+.25, "dark", "fbtlr")
glow(A, 0, -3.6, 0, 3.93, 4.02, YW+.255); glow(C, 0, 0, 3.6, 3.93, 4.02, YW+.255)
DI = YW-1.0                                                            # back wall of the shop, 1 m in
quad(B, 0, -3.34, 1.4, .02, 1.53, DI, "inside", (0, 0, 1, .63))   # shelves: lower 40 % of the window, cell at its real size
for x in (-1.76, -.18): glow(SH, 0, x-.065, x+.065, .3, 1.5, DI+.01)  # the gaps between the shelf units
glow(SH, 0, -3.34, 1.4, 1.53, 3.78, DI+.005)
for q, n in ((((-3.34, -DI, .02), (-3.34, -YW, .02), (-3.34, -YW, 3.8), (-3.34, -DI, 3.8)), X), (((1.4, -DI, .02), (1.4, -YW, .02), (1.4, -YW, 3.8), (1.4, -DI, 3.8)), -X),
             (((-3.34, -DI, 3.8), (1.4, -DI, 3.8), (1.4, -YW, 3.8), (-3.34, -YW, 3.8)), -Z), (((-3.34, -DI, .02), (1.4, -DI, .02), (1.4, -YW, .02), (-3.34, -YW, .02)), Z)):
    B.add(q, [cell("dark", .5, .5)]*4, n)
for x0, x1 in ((-3.34, -3.24), (-2.2, -2.12), (-1.08, -1.0), (.16, .32), (1.3, 1.4)): box(B, 0, x0, x1, .02, 3.8, YW-.06, YW+.02, "dark", "flr")
for x0, x1, z0, z1 in ((-3.24, .16, .02, .45), (-3.24, .16, 3.0, 3.08), (-3.24, 1.3, 3.7, 3.8), (.32, 1.3, .02, .22), (.32, 1.3, 2.3, 2.38)): box(B, 0, x0, x1, z0, z1, YW-.06, YW+.02, "dark", "fbt")
box(B, 0, .32, .38, 1.0, 1.4, YW+.02, YW+.06, "metal", "flrbt")      # door handle, on the door frame
quad(B, 0, 1.6, 3.34, .02, 3.8, YW, "shutter")
B.beam((-3.48, -YW-.06, .1), (-3.48, -YW-.06, 20.1), (.12, .12), strip="metal", caps="1")

# ---- sides and back: one window a floor on each side (left: and a door), 4 small back windows, zigzag fire stair at the back
def window(k, x, z0, w, h, lit):
    box(B, k, x-w/2-.08, x+w/2+.08, z0-.08, z0+h+.08, D[k], D[k]+.02, "dark")
    if lit: glow(L, k, x-w/2, x+w/2, z0, z0+h, D[k]+.025)
    else: quad(B, k, x-w/2, x+w/2, z0, z0+h, D[k]+.025, "glass", GLASS)
for f in range(4):
    zf = SHOP+f*FL; window(1, 0, zf+1.0, 1.2, 1.4, f in (0, 2)); window(3, 0, zf+1.0, 1.2, 1.4, f in (1, 3)); window(2, -2.0, zf+1.4, .8, 1.0, f == 2)
quad(B, 3, 2.6, 3.6, .02, 2.3, D[3]+.005, "door")
zs = [SHOP+i*FL for i in range(5)]
for i, z in enumerate(zs):                                             # landings at alternate ends, 0.38 deep
    x0, x1 = (.2, 1.0) if i % 2 == 0 else (2.5, 3.3); box(B, 2, x0, x1, z-.08, z, YW, YW+.38, "metal", "flrbt")
    if i < 4: a, b = (1.0, 2.5) if i % 2 == 0 else (2.5, 1.0); B.beam(pt(2, a, z-.04, YW+.19), pt(2, b, zs[i+1]-.04, YW+.19), (.34, .08), strip="metal", caps="", up=Z)

# ---- roof: water tank on short legs, 2 AC boxes, a thin railing on the parapet (corner posts only)
tx, ty = 1.2, 1.8
for a in (pi/4, 3*pi/4, 5*pi/4, 7*pi/4): B.beam((tx+.6*cos(a), ty+.6*sin(a), ROOF), (tx+.6*cos(a), ty+.6*sin(a), 20.45), (.12, .12), strip="metal", caps="")
B.rev([(.9, 20.4), (.9, 22.0)], 8, (tx, ty), "metal", cap0=True, uv=lambda a, z: cell("metal", a, (z-20.4)/1.6))
B.rev([(.9, 22.0), (.05, 22.5)], 8, (tx, ty), uv=lambda a, z: cell("roof", a, (z-22.0)/.5))
for x0 in (-2.6, -1.5): box(B, 0, x0, x0+.9, ROOF, ROOF+.65, 3.25, 3.6, "metal", "flrtk", front="fan")
for k in range(4):
    e = HW[k]-.1; B.beam(pt(k, -e, 21.0, D[k]-.1), pt(k, e, 21.0, D[k]-.1), (.05, .05), strip="metal", caps="")
    B.beam(pt(k, -e, H, D[k]-.1), pt(k, -e, 21.03, D[k]-.1), (.05, .05), strip="metal", caps="")

for F in (L, SH, A, C): F.chain()
v = np.array([p for F in (B, L, SH, A, C) for p in F.v]); e = 1e-4; foot = v[v[:, 2] < .01]      # the owner's limits (box collider, neighbours 0.33 m away)
assert v[:, 2].min() > -e and np.allclose([foot[:, 0].min(), foot[:, 0].max(), foot[:, 1].min(), foot[:, 1].max()], [-XW, XW, -YW, YW], atol=e), "only the walls on the ground"
assert np.abs(v[:, 0]).max() <= XW+LIM["side"]+e and v[:, 1].max() <= YW+LIM["back"]+e and -v[:, 1].min() <= YW+LIM["front"]+e and v[:, 2].max() <= H+LIM["up"]+e, "past the walls"
finish_(Body=B, Windows=L, Shops=SH, Neon_A=A, Neon_B=C)
