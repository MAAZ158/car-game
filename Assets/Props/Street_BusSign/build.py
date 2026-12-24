# Bus stop sign: rounded board with a bus, the stop's name and a timetable on both sides, after Maaz's sheet. Front -Y.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Street"))
from street import *
sheet(); B = Faces(); W, HT, C = .58, 1.38, 1.61; w, h, r = W/2, HT/2, .09
P_ = [(sx*(w-r)+r*cos(a+k*pi/4), C+sz*(h-r)+r*sin(a+k*pi/4)) for sx, sz, a in ((1, 1, 0), (-1, 1, pi/2), (-1, -1, pi), (1, -1, 3*pi/2)) for k in range(3)]
prism(B, P_, -.05, .05, "dark")
for s in (-1, 1): face(B, (0, s*.053, C), X*-s, Z, W-.07, HT-.09, Y*s, "sign", pts=((.06, 0), (.94, 0), (1, .025), (1, .975), (.94, 1), (.06, 1), (0, .975), (0, .025)))
slab(B, (0, 0, .47), (.11, .07, .96), "dark", skip="Z")
slab(B, (0, 0, .02), (.34, .26, .04), "dark", skip="z")
weld("Body", B)
