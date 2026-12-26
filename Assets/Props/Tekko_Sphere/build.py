# Tekko gas sphere after Maaz's picture: weathered steel sphere on six legs with braces, a platform round the middle and a small one on top (yellow railings),
# a two-flight yellow stair on the +x side, lamps on poles, a red lamp on the top nozzle (beacon colour of Tekko_Sheet: the list has no Beacon part for the sphere).
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Tekko"))
from tekko import *
tekko_sheet(); B, L = Plant("Body"), Plant("Lamps")
ZC, R, N = 7.0, 4.6, 16                                               # middle and radius of the sphere, facets round
lat = [-75, -55, -35, -15, 10, 30, 50, 70]
rows = [(R*cos(radians(a)), ZC+R*sin(radians(a))) for a in lat]
B.drum([rows[0]]+[(r, z, "sheet") for r, z in rows[1:]], N)
for r, z in (rows[0], rows[-1]): p = B.circle(r, z, N); B.skin([(p if z > ZC else p[::-1], B.uvs("sheet", [c[0] for c in p], [c[1] for c in p]))])    # flat caps
B.cyl("iron", (0, 0, rows[0][1]+.05), (0, 0, .9), .35, 8)             # outlet under the sphere
# ---- platforms
ZD = 8.2; B.deck(4.40, 5.85, ZD, N, step=2)                           # round the middle
ZT = 11.05; B.deck(2.20, 2.95, ZT, 12, step=2)                        # on top
B.cyl("iron", (0, 0, rows[-1][1]-.05), (0, 0, 12.95), .45, 8); B.cyl("beacon", (0, 0, 12.93), (0, 0, 13.42), .22, 8)     # nozzle, red lamp
# ---- legs, feet, braces
legs = [(4.4*cos(radians(30+60*k)), 4.4*sin(radians(30+60*k))) for k in range(6)]
for x, y in legs: B.cyl("iron", (x, y, .40), (x, y, 7.4), .24, 8); B.block("concrete", (x-.45, y-.45, 0), (x+.45, y+.45, .45), "b")
for k in range(6): (x0, y0), (x1, y1) = legs[k], legs[(k+1) % 6]; B.beam("girder", (x0, y0, .9), (x1, y1, 4.6), .12)
# ---- two-flight stair on the +x side: ground -> landing -> middle platform
SX = 5.20
def flight(a, b):
    a, b = Vector(a), Vector(b); B.beam("roofing", a, b, 1.0, .10)
    for s in (-.48, .48):
        B.beam("ochre", a+Vector((s, 0, 1.0)), b+Vector((s, 0, 1.0)), .06)
        for t in (0, .5, 1): p = a+(b-a)*t; B.post("ochre", p.x+s, p.y, p.z-.02, p.z+1.04, .06)
flight((SX, 2.6, .05), (SX, -2.4, 4.15)); B.block("roofing", (SX-.5, -3.6, 4.05), (SX+.5, -2.3, 4.20), ""); B.post("girder", SX, -3.0, 0, 4.06, .16)
flight((SX, -3.5, 4.15), (SX, 1.05, ZD-.02))
# ---- lamps on poles
for a, r, z in [(45, 5.6, ZD), (135, 5.6, ZD), (225, 5.6, ZD), (315, 5.6, ZD), (60, 2.75, ZT), (240, 2.75, ZT)]:
    x, y = r*cos(radians(a)), r*sin(radians(a)); B.post("ochre", x, y, z-.02, z+1.55, .08); L.box(None, (x-.12, y-.12, z+1.52), (x+.12, y+.12, z+1.74))
n = sum(len(f)-2 for p in (B, L) for f in p.f); assert n <= 1400, n
finish(B, L)
