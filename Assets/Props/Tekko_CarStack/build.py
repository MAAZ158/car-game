import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
colours(red=(122, 66, 54, "concrete"), blue=(86, 98, 112, "concrete"), yellow=(158, 132, 74, "concrete"), grey=(140, 134, 122, "concrete"), rust=(110, 66, 40, "metal"),
        dark=(36, 34, 33), chassis=(52, 46, 42, "metal"), trim=(95, 92, 88, "metal"))
B, L = Piece("Body"), Piece("Lamps")
SIDE = [(-2.25, .16), (2.25, .16), (2.25, .66), (2.0, .80), (.95, .86), (-1.45, .86), (-2.25, .80)]     # car side, front at +X
def car(c, dx, dy, z, crushed=False, top=False):
    o = lambda x, y, zz: (x+dx, y+dy, zz+z)
    B.box("chassis", o(-1.0, -.70, 0), o(1.0, .70, .18))                                     # floor pan
    for x in (-1.45, 1.40):
        for j in (-1, 1): B.box("dark", o(x-.42, j*.80-.04, .14), o(x+.42, j*.80+.04, .50))   # empty wheel wells
    B.box("rust", o(-.9, -.55, 1.235), o(.2, .45, 1.25))                                     # rust on the roof
    B.box("rust", o(1.1, -.6, .835), o(1.8, .3, .845+.02))                                   # rust on the bonnet
    B.prism(c, [(x+dx, zz+z) for x, zz in SIDE], dy-.86, dy+.86)                             # body
    B.box("dark", o(-1.25, -.70, .78), o(.70, .70, 1.0))                                     # gutted seats, seen through the empty windows
    B.box(c, o(-1.05, -.70, 1.16), o(.45, .70, 1.24))                                        # roof
    for j in (-1, 1):
        for a, b in (((.95, .80), (.45, .66)), ((-.30, .80), (-.30, .68)), ((-1.45, .80), (-1.05, .66))):
            B.bar(c, o(a[0], j*a[1], .84), o(b[0], j*b[1], 1.20), .1)                          # pillars
        B.box("dark", o(2.20, j*.50-.16, .54), o(2.29, j*.50+.16, .64))                     # empty headlights
        B.box("rust", o(-2.29, j*.55-.14, .58), o(-2.20, j*.55+.14, .68))                   # tail lights, rusted
    B.box("trim", o(2.20, -.86, .32), o(2.33, .86, .50)); B.box("trim", o(-2.33, -.86, .32), o(-2.20, .86, .50))   # bumpers
    B.box("dark", o(2.22, -.28, .52), o(2.28, .28, .64))                                     # grille
    if crushed: B.bar(c, o(1.0, 0, .92), o(2.1, 0, .72), 1.5, .08)   # bonnet bent up
    if top: L.cyl(None, o(-.4, .3, 1.22), o(-.4, .3, 1.36), .07, 8)                          # warm lamp on the roof
if VARIANT < 4:
    n = VARIANT+1; cols = ["grey", "red", "blue", "yellow", "red", "blue"][VARIANT-1:VARIANT-1+n]
    off = [(.05, -.36), (-.05, .34), (.08, -.20), (-.06, .10)]
    for k in range(n): car(cols[k], *off[k], k*1.22, crushed=k % 2 == 1, top=k == n-1)
else:                                                                                         # pressed cube: squashed layers of cars, straps
    for k, c in enumerate(["chassis", "red", "grey", "blue", "rust"]):
        s = .04*(-1)**k
        B.box(c, (-1.20+s, -1.20-s, k*.37), (1.20+s, 1.20-s, k*.37+.39))
    for k, c in enumerate(["red", "blue", "grey", "yellow"]):                                 # crumpled panels poking out
        x, y = [(-1.25, -.6), (1.25, .4), (.3, -1.25), (-.5, 1.25)][k]
        B.box(c, (x-.07 if abs(x) > 1 else x-.5, y-.5 if abs(x) > 1 else y-.07, .25+k*.35), (x+.07 if abs(x) > 1 else x+.5, y+.5 if abs(x) > 1 else y+.07, .45+k*.35))
    B.box("trim", (1.18, -.9, .55), (1.30, .7, .72))                                          # bumper sticking out
    for y in (-.55, .55): B.box("chassis", (-1.24, y-.05, -.0), (1.24, y+.05, 1.89))          # straps across
    B.box("chassis", (-.05, -1.24, 0), (.05, 1.24, 1.89))
    L.cyl(None, (.85, .85, 1.83), (.85, .85, 1.90), .06, 8)                                   # small warm lamp on top
t = sum(len(f)-2 for p in (B, L) for f in p.f); assert t <= 1500, t
finish(B, L)
