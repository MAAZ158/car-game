import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
v, u = np.meshgrid((np.arange(CELL)+.5)/CELL, (np.arange(CELL)+.5)/CELL, indexing="ij")
def ballast(s):
    """one track bed 2.4 x 11.2 m on a cell: concrete sleepers every 0.6 m across stone ballast"""
    b = .72+.16*np.random.default_rng(s).random((CELL, CELL)); sl = (((u*11.2/.6) % 1) < .36) & (v > .015) & (v < .20); b[sl] = 1.25
    return b, np.where(sl, .9, .4), .9, 0
PATTERNS["ballast"] = ballast
colours(concrete=(176, 173, 166), navy=(54, 64, 86, "metal"), steel=(124, 130, 140, "metal"), bed=(118, 114, 106, "ballast"),
        rail=(92, 92, 98, "metal"), tile=(168, 166, 158), glass=(70, 88, 104, "gloss"))
B, N = Piece("Body"), Piece("Neon")
V = VARIANT
if V == 1:                                    # deck piece, track along y, underside at z 0; ends flat at y = +-5.6 so pieces repeat
    B.box("concrete", (-2.8, -5.6, 0), (2.8, 5.6, .82))                                  # box girder
    B.box("navy", (-3.65, -5.6, .8), (3.65, 5.6, 1.22))                                  # deck slab, dark edge
    for y0 in (-1.8, 1.8):
        B.box("bed", (y0-1.2, -5.6, 1.2), (y0+1.2, 5.6, 1.31))                           # track bed with sleepers
        for s in (-.53, .53): B.box("rail", (y0+s-.035, -5.6, 1.30), (y0+s+.035, 5.6, 1.45))
    for s in (-1, 1):
        B.box("navy", (s*3.55-.05, -5.6, 1.2), (s*3.55+.05, 5.6, 2.2))                   # parapet walls
        B.bar("steel", (s*3.55, -5.6, 2.3), (s*3.55, 5.6, 2.3), .06)                     # rail on top
        B.bar("steel", (s*3.5, -5.0, 1.2), (s*3.5, -5.0, 6.5), .16)                      # overhead line mast
        N.box(None, (s*3.65-.025, -5.6, .93), (s*3.65+.025, 5.6, 1.07))                    # blue line on the deck edge
    B.bar("steel", (-3.58, -5.0, 6.2), (3.58, -5.0, 6.2), .12)                           # mast cross beam
    for x in (-1.8, 1.8): B.bar("rail", (x, -5.6, 6.135), (x, 5.6, 6.135), .03)             # overhead wires
elif V == 2:                                  # portal: two pillars beside an 18 m street, cross beam carries the deck 8.4 m up
    for s in (-1, 1):
        B.box("concrete", (s*10.0-1.0, -1.0, 0), (s*10.0+1.0, 1.0, .5))                  # plinth
        B.box("concrete", (s*10.0-.7, -.7, .45), (s*10.0+.7, .7, 7.25))                  # pillar
        B.prism("concrete", [(s*9.3, 6.4), (s*9.3, 7.22), (s*8.3, 7.22)], -.6, .6)       # haunch
    B.box("navy", (-10.7, -.7, 7.2), (10.7, .7, 8.4))                                    # cross beam
    N.box(None, (-10.5, -.72, 7.72), (10.5, -.68, 7.86))                                 # blue line
else:                                         # side platform with roof, glass room and stairs down to the street; built at x 3.7 to 8.8, moved to the middle
    for y in (-3.8, 3.8):
        B.box("concrete", (4.65, y-.8, 0), (6.25, y+.8, .4)); B.box("concrete", (4.95, y-.5, .38), (5.95, y+.5, 9.42))
    B.box("concrete", (3.7, -5.6, 9.4), (7.2, 5.6, 10.6))                                # platform slab
    B.box("tile", (3.72, -5.58, 10.58), (7.18, 5.58, 10.65))
    for y in (-4.6, -1.6, 1.2): B.box("steel", (6.82, y-.08, 10.6), (6.98, y+.08, 13.45))   # roof posts
    B.box("navy", (3.8, -5.6, 13.4), (7.4, 5.6, 13.7))                                   # roof
    B.box("glass", (4.6, 1.8, 10.62), (7.1, 5.4, 13.42))                                 # glass room
    for x in (4.6, 7.1):
        for y in (1.8, 3.6, 5.4): B.box("steel", (x-.06, y-.06, 10.62), (x+.06, y+.06, 13.42))
    n, r = 28, 10.6/28; t = 11.0/28; pts = [(-5.6, 0)]
    for i in range(n): pts += [(-5.6+i*t, (i+1)*r), (-5.6+(i+1)*t, (i+1)*r)]
    B.prism("concrete", pts+[(5.6, 10.6), (5.6, 10.0), (-4.9, 0)], 7.18, 8.8, axis="x")  # stairs down along y
    nose = lambda y: r+(y+5.6)*r/t                                                       # height of the step noses at y
    B.bar("steel", (8.75, -5.6, nose(-5.6)+1.0), (8.75, 5.0, nose(5.0)+1.0), .05)        # stair rail, 1 m above the noses
    for y in (-3.0, 0, 3.0): B.box("steel", (8.725, y-.025, nose(y)-.15), (8.775, y+.025, nose(y)+1.03))   # rail posts
    N.box(None, (3.68, -5.6, 10.48), (3.72, 5.6, 10.6))                                  # blue platform edge light
    for p in (B, N):
        for q in p.v: q.x -= 6.25
n = sum(len(f)-2 for p in (B, N) for f in p.f); assert n <= {1: 500, 2: 300, 3: 2500}[V], n
finish(B, N)
