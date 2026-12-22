# Kiri_Lamp_DoubleArm: tall square wooden post, thicker below, with two zigzag iron arms and a square lattice lantern on each; key-pattern brackets under the arms.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriLamps"))
from kit import *
sheet(); B, G = Faces(), Faces()                                       # Body, Light
B.beam((0, 0, 0), (0, 0, 1.0), (.2, .2), caps=""); B.beam((0, 0, 1.0), (0, 0, 1.08), (.2, .2), (.125, .125), caps="")      # thick foot and its shoulder
B.beam((0, 0, 1.08), (0, 0, 4.62), (.125, .125), (.115, .115), caps="")
B.beam((0, 0, .02), (0, 0, .16), (.225, .225), strip="iron")                                                             # iron shoe
B.beam((0, 0, 4.6), (0, 0, 4.76), (.165, .165)); B.beam((0, 0, 4.76), (0, 0, 4.8), (.165, .165), (.07, .07), caps="1")       # post head
LX, LT = .43, 4.2                                                      # lantern centre, top of its panes
for s in (-1, 1):
    arm = [(s*.03, 0, 4.45), (s*.2, 0, 4.56), (s*LX, 0, 4.42), (s*.64, 0, 4.54)]
    B.path(arm, .036, .036, caps="1")
    B.beam((s*LX, 0, LT+.05), (s*LX, 0, 4.43), (.03, .03), caps="")                                                         # hanger
    B.beam((s*LX, 0, LT-.01), (s*LX, 0, LT+.03), (.4, .4), (.4, .4)); B.beam((s*LX, 0, LT+.03), (s*LX, 0, LT+.085), (.33, .33), (.1, .1), caps="1")      # lid
    B.beam((s*LX, 0, 3.75), (s*LX, 0, 3.785), (.34, .34))                                                                  # floor
    top = panes(B, G, (s*LX, 0), 3.785, LT, .15, .15, [("v", .3), ("v", .7), ("h", .2), ("h", .5), ("h", .8)])
    G.wire(top, (s*LX, 0, LT+.01), (s*LX, 0, 4.42), (s*.2, 0, 4.56), (0, 0, 4.45))
    for z, m in ((4.1, -1), (3.86, 1)):                                 # key-pattern scroll: out from the post, back round on itself
        k = [(.05, 0), (.235, 0), (.235, .1), (.125, .1), (.125, .045)]
        B.path([(s*a, 0, z+m*b) for a, b in k], .022, .022, caps="1")
finish(B, G)
