import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
import quick
u, v, nz = quick._u, quick._v, quick._noise
rib = lambda t, s: (.80+.28*np.abs(np.sin(np.pi*((t*32) % 1)))+.06*nz(s, 4, 4), np.abs(np.sin(np.pi*((t*32) % 1))), .55, .3)
quick.PATTERNS["ribs"] = lambda s: rib(u, s); quick.PATTERNS["ribsv"] = lambda s: rib(v, s)    # corrugated sheet, ribs upright on wide and on tall faces
def deck(s):                                                       # parking deck: stall lines along both long edges (v runs 0..0.54 on the deck)
    line = (((u*16) % 1) < .025) & ((v < .12) | (v > .42))
    return (np.where(line, 1.55, .9+.15*nz(s, 6, 6)+.05*nz(s+1, 24, 24)), None, .85, 0)
quick.PATTERNS["deck"] = deck
quick.PATTERNS["tyres"] = lambda s: (np.where(((u*8) % 1) < .14, .45, 1.0), np.where(((u*8) % 1) < .14, 0., 1.), .9, 0)   # stacked tyres
quick.PATTERNS["goods"] = lambda s: (np.where(((v*40) % 1) < .12, .5, .75+.5*nz(s, 30, 8)), None, .6, 0)                    # shelves full of boxes
colours(concrete=(178, 174, 164, "concrete"), slab=(140, 138, 132, "concrete"), grey=(124, 130, 134, "ribs"), greyv=(124, 130, 134, "ribsv"),
        orange=(176, 92, 58, "ribs"), orangev=(176, 92, 58, "ribsv"), deck=(146, 146, 142, "deck"), dark=(42, 44, 46), sign=(214, 208, 192),
        door=(150, 152, 150, "slats"), ac=(212, 212, 206), floor=(200, 198, 190, "tiles"), wallin=(214, 210, 200), rim=(196, 198, 202, "metal"),
        tyre=(30, 30, 32, "tyres"), goods=(176, 140, 96, "goods"))
texture("Nishi_PartsMall_Glass.png", 32, lambda a, b: np.dstack([np.full(a.shape, .78), np.full(a.shape, .86), np.full(a.shape, .90), np.full(a.shape, .16)]))
B, G, R, L = Piece("Body"), Piece("Glass"), Piece("Rooms"), Piece("Lamps")
def wall(c, lo, hi):                                               # corrugated box, ribs always upright
    w, h = max(abs(hi[0]-lo[0]), abs(hi[1]-lo[1])), abs(hi[2]-lo[2]); B.box(c+("v" if h > w else ""), lo, hi)
GAP = (2.4, 10.8)                                                  # 8.40 m opening in the left deck wall
# shell
B.box("floor", (-20.7, -11.4, 0), (20.7, 11.4, .1))
wall("orange", (-20.9, -11.6, 0), (-15.0, -11.35, 5.92)); wall("orange", (15.0, -11.6, 0), (20.9, -11.35, 5.92))
wall("grey", (9.0, -11.6, 0), (15.02, -11.35, 5.92)); wall("grey", (-15.02, -11.58, 3.7), (9.02, -11.37, 5.92))
B.box("concrete", (-15.0, -11.62, 0), (9.0, -11.36, .6))                                            # kerb under the glass
for k in range(13): B.box("dark", (-15.0+2*k-.06, -11.64, .58), (-15.0+2*k+.06, -11.4, 3.72))       # mullions
G.box(None, (-15.0, -11.53, .6), (9.0, -11.49, 3.71))                                               # glass front
B.box("dark", (10.4, -11.66, .1), (12.0, -11.55, 2.5)); B.box("slab", (10.1, -11.98, 2.7), (12.3, -11.58, 2.85))   # door, canopy
L.box(None, (11.0, -11.9, 2.6), (11.4, -11.7, 2.71))
B.box("sign", (-11.0, -11.66, 4.15), (3.0, -11.56, 5.45))                                           # blank sign
B.box("dark", (-19.0, -11.66, 4.6), (-17.8, -11.58, 5.2))                                           # vent
B.box("concrete", (-20.98, -11.76, 5.9), (20.98, -11.3, 7.84)); B.box("concrete", (-20.98, 11.3, 5.9), (20.98, 11.76, 7.84))   # heavy edge front and back
for x0, x1 in ((-20.98, 20.98),): B.box("concrete", (x0, -11.68, 0), (x1, -11.5, .45))             # plinth
B.box("concrete", (-20.9, 11.35, 0), (20.9, 11.6, 5.92))                                            # back wall
for i in (-1, 1):
    wall("grey", (i*20.65, -11.36, 0), (i*20.9, 11.36, 5.92))                                       # side walls
    wall("orange", (i*20.88, -11.3, .45), (i*20.94, -7.5, 5.9))
    B.box("concrete", (i*20.6, -11.32, 5.9), (i*21.0, 11.32, 6.42))                                 # edge under the deck walls
    wall("orange", (i*17.0, 11.58, .45), (i*20.9, 11.64, 5.9))                                      # orange ends at the back
    B.box("slab", (i*20.88, 2.0, 0), (i*20.96, 3.0, 2.2)); L.box(None, (i*20.9, 2.35, 2.35), (i*21.0, 2.65, 2.48))   # side doors
    B.bar("dark", (i*20.95, -6.0, .2), (i*20.95, -6.0, 5.95), .1); B.bar("dark", (i*20.95, -6.0, 4.6), (i*20.95, 1.0, 4.6), .1)   # pipes
    B.box("slab", (i*20.88, 5.0, 1.4), (i*20.98, 5.6, 2.1))                                         # switch boxes
B.box("concrete", (20.6, -11.32, 6.40), (21.0, 11.32, 7.82))                                        # deck wall, right
B.box("concrete", (-21.0, -11.32, 6.40), (-20.6, GAP[0], 7.82)); B.box("concrete", (-21.0, GAP[1], 6.40), (-20.6, 11.32, 7.82))   # left, with the gap
B.box("slab", (-20.7, -11.4, 6.05), (20.7, 11.4, 6.40))                                             # roof slab
B.box("deck", (-20.98, -11.32, 6.38), (20.62, 11.32, 6.44))                                         # parking deck, flat and free
# back: loading doors, doors, wall units, pipes
for x in (-5.5, 7.5): B.box("door", (x-1.5, 11.58, 0), (x+1.5, 11.66, 3.0)); L.box(None, (x-.15, 11.6, 3.15), (x+.15, 11.72, 3.28))
for x in (-12.0, 13.0): B.box("slab", (x-.5, 11.58, 0), (x+.5, 11.64, 2.1))
for x in (-1.6, -.7, 3.5): B.box("ac", (x-.4, 11.58, .6), (x+.4, 11.78, 1.15)); B.cyl("dark", (x+.08, 11.76, .88), (x+.08, 11.8, .88), .2, 10)
B.bar("dark", (-9.0, 11.66, .3), (-9.0, 11.66, 5.95), .12); B.bar("dark", (-9.0, 11.66, 4.2), (-3.0, 11.66, 4.2), .12); B.bar("dark", (2.0, 11.66, .3), (2.0, 11.66, 5.95), .12)
B.box("slab", (.4, 11.58, 1.3), (1.2, 11.72, 2.2))
# inside, front half: the store
B.box("wallin", (-20.65, -.15, .05), (20.65, .1, 6.07))                                             # back wall of the store
R.box("dark", (-14.0, -.22, 1.0), (-2.0, -.13, 3.4))                                                # rim wall
for row in range(3):
    for k in range(7): R.cyl("rim", (-13.1+1.7*k, -.21, 1.45+.75*row), (-13.1+1.7*k, -.33, 1.45+.75*row), .3, 10)
R.box("goods", (0, -.75, .08), (12.0, -.13, 2.4))                                                   # shelves along the back
for x in (3.0, 5.5): R.box("goods", (x-.35, -8.0, .08), (x+.35, -2.5, 1.9))                         # aisle shelves
for x0, x1 in ((-14.0, -9.0), (1.0, 6.0)):                                                          # rims on low stands in the window
    R.box("dark", (x0, -10.9, .08), (x1, -10.3, .5))
    for k in range(4): R.cyl("rim", (x0+.65+k*1.23, -10.55, .81), (x0+.65+k*1.23, -10.67, .81), .32, 10)
for x, y in ((-7.5, -10.4), (-6.7, -10.4), (-5.9, -10.4), (-19.8, -9.0), (-19.8, -8.0), (-19.8, -7.0), (-19.8, -6.0), (-19.8, -5.0)):
    R.cyl("tyre", (x, y, .08), (x, y, 1.12), .34, 12)                                                # tyre stacks
R.box("dark", (13.5, -6.0, .08), (17.0, -5.2, 1.05)); R.box("rim", (13.45, -6.05, 1.04), (17.05, -5.15, 1.1))   # counter
for x in (-12, -4, 4, 12):
    for y in (-8.0, -3.0): L.box(None, (x-1, y-.1, 3.93), (x+1, y+.1, 4.01))                        # ceiling lights
R.box("wallin", (-20.62, -11.33, 4.0), (20.62, -.12, 4.1))                                          # lower ceiling of the store
L.box(None, (-14.0, -.3, 3.4), (-2.0, -.14, 3.5)); L.box(None, (0, -.8, 2.38), (12.0, -.7, 2.46))   # lit strips over the rim wall and the back shelves
t = sum(len(f)-2 for p in (B, G, R, L) for f in p.f); assert t <= 7000, t
finish(B, G, R, L, clear=(G,), box=[((-20.55, -11.25, 6.46), (20.55, 11.25, 7.9))])
