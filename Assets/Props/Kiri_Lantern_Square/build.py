# Kiri_Lantern_Square: square wooden lantern with paper panes behind a 2 x 3 grid, a low hipped lid and a rope handle. Stands on its feet or hangs from the handle.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriLamps"))
from kit import *
sheet(); B, G = Faces(), Faces()                                       # Body, Light
for sx in (-1, 1):
    for sy in (-1, 1): B.beam((sx*.205, sy*.205, 0), (sx*.19, sy*.19, .1), (.06, .06), (.05, .05), strip="light")                # feet
for k in range(4):
    d = Matrix.Rotation(k*pi/2, 3, 'Z'); B.beam(d@Vector((-.19, -.195, .065)), d@Vector((.19, -.195, .065)), (.04, .055), strip="light", caps="")
B.beam((0, 0, .08), (0, 0, .105), (.42, .42), strip="light")
top = panes(B, G, (0, 0), .105, .52, .165, .165, [("v", .5, .022), ("h", .04, .035), ("h", .34, .018), ("h", .64, .018), ("h", .95, .045)], post=.05, strip="light")
B.beam((0, 0, .515), (0, 0, .545), (.55, .55), strip="light"); B.beam((0, 0, .545), (0, 0, .62), (.52, .52), (.16, .16), strip="light", caps="1"); B.beam((0, 0, .62), (0, 0, .665), (.075, .075), strip="light", caps="1")
G.wire(top, (0, 0, .53))
loop = [(.055*q, 0, z) for q, z in ((-1, .615), (-1.45, .69), (-1.15, .765), (0, .787), (1.15, .765), (1.45, .69), (1, .615))]
B.path(loop, .026, .026, "rope", "")
finish(B, G)
