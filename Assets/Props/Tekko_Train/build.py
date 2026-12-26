# Tekko train after Maaz's picture. Length along X, wheels at the foot, no rails.
# V1: worn freight engine, faded red with a cream band, long hood, cab near one end, yellow railings, warm lamps, red beacon on the cab.
# V2: open rusty hopper wagon with sloped ends, ribs, heaped with dark ore.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
colours(red=(132, 52, 40), cream=(214, 196, 158), rust=(118, 62, 40), dark=(38, 36, 34, "metal"), steel=(84, 82, 78, "metal"),
        yellow=(206, 160, 40), glass=(24, 28, 34, "gloss"), ore=(44, 42, 40, "concrete"), ore2=(64, 60, 56, "concrete"))
B, L, K = Piece("Body"), Piece("Lamps"), Piece("Beacon")
V1 = VARIANT == 1
HX = 5.60 if V1 else 5.18; HY = 1.455 if V1 else 1.40; DECK = 1.50 if V1 else 1.45

def bogie(x, sides):                                                  # two axles, wheels inside a dark side frame
    for dx in (-.95, .95):
        for y in (-1.0, 1.0): B.cyl("steel", (x+dx, y-.07, .52), (x+dx, y+.07, .52), .52, sides)
        B.cyl("dark", (x+dx, -1.02, .52), (x+dx, 1.02, .52), .09, 6)
    for y in (-1.13, 1.13): B.box("dark", (x-1.55, y-.06, .35), (x+1.55, y+.06, .95))
    B.box("dark", (x-.45, -1.1, .80), (x+.45, 1.1, DECK-.30+.02))
def ends():                                                           # couplers and buffers at both ends
    for s in (-1, 1):
        B.box("dark", (s*(HX-.40), -.18, .85), (s*HX, .18, 1.15)); B.box("dark", (s*(HX-.55), -HY+.15, DECK-.50), (s*(HX-.25), HY-.15, DECK-.28))
        for y in (-.85, .85): B.cyl("dark", (s*(HX-.30), y, 1.00), (s*(HX-.02), y, 1.00), .14, 6)

if V1:
    for x in (-3.55, 3.55): bogie(x, 10)
    ends(); B.box("dark", (-HX+.25, -HY+.06, DECK-.30), (HX-.25, HY-.06, DECK)); B.box("yellow", (-HX+.25, -HY+.04, DECK-.12), (HX-.25, HY-.04, DECK-.04))   # frame with a yellow edge
    B.box("dark", (-1.8, -1.0, .62), (1.8, 1.0, DECK-.29))            # fuel tank
    def banded(x0, x1, hy, z0, z1, band=(2.70, 3.25)):                # red body with the cream band
        B.box("red", (x0, -hy, z0), (x1, hy, band[0]+.01)); B.box("cream", (x0-.01, -hy-.01, band[0]), (x1+.01, hy+.01, band[1])); B.box("red", (x0, -hy, band[1]-.01), (x1, hy, z1))
    banded(-5.05, 1.55, 1.05, DECK-.02, 4.15)                         # long hood
    banded(1.50, 4.35, 1.38, DECK-.02, 5.30); B.box("red", (1.42, -1.44, 5.28), (4.43, 1.44, 5.42))       # cab and its roof
    banded(4.30, 5.15, .88, DECK-.02, 3.60)                           # short hood
    for x in (1.95, 2.75, 3.55):                                      # cab windows on both sides
        for s in (-1, 1): B.box("glass", (x-.30, s*1.38-.03, 3.55), (x+.30, s*1.38+.03, 4.75))
    for y in (-.55, .55): B.box("glass", (4.33, y-.38, 3.65), (4.38, y+.38, 4.75)); B.box("glass", (1.47, y-.38, 3.65), (1.52, y+.38, 4.75))
    for s in (-1, 1):
        B.box("dark", (-4.6, s*1.05-.03, 3.35), (-3.9, s*1.05+.03, 4.0)); B.box("dark", (-1.2, s*1.05-.03, 3.4), (-.4, s*1.05+.03, 3.8))   # vents
        for x in (-5.2, -3.4, -1.6, .2, 1.3): B.box("yellow", (x-.03, s*1.40-.03, DECK-.02), (x+.03, s*1.40+.03, DECK+1.0))                   # railing posts
        for z in (DECK+.5, DECK+.97): B.box("yellow", (-5.25, s*1.40-.03, z-.025), (1.35, s*1.40+.03, z+.025))
        for z in (DECK+.5, DECK+.97): B.box("yellow", (s*5.33-.03, -1.42, z-.025), (s*5.33+.03, 1.42, z+.025))
        for y in (-1.40, 1.40): B.box("yellow", (s*5.33-.03, y-.03, DECK-.02), (s*5.33+.03, y+.03, DECK+1.0))
    B.box("dark", (-2.9, -.45, 4.13), (-2.0, .45, 4.30)); B.box("dark", (-.9, -.35, 4.13), (-.3, .35, 4.55))                               # grille, exhaust
    for x, z in ((5.17, 3.30), (-5.07, 3.85)): s = 1 if x > 0 else -1; B.box("dark", (x-.02*s if s > 0 else x-.06, -.22, z), (x+.06 if s > 0 else x+.02, .22, z+.32)); L.box(None, (x+.05 if s > 0 else x-.08, -.16, z+.05), (x+.08 if s > 0 else x-.05, .16, z+.27))
    for s in (-1, 1):
        for y in (-1.15, 1.15): L.box(None, (s*(HX-.27)-.05, y-.09, DECK-.48), (s*(HX-.27)+.05, y+.09, DECK-.32))       # low lamps at the ends
    K.cyl(None, (3.0, 0, 5.41), (3.0, 0, 5.88), .16, 8, .12)          # red beacon on the cab roof
else:
    for x in (-3.4, 3.4): bogie(x, 8)
    ends(); B.box("dark", (-HX+.25, -HY+.06, DECK-.30), (HX-.25, HY-.06, DECK))
    B.prism("rust", [(-4.95, 4.30), (4.95, 4.30), (4.95, 2.55), (3.70, DECK-.02), (-3.70, DECK-.02), (-4.95, 2.55)], -1.36, 1.36)          # hopper with sloped ends
    for x in (-2.5, 0.0, 2.5):                                        # ribs on both sides
        for s in (-1, 1): B.box("rust", (x-.06, s*1.36-.06, DECK+.1), (x+.06, s*1.36+.06, 4.32))
    B.box("rust", (-5.0, -1.40, 4.22), (5.0, 1.40, 4.36))             # top rim
    for s in (-1, 1):
        for y in (-1.25, 1.25): B.box("yellow", (s*4.96-.03, y-.03, DECK), (s*4.96+.03, y+.03, 3.2))          # end ladders
        for z in (2.2, 3.0): B.box("yellow", (s*4.96-.025, -1.25, z-.02), (s*4.96+.025, 1.25, z+.02))
        for y in (-1.0, 1.0): L.box(None, (s*(HX-.27)-.05, y-.09, DECK-.48), (s*(HX-.27)+.05, y+.09, DECK-.32))
    K.box(None, (-5.06, .92, 3.30), (-4.94, 1.08, 3.50))             # red tail marker on the end ladder
    B.prism("ore", [(-4.85, 4.20), (4.85, 4.20), (4.4, 4.62), (2.4, 4.86), (-2.4, 4.88), (-4.4, 4.62)], -1.30, 1.30)                     # ore heap
    r = np.random.RandomState(6)
    for i in range(9):                                                # lumps on the heap
        x, y = r.uniform(-3.9, 3.9), r.uniform(-1.0, 1.0); z = float(np.interp(abs(x), [0, 2.4, 4.4, 4.85], [4.87, 4.86, 4.62, 4.20]))     # heap surface
        B.cyl("ore2" if i % 2 else "ore", (x, y, z-.10), (x, y, min(z+.15, 5.03)), r.uniform(.22, .34), 5, 0)
n = sum(len(f)-2 for p in (B, L, K) for f in p.f); assert n <= (2500 if V1 else 900), n
finish(B, L, K)
