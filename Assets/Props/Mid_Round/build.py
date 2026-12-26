# Midtown round tower after Maaz's picture: dark blue glass with round corners, silver rings, silver canopy band, high glass lobby with real furniture.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Midtown"))
from midtown import *
t = Tower(); B, R, L = t.body, t.rooms, t.light
H, CR, LOW, FLOOR, N, TOP = 7.54, 3.2, 6.0, 3.6, 12, 50.4               # half width of the glass, corner radius, lobby, floors
S, YB = H-CR, 3.7; path = rounded(H, H, CR); bays = ([6]+[1]*4)*4; ROOF = LOW+N*FLOOR

# ---- tower: windows, bars, silver lines, a ring at every fourth floor
B.glass(path, bays, LOW, FLOOR, N, ["floor_b", "floor_a", "floor_c"], 5); B.mullions(path, bays, LOW-.1, ROOF)
for i in range(1, N): z = LOW+i*FLOOR; ring(B, path, z) if i % 4 == 0 else floor_line(B, path, z); i % 4 == 0 and glow_line(L, path, z-.30)
B.loft("alu", path, [(-.02, ROOF-.1), (.22, ROOF+.05), (.22, ROOF+.70), (-.15, ROOF+.88), (-1.0, ROOF+.88)]); B.loft("alu", path, [(-.95, ROOF+.86), (-.95, TOP)], cap="roof"); glow_line(L, path, ROOF-.04)
# ---- canopy band over the lobby
B.loft("alu", path, [(-.30, 5.08), (.30, 5.08), (.30, 5.78), (.0, 6.04)]); L.loft(None, path, [(.10, 5.06), (.20, 5.06), (.20, 5.10)])

# ---- lobby: stone at the back, stone piers, dark frames; the windows are open frames
def part_of(o): f = [c for c in path(o) if c[1] > YB]; return [(H+o, YB)]+sorted([c for c in f if c[0] > 0], key=lambda c: c[1])+sorted([c for c in f if c[0] < 0], key=lambda c: -c[1])+[(-H-o, YB)]
for i in range(3): B.loft("wall", part_of, [(0, i*1.72), (0, (i+1)*1.72)], closed=False)
def post(x, y, w=.10, z1=5.12, colour="frame"): B.block(colour, (x-w/2, y-w/2, 0), (x+w/2, y+w/2, z1), "bt")
def pier(x0, x1, y0, y1):
    for i in range(3): B.block("wall", (x0, y0, i*1.72), (x1, y1, (i+1)*1.72), "bt")
for s in (-1, 1):
    a, b = sorted((s*(S-.75), s*(S+.15))); pier(a, b, -H-.03, -H+.45); a, b = sorted((s*(H+.03), s*(H-.45))); pier(a, b, -S-.15, -S+.75)
    for k in (1, 2, 3): c = path(0)[1+k]; post(s*c[0], c[1])
    for y in (-1.6, .2, 2.0): post(s*H, y)
    post(s*H, YB-.03, .16); post(s*1.62, -H, .16); post(s*2.6, -H, .08)
    for x in (.06, .80, 1.50): post(s*x, -H, .07, 3.4)
    B.block("steel", (s*.20-.025, -H-.12, .9), (s*.20+.025, -H-.05, 2.3), ""); B.block("frame", (min(s*.05, s*.22), -H-.075, 1.0), (max(s*.05, s*.22), -H+.01, 1.06), "")
B.block("frame", (-1.65, -H-.10, 3.36), (1.65, -H+.08, 3.56), ""); B.block("frame", (-3.62, -H-.05, .0), (3.62, -H+.05, .06), "b")
B.block("frame", (-1.0, H-.02, 0), (1.0, H+.05, 2.5), "bf")
B.loft("frame", lambda o: [c for c in path(o)], [(.06, 0), (.06, .045), (-.10, .045)])

# ---- the lobby room
def inner(o): f = [c for c in path(o) if c[1] < 0]; return [(-H-o, YB)]+sorted([c for c in f if c[0] < 0], key=lambda c: -c[1])+sorted([c for c in f if c[0] > 0], key=lambda c: c[1])+[(H+o, YB)]
R.prism("floor", inner(-.06), .004, .055, "z"); R.prism("ceiling", inner(-.20), 5.02, 5.10, "z")
R.block("plaster", (-H+.1, YB-.08, .04), (H-.1, YB+.02, 5.05), "bk")
r = t.room(-6.8, 6.8, -H+.4, YB-.08, .055, 5.02)
R.block("slats", (-2.9, r.y1-.10, .05), (2.9, r.y1+.02, 4.5), "bk"); r.b("lit", -2.9, r.y1-.14, 4.5, 2.9, r.y1, 4.58); r.desk(0, r.y1-1.7, 3.4); r.b("lit", -1.6, r.y1-2.08, .16, 1.6, r.y1-2.03, .22)
for s in (-1, 1):                                                        # lifts, sofas, plants, lit edges of the piers
    for q in (3.9, 5.5): r.b("dark", s*q-.62, r.y1-.07, 0, s*q+.62, r.y1+.02, 2.75); [r.b("silver", s*q+k-.24, r.y1-.10, 0, s*q+k+.24, r.y1, 2.55) for k in (-.255, .255)]
    r.sofa(s*4.2, -2.6, "grey", 2.3); r.table(s*4.2, -3.9, "white", .5, .40); r.plant(s*5.3, -4.9, 2.6); r.plant(s*2.6, -6.4, 2.4)
    R.box("lit", (s*(S-.82), -H+.12, .05), (s*(S-.76), -H+.22, 5.04)); R.box("lit", (s*(H-.22), -S+.76, .05), (s*(H-.12), -S+.82, 5.04))
R.ring("lampshade", (0, -3.0, 4.6), 1.7, .16, 14); [R.block("gold", (x-.02, y-.02, 4.6), (x+.02, y+.02, 5.04), "bt") for x, y in ((1.7, -3.0), (-1.7, -3.0))]
t.finish()
