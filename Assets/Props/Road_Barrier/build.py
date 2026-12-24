import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
colours(red=(190, 24, 26), white=(226, 226, 222))
B = Piece("Body")
OUT = [(-.25, 0), (.25, 0), (.25, .2), (.12, .68), (.11, .8), (-.11, .8), (-.12, .68), (-.25, .2)]     # wide foot, sloped sides, top band
small = [(y*(1-.01/.25), z*(1-.01/.8)) for y, z in OUT]           # red blocks 1 cm inside the white ones: no shared faces
E = [-1, -.6, -.2, .2, .6, 1]                                     # block edges along x; ends exact so barriers join end to end
for i in range(5):
    if i % 2: B.prism("white", OUT, E[i]-.015, E[i+1]+.015, axis="x")
    else: B.prism("red", small, E[i], E[i+1], axis="x")
finish(B)
