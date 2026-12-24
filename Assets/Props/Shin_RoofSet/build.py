import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
colours(unit=(212, 212, 206), grille=(52, 54, 58, "metal"), concrete=(150, 148, 142), steel=(132, 135, 140, "metal"), tank=(198, 196, 188), pipe=(182, 184, 186, "metal"))
B, L = Piece("Body"), Piece("Lamp")
if VARIANT == 1:                                                     # two cooling units on concrete rails, fans to the front
    for x0, x1, h in ((-1.30, -.32, .80), (-.22, 1.30, .98)):
        for xa in (x0+.12, x1-.24): B.box("concrete", (xa, -.40, 0), (xa+.12, .40, .20))
        B.box("unit", (x0, -.22, .19), (x1, .22, h))
        c = (x0+x1)/2-.08; z = (.19+h)/2; r = min(h-.19, x1-x0)*.42
        B.cyl("grille", (c, -.21, z), (c, -.235, z), r, 16)          # fan guard
        B.cyl("unit", (c, -.23, z), (c, -.245, z), r*.22, 8)        # fan hub
        L.box(None, (x1-.14, -.235, h-.10), (x1-.10, -.21, h-.07))   # small red power light
    B.bar("pipe", (-.40, .05, .40), (-.10, .05, .40), .05)           # pipes between the units
    B.bar("pipe", (-.40, .12, .32), (-.10, .12, .32), .05)
elif VARIANT == 2:                                                   # water tank on a steel stand
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box("concrete", (sx*.85-.25, sy*.85-.25, 0), (sx*.85+.25, sy*.85+.25, .15))
            B.box("steel", (sx*.85-.06, sy*.85-.06, .12), (sx*.85+.06, sy*.85+.06, 1.22))
    for a, b in (((-.85, -.85), (.85, -.85)), ((.85, -.85), (.85, .85)), ((.85, .85), (-.85, .85)), ((-.85, .85), (-.85, -.85))):
        B.bar("steel", (a[0], a[1], 1.16), (b[0], b[1], 1.16), .08)                     # top frame
        B.bar("steel", (a[0], a[1], .2), (b[0], b[1], 1.12), .05)                       # one brace each side
    B.cyl("tank", (0, 0, 1.18), (0, 0, 3.30), .98, 12)
    B.cyl("tank", (0, 0, 2.20), (0, 0, 2.26), 1.0, 12)                                  # band
    B.cyl("tank", (0, 0, 3.28), (0, 0, 3.53), .98, 12, .34)                             # cone roof
    B.cyl("tank", (0, 0, 3.51), (0, 0, 3.60), .30, 8)                                   # lid
    B.cyl("pipe", (1.08, 0, .15), (1.08, 0, 3.05), .06, 6)                              # pipe down the side
    B.bar("pipe", (.90, 0, 3.0), (1.12, 0, 3.0), .1)
    L.box(None, (1.04, -.04, 3.05), (1.12, .04, 3.11))                                  # small red lamp on the pipe
else:                                                                # antenna mast with a red warning lamp
    B.box("concrete", (-.40, -.40, 0), (.40, .40, .30))
    B.cyl("steel", (0, 0, .25), (0, 0, 5.82), .07, 8)
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)): B.bar("steel", (sx*.32, sy*.32, .28), (sx*.02, sy*.02, 1.7), .05)   # tripod legs
    B.bar("steel", (-1.5, 0, 4.4), (1.5, 0, 4.4), .05)                                  # cross arm
    for x in (-1.4, -1.1, -.8, -.5, .5, .8, 1.1, 1.4): B.bar("steel", (x, -.25, 4.4), (x, .25, 4.4), .025)   # aerial elements
    B.box("steel", (.06, -.10, 3.5), (.24, .10, 3.8))                                   # junction box
    B.cyl("steel", (0, 0, 5.75), (0, 0, 5.84), .1, 8)                                   # collar
    L.cyl(None, (0, 0, 5.82), (0, 0, 6.0), .09, 8)                                      # red warning lamp
n = sum(len(f)-2 for p in (B, L) for f in p.f); assert n <= 400, n
finish(B, L)
