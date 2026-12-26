# Tekko refinery columns after Maaz's picture: three steel towers of different height on a concrete slab, ring platforms with yellow railings, ladders,
# pipes between the towers and down to the slab, many warm lamps on the platforms, a red lamp on every top.
# The platform lamps and the two lower red lamps glow from Tekko_Sheet (lampglow, beacon) in Body: lamps on open ring decks cannot be tied into one neon part.
# Lamps = the warm line round the slab, Beacon = the red lamp on the tallest tower.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Tekko"))
from tekko import *
tekko_sheet(); B, L, K = Plant("Body"), Plant("Lamps"), Plant("Beacon")
SIDES, DECK, SLAB = 10, 1.25, .45
def circ(cx, cy, r):
    return lambda o=0: [(cx+(r+o)*cos(2*pi*(i+.5)/SIDES), cy+(r+o)*sin(2*pi*(i+.5)/SIDES)) for i in range(SIDES)]
#        x     r    wider foot (r, up to)  top    platforms
COLS = ((-7.4, 1.50, (1.75, 9.0),  27.2, (8.0, 16.0, 24.0)),
        (-0.8, 2.00, (2.30, 12.0), 40.05, (7.0, 15.0, 23.0, 31.0, 37.0)),
        (6.6,  1.80, (2.10, 10.0), 33.2, (6.5, 13.5, 20.5, 28.5)))
B.block("concrete", (-11.15, -5.55, 0), (11.15, 5.55, SLAB), "b")                              # concrete slab
L.loft(None, lambda o=0: [(-10.95-o, -5.35-o), (10.95+o, -5.35-o), (10.95+o, 5.35+o), (-10.95-o, 5.35+o)], [(0, SLAB-.01), (0, SLAB+.06), (-.08, SLAB+.06)])   # warm line round the slab edge
lamp_i = 0
for x, r, (rf, zf), top, decks in COLS:
    path = circ(x, 0, r)
    B.loft("sheet", path, [(rf-r, SLAB-.02), (rf-r, zf), (0, zf+.35), (0, top)], cap="iron")         # column with a wider foot
    B.cyl("iron", (x, 0, top-.02), (x, 0, top+.50), .45, 8); (K.cyl(None, (x, 0, top+.48), (x, 0, top+.95), .24, 8) if top > 40 else B.cyl("beacon", (x, 0, top+.48), (x, 0, top+.95), .24, 8))      # top and its red lamp
    for j, z in enumerate(decks):
        o0 = (rf-r if z < zf else 0)-.05                               # deck starts just inside the column
        B.loft("girder", path, [(o0, z-.16), (DECK, z-.16), (DECK, z), (o0, z)])                    # ring deck
        B.loft("ochre", path, [(DECK-.08, z+1.06), (DECK, z+1.06), (DECK, z+.98)]); B.loft("ochre", path, [(DECK, z+.58), (DECK, z+.52)])   # hand rail, middle rail
        for a in range(0, SIDES, 2):                                   # posts
            p = path(DECK-.04)[a]; B.post("ochre", p[0], p[1], z-.02, z+1.08, .07)
        for k in range(3):                                             # warm lamps standing on the deck edge
            t = 2*pi*(k/3+.17*j+.08*lamp_i); px, py = x+(r+DECK-.30)*cos(t), (r+DECK-.30)*sin(t); B.block("lampglow", (px-.11, py-.11, z-.01), (px+.11, py+.11, z+.30), "b"); lamp_i += 1
        if j+1 < len(decks):                                           # ladder up to the next deck
            t = pi*(.5+.35*(j % 2*2-1)); z1 = decks[j+1]; rr = (rf if z < zf else r)+.30
            for s in (-.22, .22): B.beam("ochre", (x+rr*cos(t)-s*sin(t), rr*sin(t)+s*cos(t), z-.02), (x+rr*cos(t)-s*sin(t), rr*sin(t)+s*cos(t), z1+.02), .06)
            for q in (.33, .66): zz = z+(z1-z)*q; B.beam("ochre", (x+rr*cos(t)+.24*sin(t), rr*sin(t)-.24*cos(t), zz), (x+rr*cos(t)-.24*sin(t), rr*sin(t)+.24*cos(t), zz), .05)
# ---- pipes between the towers and down to the slab
def pipe(a, b, r=.26, c="steelbare"): B.cyl(c, a, b, r, 8)
pipe((-7.4, .8, 18.5), (-0.8, .8, 18.5), .30); pipe((-7.4, -1.0, 10.5), (-0.8, -1.0, 10.5), .24, "pipe_pale")
pipe((-0.8, -.6, 26.0), (6.6, -.6, 26.0), .30); pipe((-0.8, 1.0, 11.0), (6.6, 1.0, 11.0), .26, "pipe_pale")
pipe((-0.8, .5, 34.0), (3.6, .5, 34.0), .22); pipe((3.6, .5, 34.25), (3.6, .5, 26.6), .22)                  # from the tall tower down onto the pipe below
for (x0, y0, z, x1, y1) in ((-7.4, 0, 12.5, -10.3, 0), (6.6, 0, 17.0, 9.9, 0), (-0.8, 0, 9.0, -0.8, -4.3), (-0.8, 0, 5.0, -0.8, 4.4), (6.6, 0, 4.0, 6.6, -4.2)):   # stubs out, then down
    pipe((x0, y0, z), (x1, y1, z), .24); pipe((x1, y1, z+.24), (x1, y1, SLAB-.02), .24)
for y, z, c in ((-4.3, 2.4, "pipe_pale"), (4.4, 3.0, "steelbare")):  # two long pipes low along the slab, on supports
    pipe((-10.9, y, z), (10.9, y, z), .26, c)
    for x in (-9.0, -4.0, 2.0, 8.5): B.post("girder", x, y, SLAB-.02, z-.20, .22); B.block("girder", (x-.30, y-.30, z-.34), (x+.30, y+.30, z-.20), "")
n = sum(len(f)-2 for p in (B, L, K) for f in p.f); assert n <= 5000, n
finish(B, L, K)
