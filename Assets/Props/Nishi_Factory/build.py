# Nishi small two-storey workshop after the owner's picture: corrugated walls, gable roof, closed roller door, office windows above, outside stairs at the right end.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Nishi"))
from nishi import *
nishi_sheet((("GreyGreen", {"corr_grey": "corr_green"}), ("Cream", {"corr_grey": "corr_cream"}))); B = Plant("Body")
X0, X1, YF, YB = -8.00, 7.05, -3.75, 3.75; H = House(B, X0, X1, YF, YB)
G0, BASE, SEAM, RIDGE = .10, .55, 3.30, 7.92                            # floor, concrete foot, between the floors, ridge
roof = lambda y: RIDGE-abs(y)*.36
EAVE = roof(YF)-.04; RF, RK, RL, RR = YF-.25, YB+.25, X0-.22, X1+.22
W = "corr_grey"
# ================================================================ slab, walls
B.block("concrete", (X0-.2, YF-.3, 0), (8.40, YB+.25, G0))
for f, (a, b) in (("f", (X0, X1)), ("k", (X0, X1)), ("l", (YF, YB)), ("r", (YF, YB))):
    e = .06 if f in "lr" else 0
    H.box(f, "concrete", a-e, b+e, -.06, .06, 0, BASE, "b"); H.wall(f, W, a, b, BASE-.02, SEAM); H.wall(f, W, a, b, SEAM, EAVE)
for f in "lr":
    for a, b in ((YF, 0), (0, YB)): H.wall(f, W, a, b, EAVE-.02, RIDGE, top=(roof(a)-.04, roof(b)-.04))
# ================================================================ front: roller door, door, meters, office windows, sign, pipe
RD0, RD1, RH = -4.30, -.30, 2.90
H.box("f", "frame", RD0-.14, RD0, -.04, .10, 0, RH+.1, "b"); H.box("f", "frame", RD1, RD1+.14, -.04, .10, 0, RH+.1, "b")
B.skin([B.sheet("roller", H.at("f", RD0, .06, 0)[:2], H.at("f", RD1, .06, 0)[:2], G0, RH, v=(0, 1))])
H.box("f", "zinc", RD0-.2, RD1+.2, -.02, .34, RH, RH+.42, "")           # roller box
H.box("f", "wooddark", -3.3, -1.3, -.02, .08, 3.55, 4.05, "w"); H.quad("f", "signface", -3.22, -1.38, .084, 3.62, 3.98)
H.box("f", "frame", .55, 1.65, -.01, .12, G0-.02, 2.35, "wb"); H.box("f", "doorgrey", .65, 1.55, .10, .135, G0, 2.25, "wb"); H.box("f", "zinc", .45, 1.75, -.01, .5, 2.45, 2.53, ""); H.lamp("f", 1.1, 2.65)
for i in range(4): H.meter("f", -7.3+i*.42, 1.3, .32, .42, .16)
H.box("f", "frame", -7.08, 2.58, -.04, .05, 4.55, 5.65, "w"); H.wall("f", "win", -7.0, 2.5, 4.62, 5.58, o=.052)         # office windows
H.pipe("f", [(-7.3, 1.68), (-7.3, 3.75), (3.9, 3.75), (3.9, 2.4)]); H.pipe("f", [(5.2, .05), (5.2, 6.0)], .05); H.meter("f", 5.6, 1.7, .32, .48)
H.ac("f", -8.05+.6, 4.6, .9, .62, .32, .05)
# ================================================================ back: windows on both floors, door, wall units, pipes
for a in (-6.0, 3.8): H.box("k", "frame", a-.95, a+.95, -.04, .05, 4.65, 5.55, "w"); H.wall("k", "win_off", a-.9, a+.9, 4.7, 5.5, o=.052)
for a in (-1.5, -.2): H.box("k", "frame", a-.36, a+.36, -.04, .05, 4.75, 5.45, "w"); H.wall("k", "win_off", a-.32, a+.32, 4.8, 5.4, o=.052)
for a in (-1.5, -.2): H.box("k", "frame", a-.36, a+.36, -.04, .05, 1.65, 2.35, "w"); H.wall("k", "win_off", a-.32, a+.32, 1.7, 2.3, o=.052)
H.box("k", "frame", 3.3, 4.7, -.04, .05, 1.5, 2.5, "w"); H.wall("k", "win_off", 3.36, 4.64, 1.56, 2.44, o=.052)
H.box("k", "frame", -5.1, -4.0, -.01, .12, G0-.02, 2.35, "wb"); H.box("k", "doorgrey", -5.0, -4.1, .10, .135, G0, 2.25, "wb"); H.lamp("k", -4.55, 2.6)
H.ac("k", 1.6, G0+.15, 1.0, .7, .36, .05, False); H.meter("k", -2.8, 1.5); H.pipe("k", [(-2.8, 2.08), (-2.8, 3.6), (2.4, 3.6), (2.4, 2.6), (3.0, 2.6)])
H.pipe("k", [(1.0, .05), (1.0, 6.2)], .05); H.pipe("k", [(6.6, .05), (6.6, 6.3)], .05)
# ================================================================ sides: windows, wall units, downpipes; stairs at the right end
for a in (-1.8, 1.8): H.box("l", "frame", a-.8, a+.8, -.04, .05, 4.75, 5.55, "w"); H.wall("l", "win_off", a-.75, a+.75, 4.8, 5.5, o=.052)
H.ac("l", 1.9, 3.7, .9, .62, .32); H.meter("l", -2.6, 1.4, .32, .5); H.pipe("l", [(3.6, .05), (3.6, 6.3)], .05); H.pipe("l", [(-3.6, .05), (-3.6, 6.3)], .05)
H.box("r", "frame", -.95, .95, -.04, .05, 4.75, 5.55, "w"); H.wall("r", "win_off", -.9, .9, 4.8, 5.5, o=.052)
H.box("r", "frame", 2.45, 3.45, -.01, .12, 3.55, 5.75, "wb"); H.box("r", "doorgrey", 2.55, 3.35, .10, .135, 3.6, 5.65, "wb"); H.box("r", "zinc", 2.35, 3.55, -.01, .5, 5.85, 5.93, ""); H.lamp("r", 2.95, 6.05)
H.ac("r", -2.5, 2.2, .9, .62, .32); H.meter("r", -.2, 1.5, .32, .5)
SX0, SX1, LZ = X1+.02, 8.36, 3.52                                       # stair: along the right wall, up to a landing in front of the upper door
B.block("steel_dk", (SX0, 1.9, LZ-.12), (SX1, YB+.05, LZ), "")          # landing
for y in (1.95, YB): B.block("steel_dk", (SX1-.1, y-.05, 0), (SX1, y+.05, LZ-.1), "b")
for x in (SX0+.05, SX1-.05): B.beam("steel_dk", (x, -3.6, G0), (x, 1.95, LZ-.06), .09, .22)
for i in range(11): y = -3.35+i*.48; z = G0+.24+i*.3; B.block("zinc", (SX0+.05, y-.14, z-.03), (SX1-.05, y+.14, z+.03), "")
B.beam("railgreen", (SX1-.03, -3.6, 1.05), (SX1-.03, 1.95, LZ+.95), .05); B.beam("railgreen", (SX1-.03, 1.95, LZ+.95), (SX1-.03, YB, LZ+.95), .05); B.beam("railgreen", (SX0, YB, LZ+.95), (SX1, YB, LZ+.95), .05)
B.block("railgreen", (SX1-.06, -3.63, 0), (SX1, -3.57, 1.08), "b")
for y in (1.95, YB-.03): B.block("railgreen", (SX1-.06, y-.03, LZ-.02), (SX1, y+.03, LZ+.98), "b")
B.block("railgreen", (SX0, YB-.06, LZ-.02), (SX0+.06, YB, LZ+.98), "b")
# ================================================================ roof, gutters, vents
for p in ([(RR, RF, roof(RF)), (RL, RF, roof(RF)), (RL, 0, RIDGE), (RR, 0, RIDGE)][::-1], [(RR, RK, roof(RK)), (RL, RK, roof(RK)), (RL, 0, RIDGE), (RR, 0, RIDGE)]): B.skin([B.slope("roofing", [p[0], p[1], p[2], p[3]])])
for y0, y1 in ((RF-.12, RF+.03), (RK-.03, RK+.12)): B.block("steel_dk", (RL, y0, roof(RF)-.18), (RR, y1, roof(RF)+.01), "")
B.beam("frame", (RL, 0, RIDGE+.02), (RR, 0, RIDGE+.02), .3, .12)
for s, x in ((-1, RL), (1, RR)): B.block("frame", (min(x, x-s*.12), RF, roof(RF)-.15), (max(x, x-s*.12), RK, roof(RF)+.02), "")
for x, y in ((-5.4, -1.4), (3.2, .9)): z = roof(y); lathe(B, "zinc", [(.13, z-.1), (.13, z+.3)], (x, y), 8); lathe(B, "zinc", [(.1, z+.26), (.22, z+.38), (.22, z+.5), (.07, 8.12)], (x, y), 8, "zinc")
for x, y in ((-2.0, -2.0), (4.4, 2.2)): z = roof(y); B.block("zinc", (x-.4, y-.4, z-.12), (x+.4, y+.4, z+.14), "b")
finish(B); print("BUILT parts", sum(len(f)-2 for f in B.f))
