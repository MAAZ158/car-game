# Nishi used car lot office after the owner's picture: corrugated walls, glass front, wide flat roof edge with a blank lit band. Real room: a small office.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Nishi"))
from nishi import *
nishi_sheet(); inside(); B, G, R, L = Plant("Body"), Plant("Glass"), Plant("Rooms"), Plant("Lamps")
texture("Nishi_UsedCars_Glass.png", 32, lambda a, b: np.dstack([np.full(a.shape, .78), np.full(a.shape, .86), np.full(a.shape, .90), np.full(a.shape, .16)]))
X, YF, YB = 6.95, -3.75, 3.95; H = House(B, -X, X, YF, YB)
G0, BASE, SEAM, TOP = .12, .45, 2.4, 4.35                               # floor, plinth, sheet joint, wall top
GL, GR, GH = -4.55, 4.35, 3.35                                          # glass front from GL to GR, its height
EX, EY0, EY1, E0, E1 = 7.28, -4.20, 4.20, 4.25, 5.60                    # roof edge
# ================================================================ slab, walls
B.block("concrete", (-X-.15, YF-.45, 0), (X+.15, YB+.15, G0))
for a, b in ((-X, GL), (GR, X)):
    H.box("f", "concrete", a, b, -.06, .06, 0, BASE, "b"); H.wall("f", "corr_cream", a, b, BASE-.02, SEAM); H.wall("f", "corr_cream", a, b, SEAM, TOP)
H.wall("f", "corr_cream", GL, GR, GH+.12, TOP); H.box("f", "concrete", GL, GR, -.06, .06, 0, BASE, "b")
for f, (a, b) in (("k", (-X, X)), ("l", (YF, YB)), ("r", (YF, YB))):
    H.box(f, "concrete", a-(.06 if f in "lr" else 0), b+(.06 if f in "lr" else 0), -.06, .06, 0, BASE, "b"); H.wall(f, "corr_cream", a, b, BASE-.02, SEAM); H.wall(f, "corr_cream", a, b, SEAM, TOP)
# ================================================================ glass front with a double door
G.block(None, (GL, YF-.03, BASE), (GR, YF+.03, GH+.02), "")
for x in (GL, -2.6, -.85, -.05, .75, 2.5, GR): H.box("f", "zinc", x-.05, x+.05, -.06, .06, BASE, GH+.12, "b")
for z in (BASE, 2.7, GH+.06): H.box("f", "zinc", GL, GR, -.07, .07, z-.05, z+.06, "")
H.box("f", "iron", -.2, -.08, .04, .10, 1.0, 1.6, ""); H.box("f", "iron", -.02, .1, .04, .10, 1.0, 1.6, "")       # door handles
B.block("concrete", (-1.3, YF-.45, G0-.02), (1.1, YF+.02, BASE-.02), "b")                                                # step
# ================================================================ wide flat roof edge with the blank lit band, roof
B.block("paint_yellow", (-EX, EY0, E0), (EX, EY0+.35, E1), ""); B.block("paint_yellow", (-EX, EY1-.35, E0), (EX, EY1, E1), "")
for s in (-1, 1): B.block("paint_yellow", (min(s*EX, s*(EX-.35)), EY0+.33, E0), (max(s*EX, s*(EX-.35)), EY1-.33, E1), "")
B.block("concrete", (-EX+.3, EY0+.3, 4.9), (EX-.3, EY1-.3, 5.12), "b")                                                    # roof
B.block("wooddark", (-4.6, EY0-.05, 4.52), (2.4, EY0+.02, 5.36), "k"); B.skin([flat(B, "signlit", [(-4.52, EY0-.054, 4.60), (2.32, EY0-.054, 4.60), (2.32, EY0-.054, 5.28), (-4.52, EY0-.054, 5.28)])])   # blank lit band
B.block("steel_dk", (-EX+.05, EY0-.02, E0-.06), (EX-.05, EY1+.02, E0+.02), "t")                                          # underside
for x, y in ((-5.2, 2.6), (3.9, 1.6)): B.block("ac", (x-.55, y-.45, 5.1), (x+.55, y+.45, 5.55), "b")
B.block("zinc", (4.6, 2.4, 5.1), (5.4, 3.2, 5.42), "b")
# ================================================================ wall units, meters, pipes, doors, windows
H.ac("f", -5.9, G0+.05, .95, .66, .34, .04, False); H.meter("f", -6.4, 1.6, .32, .5); H.pipe("f", [(-6.75, .3), (-6.75, 4.2)], .05); H.pipe("f", [(6.75, .3), (6.75, 4.2)], .05)
for a in (-3.6, 1.8): H.box("k", "frame", a-1.05, a+1.05, -.04, .05, 3.25, 3.85, "w"); H.wall("k", "win_off", a-1.0, a+1.0, 3.3, 3.8, o=.052)
H.box("k", "frame", 3.4, 4.6, -.01, .12, G0-.02, 2.35, "wb"); H.box("k", "doorgrey", 3.5, 4.5, .10, .135, G0, 2.25, "wb"); H.lamp("k", 4.0, 2.55)
H.ac("k", -4.4, G0+.05, .95, .66, .34, .04, False); H.ac("k", -3.3, G0+.05, .95, .66, .34, .04, False); H.meter("k", -1.6, 2.2); H.meter("k", 1.0, 1.4, .36, .5)
H.pipe("k", [(-1.6, 2.9), (-1.6, 3.6), (2.8, 3.6)]); H.pipe("k", [(-.8, .3), (-.8, 2.0)], .04); H.pipe("k", [(6.7, .3), (6.7, 4.2)], .05)
H.box("r", "frame", -.95, .95, -.04, .05, 1.35, 2.75, "w"); H.wall("r", "win_off", -.9, .9, 1.4, 2.7, o=.052)
H.meter("r", -2.6, 2.6, .32, .48); H.meter("r", -1.9, 1.6, .32, .48); H.pipe("r", [(-2.6, 3.1), (-2.6, 3.7), (2.8, 3.7), (2.8, .3)]); H.ac("r", 3.2, G0+.05, .7, .7, .3, .04, False)
H.box("l", "frame", 1.6, 2.8, -.01, .12, G0-.02, 2.35, "wb"); H.box("l", "doorgrey", 1.7, 2.7, .10, .135, G0, 2.25, "wb"); H.lamp("l", 2.2, 2.55)
H.meter("l", -2.4, 2.6, .32, .48); H.meter("l", -1.7, 2.0, .32, .48); H.pipe("l", [(-2.4, 3.1), (-2.4, 3.6), (1.2, 3.6), (1.2, 2.2), (.4, 2.2), (.4, .3)]); H.ac("l", -3.0, G0+.05, .7, .7, .3, .04, False)
# ================================================================ inside: the office
IX, I0, I1, CE = X-.12, YF+.12, YB-.12, 3.70
FL = G0+.006
low = lambda a, b: B.sheet("plaster_cream", a, b, G0-.02, CE)
B.skin([low((-IX, I1), (IX, I1)), low((IX, I1), (IX, I0)), low((-IX, I0), (-IX, I1))])
B.skin([B.sheet("plaster_cream", (b, I0), (a, I0), z0, CE, v=(z0/CE, 1)) for a, b, z0 in ((-IX, GL, G0-.02), (GR, IX, G0-.02), (GL, GR, GH+.1))])
R.block("wood", (-IX, I0, G0-.02), (IX, I1, FL), "b")                  # floor
R.block("cream", (-IX, I0, CE), (IX, I1, CE+.06), "t")                 # ceiling
for x in (-4.0, 0, 4.0):
    R.block("grey", (x-.1, I0, G0-.02), (x+.1, I0+.25, CE+.02), "")     # posts behind the glass, tie floor and ceiling
    for y in (-1.2, 1.8): L.block(None, (x-.7, y-.12, CE-.05), (x+.7, y+.12, CE+.001), "t")
def bx(c, x0, x1, y0, y1, z0, z1, skip="b"): R.block(c, (x0, y0, FL+z0-(.03 if z0 == 0 else 0)), (x1, y1, FL+z1), skip)
bx("wood", -4.2, -2.4, -1.2, -.4, .72, .78, ""); [bx("dark", x-.04, x+.04, -1.15, -.45, 0, .74, "bt") for x in (-4.1, -2.5)]                # desk
bx("black", -3.7, -3.1, -1.12, -1.08, .78, 1.15, ""); bx("black", -3.45, -3.35, -1.1, -.95, .76, .8, ""); bx("cream", -2.9, -2.5, -1.0, -.7, .78, .82, "")   # screen, paper
bx("black", -3.62, -3.18, -.25, .2, .42, .5, ""); bx("black", -3.62, -3.18, .14, .22, .5, .98, ""); bx("black", -3.44, -3.36, -.06, .06, 0, .44, "bt")      # chair
bx("black", -5.6, -4.9, -.1, .5, .42, .5, ""); bx("black", -5.6, -4.9, -.18, -.1, .5, .95, ""); bx("black", -5.3, -5.2, .15, .25, 0, .44, "bt")           # visitor chair
bx("grey", -6.7, -6.2, -1.6, -.2, 0, 1.9, "b"); bx("dark", -6.72, -6.18, -1.0, -.98, .1, 1.8, "")                                                      # cabinet
R.block("cream", (-2.9, I1-.035, G0-.02), (1.1, I1-.005, CE+.02), ""); bx("wood", -2.6, -1.0, I1-.06, I1+.01, 1.2, 2.2, "k")                                                                                                     # key board
for i in range(5):
    for j in range(3): bx(("silver", "red", "blue", "silver", "yellow")[(i+j) % 5], -2.45+i*.3, -2.37+i*.3, I1-.1, I1-.05, 1.35+j*.3, 1.48+j*.3, "")
bx("cognac", -.4, .8, I1-.06, I1+.01, 1.4, 2.3, "k"); bx("cream", -.3, .7, I1-.08, I1-.05, 1.5, 2.2, "")                                                 # picture
for x0, x1 in ((1.6, 3.8), (4.4, 6.6)):                                                                                                                  # sofas
    bx("grey", x0, x1, I1-1.0, I1-.2, 0, .45, "b"); bx("grey", x0, x1, I1-.4, I1-.12, .45, .95, ""); [bx("grey", x, x+.22, I1-1.0, I1-.2, .45, .7, "") for x in (x0, x1-.22)]
bx("wood", 2.6, 5.6, .4, 1.2, .38, .44, ""); [bx("dark", x-.04, x+.04, .45, 1.15, 0, .4, "bt") for x in (2.7, 5.5)]                                      # coffee table
bx("cream", 3.6, 3.9, .7, .9, .44, .52, "")
for x, y in ((6.4, -2.9), (1.2, I1-.5), (-6.4, I1-.5)): bx("dark", x-.2, x+.2, y-.2, y+.2, 0, .42, "b"); bx("leaf", x-.34, x+.34, y-.34, y+.34, .4, .95, ""); bx("leaf2", x-.22, x+.22, y-.22, y+.22, .93, 1.3, "b")   # plants
bx("white", 5.4, 6.6, -3.2, -2.6, 0, 1.0, "b")                                                                                                            # water machine stand
finish(B, G, R, L, clear=(G,)); print("BUILT parts", [sum(len(f)-2 for f in p.f) for p in (B, G, R, L)])
