# Kiri_Lamp_Festival: slim red pole on a glowing lantern foot, two boards with upturned ends at different heights, a string of three paper lanterns under each, one on top.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriLamps"))
from kit import *
sheet(); B, G = Faces(), Faces()                                       # Body, Light
def paper(c, z, R=.105, H=.3):
    """a small paper lantern centred at height z, red caps above and below"""
    h = H/2; G.rev([(.055, z-h), (R, z-h*.5), (R, z+h*.5), (.055, z+h)], 7, c); B.rev([(.012, z-h-.035), (.06, z-h+.005)], 7, c, "red"); B.rev([(.06, z+h-.005), (.012, z+h+.035)], 7, c, "red")
    return Vector((c[0]+.055, c[1], z+h)), Vector((c[0]+.055, c[1], z-h))
B.beam((0, 0, 0), (0, 0, .07), (.46, .46), (.45, .45), strip="red", caps="1")
corner = panes(B, G, (0, 0), .07, .74, .2, .135, [("h", .04, .05), ("h", .96, .05)], post=.045, strip="red")
B.beam((0, 0, .74), (0, 0, .78), (.4, .4), strip="red"); B.beam((0, 0, .78), (0, 0, .85), (.3, .3), (.2, .2), strip="red", caps="1"); B.beam((0, 0, .85), (0, 0, .9), (.24, .24), (.12, .12), strip="red")
B.beam((0, 0, .88), (0, 0, 4.62), (.075, .075), (.065, .065), strip="red", caps="1")
a, b = paper((0, 0), 4.81, .11, .29); G.wire(corner, (0, 0, .75), (0, 0, 3.82), (0, 0, 4.16), (0, 0, 4.6), b)
for s, zb, xs, z0 in ((-1, 4.12, .4, 3.3), (1, 4.46, .4, 3.62)):
    pts = [(-s*.24, zb+.0), (s*.34, zb), (s*.58, zb+.03), (s*.77, zb+.13)]                                                     # board, outer end turned up
    B.path([(x, 0, z) for x, z in pts], .26, .035, "red")
    c = (s*xs, 0); B.beam((0, 0, zb-.3), (s*(xs+.1), 0, zb-.3), (.04, .05), strip="red", caps="1"); B.beam((c[0], 0, zb-.02), (c[0], 0, zb-.3), (.035, .035), strip="red", caps="")
    zs = [z0, z0-.38, z0-.76]; B.beam((c[0], 0, zb-.3), (c[0], 0, zs[2]-.3), (.018, .018), strip="red", caps="")
    prev = Vector((c[0], 0, zb-.3)); G.wire((0, 0, zb-.3), prev)
    for z in zs: t, l = paper(c, z); G.wire(prev, (c[0], 0, z+.151), t); G.wire(l, (c[0], 0, z-.152)); prev = Vector((c[0], 0, z-.152))
    B.beam((c[0], 0, zs[2]-.2), (c[0], 0, zs[2]-.36), (.02, .02), (.055, .055), strip="red", caps="1")                         # tassel
finish(B, G)
