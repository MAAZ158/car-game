import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
colours(red=(150, 58, 46, "metal"), yellow=(196, 160, 62, "metal"), blue=(72, 108, 146, "metal"), slide=(78, 120, 160, "gloss"),
        chain=(125, 125, 128, "metal"), wood=(118, 88, 60, "planks"), seat=(96, 72, 50, "wood"), conc=(150, 148, 142, "concrete"))
B, S = Piece("Body"), Piece("Swings")
pad = lambda x, y, s=.12: B.box("conc", (x-s, y-s, 0), (x+s, y+s, .08))

# slide tower: posts, deck, gable roof
TX0, TX1, TY0, TY1, DZ = -1.5, -.3, -.85, .35, 1.2
for x in (TX0, TX1):
    for y in (TY0, TY1): B.cyl("red", (x, y, .02), (x, y, 2.75), .05, 8); pad(x, y)
B.box("wood", (TX0-.04, TY0-.04, DZ-.06), (TX1+.04, TY1+.04, DZ))
B.prism("yellow", [(TX0-.2, 2.68), (TX1+.2, 2.68), ((TX0+TX1)/2, 3.64)], TY0-.12, TY1+.12)
for x in (TX0, TX1):                                       # side rails
    B.bar("red", (x, TY0, 2.05), (x, TY1, 2.05), .04)
    for k in range(1, 5): y = TY0+k*(TY1-TY0)/5; B.bar("red", (x, y, DZ-.02), (x, y, 2.07), .03)
for x in (-1.2, -.6): B.bar("yellow", (x, TY0, DZ-.02), (x, TY0, 2.0), .035)      # slide entrance arch
B.bar("yellow", (-1.22, TY0, 2.0), (-.58, TY0, 2.0), .04)
# slide
B.bar("slide", (-.9, TY0+.02, DZ-.02), (-.9, -3.3, .36), .5, .04); B.bar("slide", (-.9, -2.97, .36), (-.9, -3.45, .32), .5, .04)
for sx in (-.27, .27):
    B.bar("slide", (-.9+sx, TY0+.02, DZ+.06), (-.9+sx, -3.3, .44), .04, .18); B.bar("slide", (-.9+sx, -2.97, .44), (-.9+sx, -3.45, .40), .04, .18)
for x in (-1.08, -.72): B.cyl("blue", (x, -3.3, .02), (x, -3.3, .34), .03, 6); pad(x, -3.3, .07)
# stairs at the back
for x in (-1.42, -.38): B.bar("red", (x, TY1-.05, DZ), (x, 3.25, .08), .05, .12)
for k in range(1, 7):
    t = k/7; B.box("wood", (-1.4, TY1+t*(3.25-TY1)-.11, DZ*(1-t)-.03), (-.4, TY1+t*(3.25-TY1)+.11, DZ*(1-t)))
for x in (TX0, TX1):
    B.bar("red", (x, TY1, 2.05), (x, 3.3, .9), .04); B.cyl("red", (x, 3.3, .02), (x, 3.3, .92), .04, 8); pad(x, 3.3, .1)
# bridge to the dome
B.box("wood", (-2.72, -.32, .58), (-1.46, .22, .66)); B.bar("red", (TX0, TY0, .62), (TX0, TY1, .62), .04); B.cyl("red", (-2.25, -.05, .02), (-2.25, -.05, .6), .04, 8); pad(-2.25, -.05, .09)
# climbing dome
C, R, cols = Vector((-3.6, 0, 0)), 1.25, ("red", "yellow", "blue")
rings = [[C+Vector((r*cos(radians(36*i+18*k)), r*sin(radians(36*i+18*k)), z)) for i in range(10)]
         for k, (r, z) in enumerate(((R, .06), (R*cos(radians(30)), R*sin(radians(30))), (R*cos(radians(60)), R*sin(radians(60)))))]
top = C+Vector((0, 0, R)); n = 0
def rod(a, b):
    global n; d = (b-a).normalized()*.03; B.bar(cols[n % 3], a-d, b+d, .04); n += 1
for k, ring in enumerate(rings):
    for i in range(10):
        rod(ring[i], ring[(i+1) % 10])
        if k < 2: rod(ring[i], rings[k+1][i]); rod(ring[i], rings[k+1][(i-1) % 10] if k % 2 == 0 else rings[k+1][(i+1) % 10])
        else: rod(ring[i], top)
for p in rings[0]: pad(p.x, p.y, .09)
# swing frame: beam from the tower to an A-frame
SY = -.25
B.bar("red", (TX1, TY0, 2.25), (TX1, TY1, 2.25), .06); B.cyl("red", (TX1-.03, SY, 2.25), (4.83, SY, 2.25), .06, 12)
for dy in (-1.3, 1.3): B.cyl("blue", (4.8, SY+dy, .02), (4.8, SY, 2.3), .05, 8); pad(4.8, SY+dy)
B.bar("yellow", (4.8, SY-.85, .78), (4.8, SY+.85, .78), .04)
for cx in (1.5, 3.3):                                      # swings: chains and seats
    for dx in (-.2, .2): S.bar("chain", (cx+dx, SY, .48), (cx+dx, SY, 2.27), .02)
    S.box("seat", (cx-.25, SY-.1, .45), (cx+.25, SY+.1, .5))
finish(B, S)
