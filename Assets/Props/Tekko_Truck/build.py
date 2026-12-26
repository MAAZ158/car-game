# Tekko box lorry after Maaz's picture: invented worn lorry, flat-front cab at +X, long ribbed box body, three axles, warm marker lamps.
# The list's three colour maps are three versions of the same shape: V1 red, V2 blue, V3 cream.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
colours(red=(140, 52, 42), blue=(62, 88, 120), cream=(204, 192, 164), frame=(92, 72, 56, "metal"), dark=(40, 38, 36, "metal"),
        glass=(26, 30, 36, "gloss"), tyre=(28, 27, 27), steel=(120, 120, 118, "metal"))
B, L = Piece("Body"), Piece("Lamps")
C = {1: "red", 2: "blue", 3: "cream"}[VARIANT]
# ---- wheels: front axle and a rear pair
for x, w in ((4.95, .30), (-2.55, .46), (-3.95, .46)):
    for s in (-1, 1): y = s*(1.18-w/2); B.cyl("tyre", (x, y-w/2, .52), (x, y+w/2, .52), .52, 10); B.cyl("steel", (x, s*1.19-.02, .52), (x, s*1.19+.02, .52), .24, 8)
    B.cyl("dark", (x, -.95, .52), (x, .95, .52), .08, 6); B.box("dark", (x-.35, -.60, .55), (x+.35, .60, .76))      # axle and its springs
B.box("dark", (-6.2, -.50, .74), (5.7, .50, 1.06))                    # chassis frame
for s in (-1, 1):
    B.box("dark", (-2.0, s*1.16-.04, .62), (2.9, s*1.16+.04, .74)); B.box("dark", (-2.0, s*.50, .66), (-1.95, s*1.16, .80)); B.box("dark", (2.85, s*.50, .66), (2.9, s*1.16, .80))   # side guard
    B.box("steel", (1.4, s*.50, .62), (2.6, s*.98, 1.06))             # fuel tank / battery box
    B.box("dark", (4.45, s*1.10, .95), (5.45, s*1.24, 1.12))          # front wheel arch
# ---- cab
B.box(C, (4.30, -1.22, 1.02), (6.58, 1.22, 3.22)); B.box(C, (4.45, -1.15, 3.20), (6.40, 1.15, 3.46))      # cab, visor
B.box("dark", (6.50, -1.25, .52), (6.72, 1.25, 1.06)); B.box("dark", (6.56, -.80, 1.15), (6.62, .80, 1.75))  # bumper, grille
B.box("glass", (6.56, -1.10, 2.02), (6.61, -.04, 3.0)); B.box("glass", (6.56, .04, 2.02), (6.61, 1.10, 3.0))  # windscreen
for s in (-1, 1):
    B.box("glass", (5.20, s*1.22-.03, 2.05), (6.25, s*1.22+.03, 2.95)); B.box("dark", (4.65, s*1.22-.03, 1.10), (5.05, s*1.22+.03, 1.92))   # side window, step
    B.box("dark", (6.45, s*1.20, 2.6), (6.50, s*1.28, 2.66)); B.box("dark", (6.40, s*1.24, 2.0), (6.52, s*1.30, 2.9))                   # mirror arm, mirror
    L.box(None, (6.57, s*.98-.17, 1.18), (6.68, s*.98+.17, 1.42))     # headlights
for y in (-.8, 0, .8): L.box(None, (6.30, y-.1, 3.44), (6.46, y+.1, 3.58))    # lamps on the visor
# ---- box body with ribs, rails and doors
B.box(C, (-6.52, -1.26, 1.04), (4.15, 1.26, 4.12))
for x in (-6.52, -4.4, -2.3, -.2, 1.9, 4.06):                         # upright ribs, both sides
    for s in (-1, 1): B.box("frame", (x, s*1.26-.04, 1.12), (x+.09, s*1.26+.04, 4.14))
for s in (-1, 1):
    for z in (1.12, 4.06): B.box("frame", (-6.55, s*1.26-.045, z), (4.18, s*1.26+.045, z+.08))           # top and bottom rails
B.box("frame", (-6.58, -1.30, 4.10), (4.18, 1.30, 4.18))              # roof rim
B.box("frame", (-6.58, -.04, 1.2), (-6.50, .04, 4.08)); [B.box("dark", (-6.60, y-.03, 2.0), (-6.50, y+.03, 3.6)) for y in (-.35, .35)]   # rear doors, locking bars
for s in (-1, 1):
    for x in (-5.4, -3.2, -1.0, 1.2, 3.3): L.box(None, (x-.10, s*1.27-.04, 1.20), (x+.10, s*1.27+.04, 1.36))  # side marker lamps
    for z in (1.30, 3.92): L.box(None, (-6.60, s*1.05-.12, z), (-6.50, s*1.05+.12, z+.14))                 # rear lamps
    L.box(None, (3.92, s*1.10-.10, 4.16), (4.10, s*1.10+.10, 4.20))   # front corners of the box roof
n = sum(len(f)-2 for p in (B, L) for f in p.f); assert n <= 1800, n
finish(B, L)
