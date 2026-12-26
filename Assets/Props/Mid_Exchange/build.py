# Midtown exchange after Maaz's picture: low rounded building, high glass lobby with marble piers and real furniture, a light band all round,
# two floors of dark blue glass with silver rings. Stone only behind the lifts at the back (MIDTOWN_BUILDINGS.md: stone at the back).
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Midtown"))
from midtown import *
t = Tower(); B, R, L = t.body, t.rooms, t.light
W, D, CR, LOW, FLOOR = 16.50, 11.46, 9.0, 7.0, 5.9; ROOF = LOW+2*FLOOR           # half width and depth of the glass, corner radius, lobby, two floors
path = rounded(W, D, CR, 6); bays = ([10]+[2]*6+[3]+[2]*6)*2; SW = W-CR      # straight front from -SW to SW

# ---- the two glass floors, silver rings, roof edge
B.glass(path, bays, LOW, FLOOR, 2, ["floor_b", "floor_c"], 41); B.mullions(path, bays, LOW-.1, ROOF-.2)
ring(B, path, LOW+FLOOR); B.loft("alu", path, [(-.02, ROOF-.12), (.20, ROOF+.05), (.20, ROOF+.80)], cap="roof"); glow_line(L, path, ROOF-.06)

# ---- lobby: light band all round over it, open frames, marble piers, double door in the middle of the front
c0 = LOW-.92; top = LOW-.98
B.loft("alu", path, [(-.30, c0), (.30, c0), (.30, LOW-.22), (.0, LOW+.04)]); L.loft(None, path, [(.10, c0-.02), (.20, c0-.02), (.20, c0+.02)])
B.loft("frame", path, [(.06, 0), (-.10, .05)])
P = path(0); P = P+[P[0]]; seg = [(Vector(a), Vector(b)) for a, b in zip(P[:-1], P[1:])]; total = sum((b-a).length for a, b in seg)
piers = [(-SW+.6, -D), (-2.9, -D), (2.9, -D), (SW-.6, -D)]                   # marble piers on the front, as in the picture
def post(x, y, w=.10, z1=c0): B.block("frame", (x-w/2, y-w/2, 0), (x+w/2, y+w/2, z1), "bt")
k, n = 0., max(8, int(total/1.7))
for i in range(n):                                                          # a frame every 1.7 m round the lobby
    d = total*i/n
    for a, b in seg:
        l = (b-a).length
        if d <= l: q = a+(b-a)*(d/l); break
        d -= l
    if (q.y < -D+.2 and abs(q.x) < 1.9) or any(abs(q.x-x) < .7 and abs(q.y-y) < .3 for x, y in piers) or (q.y > D-.2 and abs(q.x) < SW-.5): continue
    post(q.x, q.y)
for x, y in piers:
    for i in range(3): B.block("wall", (x-.45, y-.03, i*c0/3), (x+.45, y+.45, (i+1)*c0/3), "bt")
for i in range(3): B.block("wall", (-SW, D-.45, i*c0/3), (SW, D+.03, (i+1)*c0/3), "bt")    # stone at the back, behind the lifts
for s in (-1, 1):
    post(s*1.62, -D, .16); post(s*.06, -D, .08, 3.4); post(s*.84, -D, .07, 3.4)
    B.block("steel", (s*.20-.025, -D-.12, .9), (s*.20+.025, -D-.05, 2.3), "k"); B.block("frame", (min(s*.05, s*.22), -D-.075, 1.0), (max(s*.05, s*.22), -D+.01, 1.06), "k")
B.block("frame", (-1.65, -D-.10, 3.36), (1.65, -D+.08, 3.56), "k")

# ---- the lobby room: reception, lifts, sofas, plants, ring lamp, lit edges of the piers
R.prism("floor", path(-.06), .004, .055, "z"); R.prism("ceiling", path(-.20), top, top+.08, "z"); R.block("plaster", (-SW+.1, D-.55, .04), (SW-.1, D-.45, top+.03), "bkt")
r = t.room(-W+1, W-1, -D+.4, D-.55, .055, top); y = r.y1
R.block("slats", (-2.9, y-.10, .05), (2.9, y+.02, top-.5), "bk"); r.b("lit", -2.9, y-.14, top-.5, 2.9, y, top-.42); r.desk(0, y-1.7, 3.4); r.b("lit", -1.6, y-2.08, .16, 1.6, y-2.03, .22)
for s in (-1, 1):
    for q in (4.3, 5.9): r.b("dark", s*q-.66, y-.07, 0, s*q+.66, y+.02, 2.75); [r.b("silver", s*q+k-.27, y-.10, 0, s*q+k+.27, y, 2.55) for k in (-.285, .285)]
    for x in (6.0, 11.5): r.sofa(s*x, -2.0, "grey", 2.3); r.table(s*x, -3.3, "white", .5, .40)
    for x, yy in ((1.5, -D+1.2), (4.4, -D+1.2), (8.6, -D+1.2), (12.4, -8.4)): r.plant(s*x, yy, 2.4)
    for x in (2.9, SW-.6): R.box("lit", (s*x-.03, -D+.48, .05), (s*x+.03, -D+.56, top+.02))
R.ring("lampshade", (0, -3.5, top-.42), 1.9, .16, 12); [R.block("gold", (x-.02, -3.52, top-.42), (x+.02, -3.48, top+.02), "bt") for x in (1.9, -1.9)]
t.finish()
