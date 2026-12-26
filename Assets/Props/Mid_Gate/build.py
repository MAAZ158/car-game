# Midtown gate building after Maaz's picture: two rounded glass wings, a middle that sits back, and a warm lit passage for the road. Right wing is built, then mirrored; windows are lit where the picture has them.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Midtown"))
from midtown import *
t = Tower(); B, R, L = t.body, t.rooms, t.light
X0, X1, Y, CR, MY = 6.0, 16.5, 8.1, 2.1, 5.7                             # wing glass from X0 to X1, half depth, corner radius, half depth of the middle
LOW, Z1, FLOOR, PIER, WALL = 6.0, 11.8, 4.76, 7.5, 6.4                  # lobby, first floor line (over the passage), floor height above it, outer edge of the stone pier, wall of the passage
def arc(cx, cy, a0, n, o): return [(cx+(CR+o)*cos(a), cy+(CR+o)*sin(a)) for a in np.linspace(a0, a0+pi/2, n+1)]
def corners(o): return arc(X0+CR, -Y+CR, pi, 3, o)+arc(X1-CR, -Y+CR, -pi/2, 4, o)+arc(X1-CR, Y-CR, 0, 4, o)+arc(X0+CR, Y-CR, pi/2, 3, o)
def upper(o=0): return [(X0-o, -MY+.1)]+corners(o)+[(X0-o, MY-.1)]       # open towards the middle
def low(o=0): return [(PIER, -Y-o)]+arc(X1-CR, -Y+CR, -pi/2, 4, o)+arc(X1-CR, Y-CR, 0, 4, o)+[(PIER, Y+o)]
def front(o=0): return [(-X0-.05, -MY-o), (X0+.05, -MY-o)]
def back(o=0): return [(X0+.05, MY+o), (-X0-.05, MY+o)]
UP = [("e", 1)]+[("A%d" % i, 1) for i in range(3)]+[("F", 5)]+[("B%d" % i, 1) for i in range(4)]+[("S", 9)]+[("C%d" % i, 1) for i in range(4)]+[("K", 5)]+[("D%d" % i, 1) for i in range(3)]+[("e", 1)]      # sides of the outline and their windows
LO = UP[4:-4]
DARK, LIT = (("floor_a", 7, 5), ("floor_a", 13, 6), ("floor_b", 11, 6), ("floor_b", 3, 5), ("floor_c", 14, 7), ("floor_c", 7, 4)), {1: ("floor_b", 1), 2: ("floor_b", 1), 3: ("floor_b", 8), 4: ("floor_a", 3)}
rnd = np.random.RandomState(6)
def windows(path, sides, z0, z1, lit={}, s=1):
    """one floor. lit: {side: windows with light}; s = -1: the left wing"""
    p, out = path(0), []
    for i, (name, n) in enumerate(sides):
        on = lit.get(name, ()); a, b = Vector(p[i]), Vector(p[i+1]); k = 0
        while k < n:
            m = k+1
            while m < n and (m in on) == (k in on) and m-k < (4 if k in on else 5): m += 1
            if k in on: key, u = LIT[m-k]
            elif name in ("A1", "B1", "C2", "D1"): key, u = "floor_pale", 6      # the corner that catches the sky
            else: key, u, _ = [d for d in DARK if d[2] >= m-k][rnd.randint(sum(d[2] >= m-k for d in DARK))]
            _, _, y, _, h, _ = REG[key]; q = [(a+(b-a)*k/n, u), (a+(b-a)*m/n, u+m-k)]; q = [(Vector((-c.x, c.y)), w) for c, w in reversed(q)] if s < 0 else q
            out.append(([(*q[j][0], z) for j, z in ((0, z0), (1, z0), (1, z1), (0, z1))], [(q[j][1]/BAYS, v/G) for j, v in ((0, y+1), (1, y+1), (1, y+h-1), (0, y+h-1))])); k = m
    B.skin(out)
def bars(path, sides, z0, z1, w=.12, d=.12):
    p = path(0)
    for i, (_, n) in enumerate(sides):
        a, b = Vector(p[i]), Vector(p[i+1]); m = (b-a).normalized(); o = Vector((m.y, -m.x))
        for k in range(n):
            c = a+(b-a)*k/n; l, f, e = c-m*w/2-o*.01, c+o*d, c+m*w/2-o*.01
            if i+k: B.skin([([(*l, z0), (*f, z0), (*f, z1), (*l, z1)], B.uvs("frame", [0, 1, 1, 0], [0, 0, 1, 1])), ([(*f, z0), (*e, z0), (*e, z1), (*f, z1)], B.uvs("frame", [0, 1, 1, 0], [0, 0, 1, 1]))])
def band(path, z0, z1, closed=False):
    """silver band with a flat top and the light line under its edge"""
    B.loft("alu", path, [(.30, z0), (.30, z1), (-.02, z1)], closed=closed); L.loft(None, path, [(.17, z0-.10), (.30, z0)], closed=closed)
def slim(path, z): B.loft("alu", path, [(.30, z-.42), (.27, z+.42)], closed=False); L.loft(None, path, [(.17, z-.52), (.30, z-.42)], closed=False)      # higher up the band has no top: nobody gets above it
def face(piece, colour, axis, at, a0, a1, b0, b1):
    """one flat panel. axis "x-": in the plane x = at, seen from smaller x (a = y, b = z); "z-": seen from below (a = x, b = y)"""
    p = [(at, a1, b0), (at, a0, b0), (at, a0, b1), (at, a1, b1)] if axis == "x-" else [(a0, b1, at), (a1, b1, at), (a1, b0, at), (a0, b0, at)]
    u, v = ([0, a1-a0, a1-a0, 0], [0, 0, b1-b0, b1-b0]); piece.skin([(p, piece.uvs(colour, u, v) if a1-a0 >= b1-b0 or colour in ("wall", None) else piece.uvs(colour, v, u))])
def strip(piece, colour, z, x0, x1, y0, y1): piece.block(colour, (x0, y0, z), (x1, y1, z+.07), "tlrk")                                             # lamp in a ceiling, seen from below; its edge goes into the ceiling
def post(x, y, w=.10, z1=5.45, c="bronze", skip="bt"): B.block(c, (x-w/2, y-w/2, 0), (x+w/2, y+w/2, z1), skip)

# ---------------------------------------------------------------- right wing, everything but the glass
bars(upper, UP, Z1, 40.3); bars(low, LO, LOW, Z1)
band(low, 5.42, 6.12); band(upper, Z1-.42, Z1+.42); [slim(upper, Z1+i*FLOOR) for i in range(1, 6)]
B.loft("alu", corners, [(.30, 40.1), (.30, 41.45)]); B.loft("frame", corners, [(.30, 41.45), (-.55, 41.45)]); L.loft(None, corners, [(.17, 40.0), (.30, 40.1)])
B.loft("alu", corners, [(-.55, 41.45), (-.55, 42.0), (-.85, 42.0), (-.85, 41.8)], cap="roof")
B.loft("bronze", low, [(.06, 0), (.06, .20), (-.08, .20)], closed=False); B.loft("bronze", low, [(.03, 2.70), (.03, 2.80)], closed=False)
nb, nl = len(B.f), len(L.f)                                              # from here on only the front half
for i in range(4): B.block("wall", (X0, -Y-.05, i*2.83), (PIER, -7.3, (i+1)*2.83), "btlrk")                                                              # stone pier
B.block("wall", (X0, -Y-.05, 0), (PIER, -7.3, 11.32), "btlf")
B.block("bronze", (5.62, -Y-.12, 0), (X0, -7.3, 11.33), "btr")                                                                                         # bronze frame of the passage
for y in (-7.3+4.9*k/4 for k in range(1, 5)): B.block("bronze", (WALL-.10, y-.05, 0), (WALL+.02, y+.05, 11.3), "btr")
for z in (2.70, 5.12): B.block("bronze", (WALL-.08, -7.3, z), (WALL+.02, -2.4, z+(.10 if z < 5 else .5)), "fkr")
_, _, y, _, h, _ = REG["floor_a"]; B.skin([([(WALL, -2.4, 5.6), (WALL, -7.3, 5.6), (WALL, -7.3, 11.3), (WALL, -2.4, 11.3)], [(u/BAYS, v/G) for u, v in ((3, y+h*.42), (7, y+h*.42), (7, y+h-1), (3, y+h-1))])])      # tall lit glass over the lobby window
face(B, "wall", "x-", WALL, -2.4, 0, 0, 11.3)
B.block("deck", (5.80, -7.3, 0), (WALL+.02, 0, .14), "bfkr"); L.block(None, (5.785, -7.3, .03), (5.83, 0, .11), "rbfk")                                            # kerb in front of the wall, light line on it
y = -Y; [post(x, y, skip="btk") for x in (8.3, 10.1, 12.2)]; post(14.4, y+.06, .34, c="frame"); post(9.2, y, .08, 2.7, skip="btk"); [B.block("steel", (x-.03, y-.15, .9), (x+.03, y-.02, 2.2), "kbt") for x in (9.14, 9.26)]
for c in arc(X1-CR, -Y+CR, -pi/2, 4, 0)[1:-1]: post(*c)
post(X1-.06, -6.0, .34, c="frame"); [post(X1, y, skip="btl") for y in (-3.4, -.95)]; B.block("steel", (X1+.02, -.09, .9), (X1+.15, -.03, 2.2), "lbt")
# lobby: a front half and the same at the back, round a warm core with the lifts
def plant(x, y, h, pot="white", w=.38, n=2):
    R.block(pot, (x-w, y-w, .04), (x+w, y+w, h*.34), "b"); n > 1 and R.cyl("wood", (x, y, h*.33), (x, y, h*.6), .05, 3)
    for c, dx, dy, q, k in (("leaf2", 0, 0, .74 if n > 1 else .62, .31), ("leaf", .13, -.10, .58, .25))[:n]: k *= h; R.turned(c, [(0, -k*.6), (k*.75, -k*.1), (k*.5, k*.5), (0, k*.8)], (x+dx*h, y+dy*h, h*q), 5)
top, CX, CY = 5.37, (8.3, 14.3), 4.3; m = 11.3
R.block("slats", (m-1.6, -CY-.09, .04), (m+1.6, -CY+.02, 4.3), "bk"); R.block("lit", (m-1.6, -CY-.13, 4.24), (m+1.6, -CY, 4.33), "tklr")
R.block("white", (m-1.3, -5.95, .04), (m+1.3, -5.35, 1.02), "bk"); R.block("gold", (m-1.35, -6.0, .98), (m+1.35, -5.3, 1.07), "k")
R.block("white", (13.6, -6.3, .04), (15.2, -5.5, .46), "b"); R.block("cream", (13.6, -5.68, .4), (15.2, -5.4, .95), "bk")                       # sofa
plant(13.2, -7.2, 2.9); plant(11.0, -7.25, 2.3); plant(15.5, -2.4, 2.9); plant(6.10, -6.2, 1.5, "dark", .20, 1)
R.block("silver", (CX[1]-.02, -1.75, .04), (CX[1]+.07, -.55, 2.6), "lb")
strip(R, "lit", top-.01, 7.0, 15.5, -6.35, -6.23); strip(R, "lit", top-.01, 15.38, 15.50, -6.23, 0)
R.mirror("y"); B.mirror("y", nb); L.mirror("y", nl); post(X1, 0, .08)
n = len(R.solids); [face(R, "floor", "x-", WALL-.03, -2.4, 2.4, i*2.83, (i+1)*2.83) for i in range(4)]; R.solids[n:] = [(R.solids[n][0], R.solids[-1][1])]      # marble wall, one piece
inner = lambda o: [(WALL+.02, -Y-o)]+low(o)[1:-1]+[(WALL+.02, Y+o)]
for c, z, q in (("floor", .055, inner(-.06)), ("ceiling", top, inner(-.10)[::-1])): R.skin([([(*k, z) for k in q], R.uvs(c, [k[1] for k in q], [k[0] for k in q]))])
R.block("plaster", (CX[0], -CY, .04), (CX[1], CY, top+.03), "bt")
[p.mirror("x") for p in (B, R, L)]
# ---------------------------------------------------------------- windows, lit where the picture has light (floor 0 is beside the top of the passage)
RIGHT = {6: {"F": (1, 2, 3), "K": (1, 2, 4), "D0": (0,)}, 5: {"S": (0, 1, 2)}, 4: {"A1": (0,), "A2": (0,), "F": (0,)}, 3: {"S": (5, 6, 7), "K": (4,), "D0": (0,)}, 2: {"A2": (0,), "F": (0, 1, 2)}, 1: {"S": (5, 6, 7), "K": (1, 2, 3)}, 0: {"B2": (0,)}}
LEFT = {6: {"A2": (0,), "F": (2, 3), "K": (4,), "D0": (0,)}, 5: {"S": (1, 2, 3, 4), "K": (1, 2, 3)}, 4: {"F": (1, 2, 3)}, 3: {"K": (4,), "D0": (0,)}, 2: {"F": (1, 2, 3), "S": (4, 5, 6), "K": (1, 2, 3)}, 0: {"B2": (0,)}}
MID = {6: ((0, 1, 7, 8), (1, 2)), 4: ((6, 7, 8), (1, 2, 3, 4)), 3: ((0, 1), ()), 2: ((7, 8), ()), 1: ((3, 4), (2, 3))}
for s, lit in ((1, RIGHT), (-1, LEFT)):
    windows(low, LO, LOW, Z1, lit.get(0, {}), s)
    for i in range(1, 7): windows(upper, UP, Z1+(i-1)*FLOOR, Z1+i*FLOOR, lit.get(i, {}), s)
# ---------------------------------------------------------------- the middle over the passage
for k, path in enumerate((front, back)):
    for i in range(1, 7): windows(path, [("M", 9)], Z1+(i-1)*FLOOR, Z1+i*FLOOR, {"M": MID.get(i, ((), ()))[k]})
    bars(path, [("M", 9)], Z1, 40.3); [slim(path, Z1+i*FLOOR) for i in range(1, 6)]; band(path, 40.1, 41.0)
B.block("roof", (-X0-.1, -MY+.02, 40.5), (X0+.1, MY-.02, 40.94), "bfklr")
for s in (-1, 1): lo, hi = sorted((s*(MY-.1), s*(Y+.30))); B.block("alu", (-9.3, lo, 11.36), (9.3, hi, 12.16), "f" if s > 0 else "k"); a, b = sorted((s*(Y+.27), s*(Y+.12))); L.block(None, (-9.3, a, 11.25), (9.3, b, 11.37), "tk" if s < 0 else "tf")      # silver plate across, light line under it
# ---------------------------------------------------------------- ceiling of the passage: warm panel, light lines, small lamps
B.block("wall", (-WALL-.05, -Y-.1, 11.30), (WALL+.05, Y+.1, 11.40), "tfk"); face(R, "ceiling", "z-", 11.27, -WALL-.02, WALL+.02, -7.35, 7.35)
for s in (-1, 1):
    for y0, y1 in ((-6.6, -.8), (.8, 6.6)): strip(L, None, 11.25, *sorted((s*4.5, s*4.36)), y0, y1)
    for y in (.8, 6.46): strip(L, None, 11.25, -4.36, 4.36, *sorted((s*y, s*(y+.14))))
    for x, y in ((-2.4, 2.4), (2.4, 2.4), (-2.4, 5.0), (2.4, 5.0)): strip(R, "lit", 11.255, x-.17, x+.17, s*y-.17, s*y+.17)
for p in (B, R, L):                                                     # the road needs 11.20 x 11.20 m free
    for f in p.f: q = [p.v[i] for i in f]; assert min(c.x for c in q) >= 5.6 or max(c.x for c in q) <= -5.6 or min(c.z for c in q) >= 11.2, "%s in the passage: %s" % (p.name, q)
import quick
class Thick(quick._Solid):
    """hidden links must not run through flat panels (windows, marble): they would show on them"""
    def __init__(self, *a):
        super().__init__(*a); q = np.array(self.p); self.convex = self.convex and np.linalg.svd(q-q.mean(0), compute_uv=False)[-1] > .01
quick._Solid = Thick
t.finish()
