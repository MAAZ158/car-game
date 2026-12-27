import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
import quick
rib = lambda t, s: (.80+.28*np.abs(np.sin(np.pi*((t*32) % 1)))+.06*quick._noise(s, 4, 4), np.abs(np.sin(np.pi*((t*32) % 1))), .55, .3)
quick.PATTERNS["ribs"] = lambda s: rib(quick._u, s)                                       # corrugated sheet, ribs across the longer side
quick.PATTERNS["ribsv"] = lambda s: rib(quick._v, s)                                      # the same for tall narrow pieces
WALL = {1: (150, 62, 48), 2: (58, 116, 114), 3: (184, 138, 58)}[VARIANT]; ROOF = tuple(int(c*.9) for c in WALL)
colours(wall=(*WALL, "ribs"), wallv=(*WALL, "ribsv"), roof=(*ROOF, "ribs"), concrete=(150, 146, 136, "concrete"), floor=(128, 126, 120, "concrete"),
        trim=(132, 134, 134, "metal"), dark=(40, 40, 42), door=(150, 152, 150, "slats"), sign=(205, 202, 192), blue=(40, 70, 150, "gloss"),
        yellow=(214, 172, 40), chest=(170, 40, 34, "gloss"), board=(150, 112, 74, "wood"), tyre=(28, 28, 30), steel=(88, 90, 94, "metal"), ac=(210, 210, 204))
B, R, L = Piece("Body"), Piece("Rooms"), Piece("Lamps")
W, Y0, Y1, T, E = 6.0, -4.1, 4.6, .15, 4.6
DOORS = ((-4.9, -.7), (.7, 4.9))
# shell
for x0, x1, z1 in ((-5.98, -4.9, E), (-.7, .7, 3.66), (4.9, 5.98, E)): B.box("wallv", (x0, Y0, 0), (x1, Y0+T, z1))          # front piers
B.box("wall", (-4.92, Y0+.01, 3.64), (4.92, Y0+T-.01, E))                                                                  # over the doors
for y0, y1 in ((Y0+.01, Y0+T-.01), (Y1-T+.01, Y1-.01)): B.prism("wall", [(-5.98, 4.58), (5.98, 4.58), (0, 6.32)], y0, y1)   # gables
B.box("wall", (-5.98, Y1-T, 0), (5.98, Y1, E))                                                                             # back
for i in (-1, 1): B.box("wall", (i*(W-T), Y0+.02, 0), (i*W, Y1-.02, E))                                                   # sides
for i in (-1, 1): B.prism("roof", [(i*6.3, 4.40), (-i*.02, 6.30), (-i*.02, 6.45), (i*6.3, 4.55)], -4.4, 4.9)               # roof
B.box("trim", (-.15, -4.42, 6.38), (.15, 4.92, 6.5))                                                                       # ridge cap
B.cyl("trim", (1.2, .5, 6.0), (1.2, .5, 6.55), .15, 8); B.cyl("trim", (1.2, .5, 6.53), (1.2, .5, 6.72), .24, 8)            # roof vent
B.box("trim", (-2.6, 1.4, 5.5), (-2.0, 2.0, 5.8)); B.box("trim", (2.3, -2.4, 5.3), (2.8, -1.9, 5.55))                      # roof boxes
# concrete base band
for x0, x1 in ((-6.02, -4.9), (-.7, .7), (4.9, 6.02)): B.box("concrete", (x0, Y0-.04, 0), (x1, Y0+.05, .9))
for i in (-1, 1): B.box("concrete", (i*(W-.05), Y0-.02, 0), (i*(W+.04), Y1+.02, .9))
B.box("concrete", (-6.02, Y1-.05, 0), (6.02, Y1+.04, .9))
B.box("floor", (-5.86, Y0, 0), (5.86, Y1-.14, .08)); B.box("concrete", (-5.4, -4.9, 0), (5.4, Y0+.02, .06))              # floor and apron
# doors: frames, rolled-up doors, awnings, lamps
for d0, d1 in DOORS:
    c = (d0+d1)/2
    B.box("trim", (d0-.1, Y0-.03, 0), (d0+.02, Y0+T+.02, 3.70)); B.box("trim", (d1-.02, Y0-.03, 0), (d1+.1, Y0+T+.02, 3.70))
    B.box("trim", (d0-.1, Y0-.03, 3.62), (d1+.1, Y0+T+.02, 3.74))
    B.box("door", (d0, Y0+T, 3.64), (d1, Y0+T+.45, 4.1))
    B.prism("roof", [(Y0+.02, 4.05), (Y0-.78, 3.85), (Y0-.78, 3.95), (Y0+.02, 4.17)], d0-.2, d1+.2, axis="x")
    L.box(None, (c-.15, Y0-.1, 4.25), (c+.15, Y0+.03, 4.40))
B.box("sign", (-1.6, Y0-.06, 4.7), (1.6, Y0+.03, 5.3))                                                                     # blank sign
for x in (-5.6, 5.2): B.box("trim", (x, Y0-.12, 1.5), (x+.4, Y0+.02, 2.1))                                                 # switch boxes
B.bar("trim", (-5.5, Y0-.02, 4.4), (5.5, Y0-.02, 4.4), .08)                                                                # conduit
for i in (-1, 1): B.bar("trim", (i*5.5, Y0-.02, 4.44), (i*5.5, Y0-.02, .95), .08)
for i in (-1, 1):
    for y in (Y0+.1, Y1-.1): B.bar("trim", (i*6.06, y, 0), (i*6.06, y, 4.55), .14)                                         # downpipes
    B.bar("trim", (i*6.28, -4.4, 4.38), (i*6.28, 4.88, 4.38), .14)                                                          # gutters
    for yc in (-1.8, 2.2):                                                                                                  # high side windows
        B.box("trim", (i*(W-.02), yc-.85, 3.25), (i*(W+.05), yc+.85, 3.95)); L.box(None, (i*(W+.04), yc-.75, 3.32), (i*(W+.07), yc+.75, 3.88))
    B.bar("trim", (i*(W+.03), Y0+.3, 2.6), (i*(W+.03), Y1-.3, 2.6), .08)                                                   # pipe along the side
for y in (-2.5, 1.5):                                                                                                       # wall units on the right side
    B.box("ac", (W-.01, y-.4, 1.1), (W+.25, y+.4, 1.7)); B.cyl("dark", (W+.24, y+.08, 1.4), (W+.28, y+.08, 1.4), .22, 10)
for x in (-1.6, -.6): B.box("ac", (x-.4, Y1-.01, 1.1), (x+.4, Y1+.18, 1.65)); B.cyl("dark", (x+.08, Y1+.17, 1.38), (x+.08, Y1+.21, 1.38), .2, 10)
B.box("trim", (1.0, Y1-.02, 0), (2.0, Y1+.05, 2.1)); B.box("trim", (.8, Y1, 2.25), (2.2, Y1+.28, 2.33))                     # back door, canopy
for x in (-3.0, 2.6): B.box("dark", (x-.7, Y1-.02, 3.6), (x+.7, Y1+.04, 4.0))                                              # louvres
B.box("trim", (-4.6, Y1-.02, 1.4), (-4.0, Y1+.14, 2.2))                                                                    # switch box
# inside: real garage
for d0, d1 in DOORS:
    c = (d0+d1)/2
    for i in (-1, 1):
        R.box("blue", (c+i*1.75-.15, .4, .07), (c+i*1.75+.15, .8, 3.4))                                                   # lift posts
        for j in (-1, 1): R.bar("yellow", (c+i*1.75, .6, .14), (c+i*.6, .6+j*1.0, .14), .12)                               # lift arms
    R.bar("blue", (c-1.75, .6, 3.3), (c+1.75, .6, 3.3), .2)
    R.box("board", (c-1.6, Y1-T-.04, 1.2), (c+.4, Y1-T+.01, 2.6))                                                          # tool wall
    for k in range(4): R.bar("dark", (c-1.4+k*.5, Y1-T-.06, 1.5), (c-1.4+k*.5, Y1-T-.06, 2.3), .06)
    R.box("chest", (c+.6, Y1-T-.6, .07), (c+1.6, Y1-T+.01, 1.1)); R.box("chest", (c+.7, Y1-T-.45, 1.09), (c+1.5, Y1-T+.01, 1.45))
    R.box("dark", (c+.58, Y1-T-.62, .5), (c+1.62, Y1-T-.55, .54))                                                          # drawer line
    L.box(None, (c-.08, -2.0, 5.3), (c+.08, 2.0, 6.3-1.9*abs(c)/6.3+.05))                                                  # ceiling tubes
R.box("board", (-1.5, Y1-T-.7, .9), (-.5, Y1-T+.01, 1.0)); R.box("steel", (-1.45, Y1-T-.65, .07), (-1.35, Y1-T-.55, .91)); R.box("steel", (-.65, Y1-T-.65, .07), (-.55, Y1-T-.55, .91))   # bench
R.bar("steel", (0, 3.0, .07), (0, 3.0, .75), .1); R.bar("steel", (-.4, 3.0, .1), (.4, 3.0, .1), .08); R.bar("steel", (0, 2.6, .1), (0, 3.4, .1), .08)   # engine stand
R.box("steel", (-.35, 2.75, .7), (.35, 3.25, 1.25)); R.box("dark", (-.25, 2.8, 1.24), (.25, 3.2, 1.4))                    # engine
for x, y in ((-5.3, 3.8), (5.3, -2.4)):
    for k in range(4): R.cyl("tyre", (x, y, .07+k*.25), (x, y, .32+k*.25), .35, 10)                                        # tyre stacks
R.box("steel", (4.6, 3.75, .07), (5.8, Y1-T+.01, 2.2))                                                                     # shelf
for k, cc in enumerate(("chest", "yellow", "board")): R.box(cc, (4.75, 3.6, .5+k*.6), (5.6, 3.78, .85+k*.6))
t = sum(len(f)-2 for p in (B, R, L) for f in p.f); assert t <= 4500, t
finish(B, R, L, box=[((c-1.4, -4.9, .3), (c+1.4, 2.0, 3.1)) for c in (-2.8, 2.8)])
