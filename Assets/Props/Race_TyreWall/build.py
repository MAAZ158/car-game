import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
colours(red=(180, 26, 28), white=(214, 214, 210), hole=(18, 18, 20))
B = Piece("Body")
R = .3/cos(pi/8)                                                  # 8 sides, flats 0.30 from the middle: stacks touch, ends flat at x = +-1.2
for i, x in enumerate((-.9, -.3, .3, .9)):
    c = "red" if i % 2 == 0 else "white"
    for j, (z0, z1) in enumerate(((0, .40), (.39, .81), (.80, 1.2))):
        B.cyl(c, (x, 0, z0), (x, 0, z1), R-(.02 if j == 1 else 0), 8)     # middle tyre 2 cm thinner: reads as separate tyres, no shared faces
    B.cyl("hole", (x, 0, 1.19), (x, 0, 1.205), .19, 8)                     # dark hole on top
finish(B)
