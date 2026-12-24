# Red stop triangle on a post, after Maaz's sheet. Sign to -Y.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Street"))
from street import *
sheet(); B = Faces(); W, HT, C = .84, .728, 2.17                       # sign: width, height, middle
P3 = ((.04, 1), (.96, 1), (1, .955), (.53, .02), (.47, .02), (0, .955)); xz = [((a-.5)*W, C+(b-.5)*HT) for a, b in P3]
prism(B, xz, -.075, -.05, "head"); face(B, (0, -.077, C), X, Z, W, HT, -Y, "stop", pts=P3)
pole(B, (0, 0), .038, .02, C+.30, "steel"); B.rev([(.14, 0), (.14, .025), (.04, .05)], 10, (0, 0), "steel")
for z in (C-.05, C+.22): slab(B, (0, -.03, z), (.14, .05, .04), "steel")
weld("Body", B)
