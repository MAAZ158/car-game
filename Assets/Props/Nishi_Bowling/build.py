# Nishi 1970s bowling and arcade hall after the owner's picture: plaster below, red sheet above, low gable roof, glass entrance, a big pin on the roof. Real room: lobby and six lanes.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Nishi"))
from nishi import *
nishi_sheet(); inside(); B, G, R, L = Plant("Body"), Plant("Glass"), Plant("Rooms"), Plant("Lamps")
texture("Nishi_Bowling_Glass.png", 32, lambda a, b: np.dstack([np.full(a.shape, .78), np.full(a.shape, .86), np.full(a.shape, .90), np.full(a.shape, .16)]))
X, YF, YB = 18.0, -11.70, 11.00; H = House(B, -X, X, YF, YB)
G0, BASE, SEAM, RIDGE, YM = .10, .50, 4.40, 9.80, -.35                 # floor, plinth, plaster to sheet, ridge, ridge line
roof = lambda y: RIDGE-abs(y-YM)*.0969
EAVE = roof(YF)-.04; RF, RK, RX = YF-.28, YB+.28, X+.28
EN, EH = 5.5, 3.70                                                      # entrance: half width, height
# ================================================================ slab, plinth, walls
B.block("concrete", (-X-.1, YF-.9, 0), (X+.1, YB+.1, G0))
for a, b in ((-X, -EN), (EN, X)):
    H.box("f", "concrete", a, b, -.06, .06, 0, BASE, "b")
    for z0, z1 in ((BASE-.02, 2.4), (2.4, SEAM)): H.wall("f", "plaster_cream", a, b, z0, z1)
H.wall("f", "plaster_cream", -EN, EN, EH, SEAM)
for z0, z1 in ((SEAM-.02, 6.5), (6.5, EAVE)): H.wall("f", "corr_red", -X, X, z0, z1)
for f in "k":
    H.box(f, "concrete", -X, X, -.06, .06, 0, BASE, "b")
    for z0, z1 in ((BASE-.02, 2.4), (2.4, SEAM)): H.wall(f, "plaster_cream", -X, X, z0, z1)
    for z0, z1 in ((SEAM-.02, 6.5), (6.5, EAVE)): H.wall(f, "corr_red", -X, X, z0, z1)
for f in "lr":
    H.box(f, "concrete", YF-.06, YB+.06, -.06, .06, 0, BASE, "b")
    for z0, z1 in ((BASE-.02, 2.4), (2.4, SEAM)): H.wall(f, "plaster_cream", YF, YB, z0, z1)
    for z0, z1 in ((SEAM-.02, 6.5), (6.5, EAVE)): H.wall(f, "corr_red", YF, YB, z0, z1)
    for a, b in ((YF, YM), (YM, YB)): H.wall(f, "corr_red", a, b, EAVE-.02, RIDGE, top=(roof(a)-.04, roof(b)-.04))
# ================================================================ front: glass entrance, red columns and canopy, sign, ribbon windows
G.block(None, (-EN, YF-.03, G0), (EN, YF+.03, EH+.02), "")
for x in np.linspace(-EN, EN, 7): H.box("f", "frame", x-.06, x+.06, -.06, .06, G0, EH, "b")
H.box("f", "frame", -EN, EN, -.07, .07, EH-.06, EH+.08, "")
for x in (-EN-.3, EN+.3, -X+.3, X-.3): H.box("f", "beam_red", x-.3, x+.3, -.06, .55, 0, 4.0, "b")
H.box("f", "beam_red", -X-.12, X+.12, -.06, .90, 4.0, 4.55, "")
for x in (-3.0, 0, 3.0): L.block(None, (x-.5, YF-.6, 3.96), (x+.5, YF-.3, 4.01), "t")
H.box("f", "wooddark", -7.0, 7.0, -.02, .12, 4.85, 5.95, "w"); B.skin([B.sheet("signface", H.at("f", -6.9, .124, 0)[:2], H.at("f", 6.9, .124, 0)[:2], 4.93, 5.87)])
for a, b in ((-15.2, -8.0), (8.0, 15.2)):                               # lower windows
    H.box("f", "frame", a-.08, b+.08, -.04, .05, 1.05, 2.75, "w"); H.wall("f", "win_off", a, b, 1.12, 2.68, o=.052)
H.box("f", "frame", -11.08, 9.08, -.04, .05, 6.55, 7.55, "w"); H.wall("f", "win", -11.0, 9.0, 6.62, 7.48, o=.052)       # ribbon window
H.louvre("f", -15.0, 7.0); H.ac("f", 12.4, 5.0); H.ac("f", 13.7, 5.0)
H.pipe("f", [(16.6, .3), (16.6, 8.4)], .06); H.pipe("f", [(-16.6, .3), (-16.6, 8.4)], .06)
# ================================================================ back: stairs to an upper door, ducts, wall units, doors
H.box("k", "frame", 1.55, 2.85, -.01, .12, 4.6, 7.0, "w"); H.box("k", "doorgrey", 1.67, 2.73, .10, .135, 4.7, 6.9, "w"); H.lamp("k", 2.2, 7.2)
H.box("k", "steel_dk", .8, 3.4, 0, 1.4, 4.5, 4.62, "")                  # landing
for s in (0, 1.1): B.beam("steel_dk", (-5.0, YB+.1+s, G0), (.8, YB+.1+s, 4.55), .12, .24)
for i in range(11): x = -4.6+i*.52; z = G0+.4+i*.4; B.block("zinc", (x-.15, YB+.08, z-.03), (x+.15, YB+1.22, z+.03), "")
for s in (0, 1.2): B.beam("railgreen", (-5.0, YB+.08+s, 1.1), (.8, YB+.08+s, 5.55), .06); B.beam("railgreen", (.8, YB+.08+s, 5.55), (3.4, YB+.08+s, 5.55), .06)
for s in (0, 1.2):
    B.block("railgreen", (-5.03, YB+.05+s, 0), (-4.97, YB+.11+s, 1.13), "b")
    for x in (.8, 2.1, 3.37): B.block("railgreen", (x-.03, YB+.05+s, 4.6), (x+.03, YB+.11+s, 5.58), "b")
for x in (-12.0, 9.5):                                                  # big ducts
    H.box("k", "zinc", x-.4, x+.4, -.01, .7, 3.0, EAVE+.3, ""); H.box("k", "zinc", x-.45, x+.45, -.01, .75, 2.6, 3.0, "")
H.ac("k", 5.0, G0+.1, foot=False); H.ac("k", 6.3, G0+.1, foot=False); H.ac("k", 5.0, .98, foot=False); H.ac("k", 8.0, 3.1); H.ac("k", 6.8, 3.1)
for x in (-8.0, 13.5): H.box("k", "frame", x-.6, x+.6, -.01, .12, G0-.02, 2.4, "wb"); H.box("k", "doorgrey", x-.5, x+.5, .10, .135, G0, 2.3, "wb"); H.lamp("k", x, 2.6)
H.louvre("k", -15.0, 7.0); H.louvre("k", -2.0, 7.0); H.meter("k", 11.0, 1.4); H.pipe("k", [(11.0, 2.0), (11.0, 4.0), (-7.0, 4.0)])
# ================================================================ sides: windows, doors, pipes
for f in "lr":
    for a in (-6.5, 4.5): H.box(f, "frame", a-1.05, a+1.05, -.04, .05, 6.35, 7.35, "w"); H.wall(f, "win", a-1.0, a+1.0, 6.42, 7.28, o=.052)
    H.box(f, "frame", 6.5, 7.7, -.01, .12, G0-.02, 2.4, "wb"); H.box(f, "doorgrey", 6.6, 7.6, .10, .135, G0, 2.3, "wb"); H.lamp(f, 7.1, 2.6)
    H.meter(f, -2.0, 1.4); H.meter(f, -1.4, 1.4, .3, .5); H.pipe(f, [(-2.0, 2.0), (-2.0, 5.2), (3.0, 5.2)]); H.pipe(f, [(9.6, .3), (9.6, EAVE)], .06)
# ================================================================ roof, gutters, the pin on its frame, roof things
for p in ([(-RX, RF, roof(RF)), (RX, RF, roof(RF)), (RX, YM, RIDGE), (-RX, YM, RIDGE)], [(RX, RK, roof(RK)), (-RX, RK, roof(RK)), (-RX, YM, RIDGE), (RX, YM, RIDGE)]): B.skin([B.slope("roofing", p)])
for y0, y1 in ((RF-.12, RF+.04), (RK-.04, RK+.12)): B.block("steel_dk", (-RX, y0, roof(RF)-.18), (RX, y1, roof(RF)+.01), "")
B.beam("frame", (-RX, YM, RIDGE+.02), (RX, YM, RIDGE+.02), .34, .12)
for s in (-1, 1): B.block("frame", (min(s*X, s*RX), RF, roof(RF)-.2), (max(s*X, s*RX), RK, roof(RF)-.02), "")      # gable fascias
PY = -4.5; PZ = 10.42                                                   # the pin
for x in (-1.3, 1.3):
    for y in (PY-1.3, PY+1.3): B.block("steel_dk", (x-.08, y-.08, roof(y)-.05), (x+.08, y+.08, PZ), "bt")
for s in (-1, 1): B.beam("steel_dk", (s*1.45, PY-1.45, PZ-.06), (s*1.45, PY+1.45, PZ-.06), .12); B.beam("steel_dk", (-1.45, PY+s*1.45, PZ-.06), (1.45, PY+s*1.45, PZ-.06), .12)
for x, y in ((-2.6, PY), (2.6, PY), (0, PY-2.6), (0, PY+2.6)): B.beam("steel_dk", (x, y, roof(y)), (x*.5, PY+(y-PY)*.5, PZ-.1), .08)
B.block("zinc", (-1.5, PY-1.5, PZ-.02), (1.5, PY+1.5, PZ+.06), "")
lathe(B, "pin_white", [(.46, PZ+.04), (.62, PZ+.45), (.74, PZ+1.05), (.70, PZ+1.6), (.55, PZ+2.05), (.36, PZ+2.45), (.30, PZ+2.7), (.34, PZ+3.0), (.36, PZ+3.25), (.30, PZ+3.45), (.17, PZ+3.55), (.04, 14.0)], (0, PY), 12, "pin_white")
for x, y in ((-9.0, 4.0), (-11.0, 4.0), (8.0, 6.0)): z = roof(y); B.block("ac", (x-.55, y-.4, z-.1), (x+.55, y+.4, z+.75), "b"); B.skin([flat(B, "steel_dk", [(x-.3, y-.403, z+.15), (x+.3, y-.403, z+.15), (x+.3, y-.403, z+.6), (x-.3, y-.403, z+.6)])])
for x, y in ((12.0, 3.0), (-6.0, -7.0)): z = roof(y); B.block("zinc", (x-.6, y-.6, z-.1), (x+.6, y+.6, z+.5), "b")
for x, y in ((14.0, -5.0), (-14.0, 6.5)): z = roof(y); lathe(B, "zinc", [(.15, z-.1), (.15, z+.5)], (x, y), 8); lathe(B, "zinc", [(.12, z+.45), (.25, z+.58), (.25, z+.72), (.08, z+.85)], (x, y), 8, "zinc")
# ================================================================ inside: lobby at the front, six lanes behind
IX, I0, I1, CE, LY = X-.15, YF+.2, YB-.2, 4.80, YF+8.0
FL = G0+.006
low = lambda a, b: B.sheet("shop", a, b, G0-.02, CE)
B.skin([low((-IX, I1), (IX, I1)), low((IX, I1), (IX, I0)), low((-IX, I0), (-IX, I1))])
B.skin([B.sheet("shop", (b, I0), (a, I0), z0, CE, v=(z0/CE, 1)) for a, b, z0 in ((-IX, -EN, G0-.02), (EN, IX, G0-.02), (-EN, EN, EH+.05))])
R.block("cream", (-IX, I0, CE), (IX, I1, CE+.06), "t")                 # ceiling
R.block("cream", (-IX, I0, G0-.02), (IX, LY+.03, FL), "b")              # lobby floor
R.block("wood", (-6.2, LY, G0-.02), (6.2, I1, FL+.002), "b")            # lanes
for x in (-6.6, 6.6):
    for y in (LY+5.0, I1-4.0): R.block("grey", (x-.15, y-.15, G0-.02), (x+.15, y+.15, CE+.02), "")   # steel columns of the hall
for a, b in ((-IX, -6.21), (6.21, IX)): R.block("cognac", (a, LY, G0-.02), (b, I1, FL), "b")   # carpet beside the lanes
def bx(c, x0, x1, y0, y1, z0, z1, skip="b"): R.block(c, (x0, y0, FL+z0-(.03 if z0 == 0 else 0)), (x1, y1, FL+z1), skip)
LX = [-5.1+2.04*i for i in range(6)]                                    # lane middles
for i, x in enumerate(LX):
    for s in (-1, 1): bx("black", x+s*.53, x+s*.77, LY+2.5, I1-.4, 0, .02, "b")      # gutters
    for k, (dx, dy) in enumerate([(0, 0), (-.15, .26), (.15, .26), (-.3, .52), (0, .52), (.3, .52), (-.45, .78), (-.15, .78), (.15, .78), (.45, .78)]):
        lathe(R, "white", [(.055, FL), (.06, FL+.14), (.035, FL+.26), (.045, FL+.34), (.02, FL+.38)], (x+dx, I1-2.0+dy), 6, "white")
    if i % 2 == 0: bx("grey", x+.83, x+1.21, LY+1.4, LY+3.2, 0, .55, "b"); bx("black", x+.88, x+1.16, LY+1.5, LY+1.9, .55, .68, "b")   # ball return
    bx("black", x-.6, x+.6, LY+3.0, LY+3.08, 3.6, 4.3, ""); L.block(None, (x-.5, LY+2.98, 3.68), (x+.5, LY+3.0, 4.22), "")   # score screen
    R.beam("black", (x, LY+3.04, FL+4.3), (x, LY+3.04, CE), .04)
bx("dark", -6.2, 6.2, I1-1.0, I1, 1.1, 2.6, "")                         # pinsetter hood
bx("black", -6.2, 6.2, I1-.6, I1, 0, 1.1, "b")
for x in (-4.1, 0, 4.1): bx("teal", x-1.2, x+1.2, LY+.6, LY+1.3, 0, .45, "b"); bx("teal", x-1.2, x+1.2, LY+.5, LY+.7, .45, .95, "")   # benches at the lanes
# lobby: counter with shoe shelves, arcade machines with blank screens, sofas, lights
bx("wood", 1.2, 6.5, I0+4.6, I0+5.3, 0, 1.05, "b"); bx("cream", 1.15, 6.55, I0+4.55, I0+5.35, 1.05, 1.11, "")
bx("wood", 1.2, 7.2, I0+6.6, I0+7.0, 0, 2.3, "b")
for i in range(5):
    for j in range(3): bx(("cognac", "dark", "red", "blue", "white")[(i+j) % 5], 1.4+i*1.15, 2.2+i*1.15, I0+6.5, I0+6.62, .4+j*.65, .62+j*.65, "")
for i in range(8):
    x = -9.6+i*1.15; c = ("red", "blue", "orange", "yellow")[i % 4]; y = I0+4.2                             # facing the entrance
    bx(c, x-.42, x+.42, y, y+.8, 0, 1.85, "b"); bx("black", x-.42, x+.42, y-.35, y+.01, .95, 1.1, ""); L.block(None, (x-.32, y-.02, 1.25), (x+.32, y+.0, 1.7), "")
for x in (-12.5, -15.0): bx("teal", x-1.0, x+1.0, I0+5.0, I0+5.8, 0, .45, "b"); bx("teal", x-1.0, x+1.0, I0+5.6, I0+5.8, .45, .9, "")
for x in (-12, -6, 0, 6, 12):
    for y in (I0+2.5, I0+6.0, LY+6.0, LY+11.0): L.block(None, (x-.9, y-.08, CE-.05), (x+.9, y+.08, CE+.001), "t")
finish(B, G, R, L, clear=(G,)); print("BUILT parts", [sum(len(f)-2 for f in p.f) for p in (B, G, R, L)])
