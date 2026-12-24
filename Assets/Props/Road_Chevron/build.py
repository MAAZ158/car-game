import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
colours(white=(235, 235, 232, "gloss"), red=(190, 22, 26, "gloss"), grey=(105, 107, 110, "metal"), pole=(190, 22, 26, "bands"))
B = Piece("Body")
B.box("grey", (-.15, -.05, 0), (.15, .05, .04))                 # foot plate
B.cyl("pole", (0, .01, .02), (0, .01, 1.4), .035, 6)            # post, into the panel
B.box("grey", (-.4, -.04, 1.0), (.4, -.015, 1.8))               # back plate
B.box("red", (-.39, -.045, 1.01), (.39, -.03, 1.79))            # red border
B.box("white", (-.36, -.048, 1.04), (.36, -.04, 1.76))          # white face
s = -1 if VARIANT == 1 else 1                                   # V1 points left, V2 right
B.prism("red", [(s*x, z) for x, z in ((-.24, 1.68), (-.06, 1.68), (.22, 1.40), (-.06, 1.12), (-.24, 1.12), (.04, 1.40))][::s], -.05, -.044)
assert len(B.f) and sum(len(f)-2 for f in B.f) <= 100, "over 100 triangles"
finish(B)
