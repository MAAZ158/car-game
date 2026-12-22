# Kiri_Lamp_FourArm: heavy square wooden post with four braced arms; a tapered iron lantern hangs from a hook under each. The photo has no foot: the stone base is ours.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriLamps"))
from kit import *
sheet(); B, G = Faces(), Faces()                                       # Body, Light
H, R, LX = 4.5, 1.2, .98                                               # height, arm reach, lantern axis
B.beam((0, 0, 0), (0, 0, .22), (.46, .46), (.42, .42), strip="stone", caps="1"); B.beam((0, 0, .22), (0, 0, .4), (.27, .27), strip="iron", caps="1")
B.beam((0, 0, .2), (0, 0, H), (.2, .2), caps="1")
for k in range(4):
    d = Matrix.Rotation(k*pi/2, 3, 'Z')@-Y; p = lambda r, z: d*r+Z*z; c = tuple((d*LX)[:2])
    B.beam(p(.1, H-.09), p(R, H-.09), (.12, .14), (.12, .12), caps="1"); B.beam(p(LX-.1, H-.09), p(LX+.1, H-.09), (.145, .16), strip="iron")
    B.beam(p(.06, 3.72), p(.52, H-.13), (.075, .09), caps="")                                                              # brace
    B.beam(p(.1, 3.8), p(.135, 3.8), (.05, .05), strip="iron", caps="1")
    B.beam(p(LX, 4.1), p(LX, H-.16), (.028, .028), strip="iron", caps="")                                                   # hook
    B.beam(p(LX, 4.0), p(LX, 4.03), (.46, .46), strip="iron"); B.beam(p(LX, 4.03), p(LX, 4.12), (.4, .4), (.07, .07), strip="iron", caps="1")
    top = panes(B, G, c, 3.6, 4.0, .125, .18, [], post=.03, strip="iron")
    B.beam(p(LX, 3.57), p(LX, 3.6), (.33, .33), strip="iron"); B.beam(p(LX, 3.57), p(LX, 3.5), (.24, .24), (.04, .04), strip="iron", caps="1")
    G.wire(top, p(LX, 4.01), p(LX, H-.09), p(0, H-.09))
finish(B, G)
