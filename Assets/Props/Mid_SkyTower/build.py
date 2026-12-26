# Midtown sky tower after Maaz's picture: round shaft of dark blue glass, lit viewing deck, open terrace with a glass railing, helipad on top, round glass lobby. 40 windows round every floor.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Midtown"))
from midtown import *
import quick
t = Tower(); B, R, L, H = t.body, t.rooms, t.light, Shell("Helipad_Light")
N, RS, LOW, COUNT, TOP = 40, 10.1, 6.0, 18, 87.9                       # windows a floor, radius of the shaft, lobby, floors, top of the shaft
FLOOR = (TOP-LOW)/COUNT
def at(i, r, n=N): a = 2*pi*i/n-pi/2; return (r*cos(a), r*sin(a))       # corner i, counted from the middle of the front to the right
circle = lambda n=N: lambda r: [at(i, r, n) for i in range(n)]
ROUND = circle()
def pane(i, r, z0, z1, key, bay, lo=0., hi=1.):
    _, _, y, _, h, _ = REG[key]; a, b = at(i, r), at(i+1, r); v0, v1 = (y+1+(h-2)*lo)/G, (y+1+(h-2)*hi)/G
    return ([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], [(bay/BAYS, v0), ((bay+1)/BAYS, v0), ((bay+1)/BAYS, v1), (bay/BAYS, v1)])
def bars(r, z0, z1, step=1, w=.12, d=.11):
    for i in range(0, N, step):
        c = Vector(at(i, r)); o = c.normalized(); m = Vector((-o.y, o.x)); l, f, e = c-m*w/2-o*.02, c+o*d, c+m*w/2-o*.02
        B.skin([([(*l, z0), (*f, z0), (*f, z1), (*l, z1)], B.uvs("frame", [0, 1, 1, 0], [0, 0, 1, 1])), ([(*f, z0), (*e, z0), (*e, z1), (*f, z1)], B.uvs("frame", [0, 1, 1, 0], [0, 0, 1, 1]))])
# ---------------------------------------------------------------- shaft. Lit windows as in the picture: {floor: runs (first, last)}, 0 = right of the middle; front 0, right side 10, back 20, left side 30
runs = lambda c, *r: [(c+a, c+b) for a, b in r]
LIT = {0: runs(0, (-3, 1), (-6, -6))+runs(20, (-3, -1))+runs(10, (-3, -1), (5, 5))+runs(30, (3, 5)), 1: runs(20, (-6, -5), (4, 6))+runs(10, (5, 6)), 2: runs(0, (-5, -2), (4, 6))+runs(10, (-2, -1))+runs(30, (-2, -1), (3, 4)), 3: runs(0, (0, 1)),
       5: runs(20, (-3, 1)), 6: runs(0, (-3, 2))+runs(20, (-3, -1))+runs(10, (-1, 2))+runs(30, (-2, 1)), 7: runs(0, (-8, -6))+runs(20, (4, 6)), 9: runs(10, (2, 5))+runs(30, (-6, -3)), 10: runs(0, (4, 7))+runs(20, (-2, 2))+runs(30, (3, 5)),
       12: runs(0, (-2, -1), (-8, -7))+runs(20, (-2, 2)), 13: runs(0, (-2, 2))+runs(20, (6, 6)), 14: runs(0, (-3, -2), (7, 7))+runs(20, (-3, -1), (-7, -7)), 15: runs(0, (-7, -7), (2, 2))+runs(10, (-2, 2))+runs(30, (-2, 1)), 16: runs(20, (-3, -2))}
DARK = [("floor_a", b) for b in (7, 8, 9, 10, 11, 13, 14, 15, 0, 1)]+[("floor_b", b) for b in (3, 4, 5, 6, 11, 12, 13, 14, 15)]+[("floor_c", b) for b in (14, 15, 0, 1, 2, 3, 7, 8, 9)]
rnd = np.random.RandomState(8)
for f in range(COUNT):
    lit = {}
    for a, b in LIT.get(f, ()):
        for i in range(a, b+1): lit[i % N] = ("floor_b", 1) if a == b else ("floor_a", 3 if i == a else 6 if i == b else 4+(i-a) % 2)
    B.skin([pane(i, RS, LOW+f*FLOOR, LOW+(f+1)*FLOOR, *lit.get(i, ("floor_pale", 6) if i in (3, 16, 23, 36) else DARK[rnd.randint(len(DARK))])) for i in range(N)])      # four pale columns: the sky in the glass
    if f: z = LOW+f*FLOOR; B.loft("alu", ROUND, [(RS-.01, z-.13), (RS+.15, z+.11)])
bars(RS, LOW, TOP)
# ---------------------------------------------------------------- viewing deck, terrace, helipad
B.loft("alu", ROUND, [(RS-.02, 87.5), (12.04, 88.75), (12.04, 89.45), (11.4, 89.6)]); L.loft(None, ROUND, [(11.84, 88.52), (12.03, 88.66)])
warm = lambda i: ("floor_pale", 6, 0, 1) if i % 10 in (3, 6) else ("floor_a", 4+i % 2, .36, 1)
B.skin([pane(i, 11.45, 89.55, 94.2, *warm(i)) for i in range(N)]); bars(11.45, 89.5, 94.3)
B.loft("alu", ROUND, [(11.40, 94.1), (11.80, 94.25), (11.80, 94.96)]); B.loft("deck", ROUND, [(11.80, 94.96), (8.6, 95.0)]); L.loft(None, ROUND, [(11.46, 94.05), (11.78, 94.16)])
rail = 11.35; B.skin([pane(i, rail, 94.95, 96.25, "floor_pale", 5+i % 4, .12, .62) for i in range(N)]); B.loft("steel", ROUND, [(rail, 96.22), (rail+.08, 96.33)]); B.skin([([(*at(i+1, rail-.01), 94.95), (*at(i, rail-.01), 94.95), (*at(i, rail-.01), 96.25), (*at(i+1, rail-.01), 96.25)], pane(0, 1, 0, 1, "floor_pale", 6, .12, .62)[1]) for i in range(N)])
B.skin([pane(i, 8.7, 94.95, 99.75, *warm(i+5)) for i in range(N)]); bars(8.7, 94.95, 99.8, 2)
B.loft("alu", ROUND, [(8.65, 99.55), (9.35, 99.75), (9.35, 100.55)], cap="alu"); L.loft(None, ROUND, [(9.10, 99.60), (9.34, 99.69)])
B.loft("pad", ROUND, [(8.25, 100.5), (8.25, 100.62)], cap="pad")
B.loft("mark", circle(32), [(5.0, 100.6), (5.0, 100.66), (4.45, 100.66)]); [B.block("mark", lo, hi) for lo, hi in (((-1.65, -1.9, 100.6), (-1.05, 1.9, 100.66)), ((1.05, -1.9, 100.6), (1.65, 1.9, 100.66)), ((-1.06, -.3, 100.6), (1.06, .3, 100.66)))]
H.loft(None, circle(18), [(8.7, 100.53), (8.9, 100.53)])               # hidden under the edge: keeps the lamps together
for i in range(18): x, y = at(i, 8.8, 18); H.block(None, (x-.17, y-.17, 100.5), (x+.17, y+.17, 100.8))
# ---------------------------------------------------------------- lobby: canopy, frames, stone piers, stone behind the lifts
B.loft("alu", ROUND, [(RS-.35, 5.22), (RS+.70, 5.30), (RS+.70, 5.78), (RS-.01, 6.12)]); L.loft(None, ROUND, [(RS+.52, 5.20), (RS+.71, 5.30)])
B.loft("bronze", ROUND, [(RS+.15, 0), (RS+.02, .22)])
def post(i, w=.11, d=.14, z1=5.3, c="bronze", r=RS, z0=0):
    """upright bar at corner i, seen from all sides"""
    p = Vector(at(i, r)); o = p.normalized(); m = Vector((-o.y, o.x)); q = [p-m*w/2-o*d/2, p-m*w/2+o*d/2, p+m*w/2+o*d/2, p+m*w/2-o*d/2]
    B.skin([([(*q[(k+1) % 4], z0), (*q[k], z0), (*q[k], z1), (*q[(k+1) % 4], z1)][::-1], B.uvs(c, [0, 1, 1, 0], [0, 0, z1-z0, z1-z0])) for k in range(4)])
STONE = (-5, 4, 15, 24); BACK = range(17, 23)
for i in STONE+tuple(BACK):
    a, b = Vector(at(i, RS+.03)), Vector(at(i+1, RS+.03)); w = (b-a).length; c, d = a*.94, b*.94; s = []
    for z0, z1 in ((0, 1.78), (1.78, 3.56), (3.56, 5.34)):
        for p, q in ((a, b),)+(((b, d), (d, c), (c, a)) if i in STONE else ()): u = (q-p).length; s.append(([(*p, z0), (*q, z0), (*q, z1), (*p, z1)], B.uvs("wall", [0, u, u, 0], [0, 0, z1-z0, z1-z0])))
    B.skin(s)
    for k in ((i-.06, i+1.06) if i in STONE else ()): x, y = at(k, RS-.02); R.block("lit", (x-.04, y-.04, .04), (x+.04, y+.04, 5.2), "bt")      # warm light along the piers
for i in range(-23, 17):
    if any(i % N in (s % N, (s+1) % N) for s in STONE) or i % N in range(18, 23) or i in (-1, 0, 1): continue
    post(i, *((.36, .34) if i in (-2, 2) else (.11, .14)))
[post(i, .12, .16, 2.95) for i in (-1, 1)]; post(0, .10, .14, 2.95); B.block("frame", (-.75, RS-.06, 0), (.75, RS+.10, 2.5), "bf")
for a, b in ((-2, -1), (-1, 0), (0, 1), (1, 2)): p, q = Vector(at(a, RS+.10)), Vector(at(b, RS+.10)); B.skin([([(*p, 2.86), (*q, 2.86), (*q, 3.10), (*p, 3.10)], B.uvs("bronze", [0, 1, 1, 0], [0, 0, 1, 1])) ])
for s in (-1, 1): B.block("steel", (min(s*.03, s*.10), -RS-.14, .95), (max(s*.03, s*.10), -RS+.02, 2.2), "bt")
# inside
top = 5.24; R.skin([([(*c, .055) for c in ROUND(RS-.05)], R.uvs("floor", [c[0] for c in ROUND(RS)], [c[1] for c in ROUND(RS)]))]); R.skin([([(*c, top) for c in ROUND(RS-.10)[::-1]], R.uvs("ceiling", [c[0] for c in ROUND(RS)], [c[1] for c in ROUND(RS)]))])
R.block("plaster", (-5.2, 2.4, .04), (5.2, 8.5, top+.02), "bt"); R.block("floor", (-1.7, 2.28, .04), (1.7, 2.42, top+.02), "bkt")                      # warm core, marble in the middle, slats left and right
for s in (-1, 1):
    a, b = sorted((s*1.95, s*4.9)); R.block("slats", (a, 2.31, .04), (b, 2.42, 4.6), "bk"); R.block("lit", (a, 2.26, 4.55), (b, 2.42, 4.65), "klr")
    a, b = sorted((s*5.18, s*5.27)); [R.block("silver", (a, y, .04), (b, y+1.2, 2.6), "b"+"rl"[s > 0]) for y in (3.4, 5.4)]
    R.block("grey", (*sorted((s*3.3, s*5.5)),)[:1]+(-.9, .04), (max(s*3.3, s*5.5), 0, .46), "b"); R.block("grey", (min(s*3.3, s*5.5), -.2, .4), (max(s*3.3, s*5.5), .1, .95), "bk")
    R.block("grey", (min(s*6.5, s*7.4), -2.6, .04), (max(s*6.5, s*7.4), -.6, .46), "b"); R.block("grey", (min(s*7.2, s*7.5), -2.6, .4), (max(s*7.2, s*7.5), -.6, .95), "b")
    r = Room(t, 0, -8, 8, -8, 8, .05, top, 0); r.cyl("white", s*4.9, -2.1, 0, .42, .5, .5, 8)
def plant(x, y, h, n=3):
    w = h*.13; R.block("white", (x-w, y-w, .04), (x+w, y+w, h*.32), "b"); R.cyl("wood", (x, y, h*.31), (x, y, h*.72), .05, 3)
    for c, dx, dy, q, k in (("leaf2", 0, 0, .78, .25), ("leaf", .14, -.08, .62, .21), ("leaf2", -.14, .05, .60, .19))[:n]: k *= h; R.turned(c, [(0, -k*.6), (k*.8, -k*.1), (k*.5, k*.55), (0, k*.85)], (x+dx*h, y+dy*h, h*q), 6)
for s in (-1, 1): plant(s*4.5, -7.5, 3.1); plant(s*8.2, -3.9, 2.7); plant(s*8.4, 2.6, 2.7, 2); plant(s*7.0, 6.0, 2.7, 2)
R.block("white", (-1.7, -.9, .04), (1.7, -.1, 1.06), "b"); R.block("gold", (-1.76, -.96, 1.02), (1.76, -.04, 1.10), "k"); R.block("dark", (-.5, -.5, 1.08), (.1, -.44, 1.5), "b")
move = lambda r: [(x, y-3.0) for x, y in circle(20)(r)]
R.loft("lit", move, [(1.9, top+.03), (1.9, 4.85), (2.25, 4.85), (2.25, top+.03)]); R.loft("lit", move, [(4.2, top+.03), (4.2, top-.05), (4.38, top-.05)])
def tie(points, w):
    """hidden strip that keeps the light rings together: inside the bar on the right side, the canopy and the decks"""
    L.skin([([(a, -w, z), (a, w, z), (b, w, y), (b, -w, y)], [(.5, .5)]*4) for (a, z), (b, y) in zip(points, points[1:])])
tie([(RS+.62, 5.20), (RS+.05, 5.6), (RS+.05, 87.6), (11.3, 88.9), (11.5, 89.3), (11.5, 94.5), (8.76, 94.9), (8.76, 99.85), (9.25, 99.6)], .02); tie([(11.2, 89.1), (11.97, 88.55)], .012)
class Thick(quick._Solid):
    """hidden links must not run through flat panels (windows, floors): they would show on them"""
    def __init__(self, *a):
        super().__init__(*a); q = np.array(self.p); self.convex = self.convex and np.linalg.svd(q-q.mean(0), compute_uv=False)[-1] > .01
quick._Solid = Thick
t.finish(.05, H)
