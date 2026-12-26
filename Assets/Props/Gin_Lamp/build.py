# Ginmon double street lamp after the owner's picture: bronze pole, round foot, arm with two square lanterns (glowing boxes under wide roofs).
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
colours(bronze=(150, 105, 55, "metal"))
B, L = Piece("Body"), Piece("Lamps")
B.cyl("bronze", (0, 0, 0), (0, 0, .18), .22, 8, .18)                        # round foot, 0.44 wide
B.cyl("bronze", (0, 0, .16), (0, 0, 5.37), .07, 6)                          # pole
B.cyl("bronze", (0, 0, 2.20), (0, 0, 2.30), .095, 6)                        # collar
B.cyl("bronze", (0, 0, 5.35), (0, 0, 5.60), .10, 6, .03)                    # top finial
B.box("bronze", (-.66, -.04, 5.05), (.66, .04, 5.13))                       # arm
for x in (-.625, .625):
    B.box("bronze", (x-.04, -.04, 4.97), (x+.04, .04, 5.06))               # hanger
    B.prism("bronze", [(x-.275, 4.87), (x+.275, 4.87), (x+.09, 4.985), (x-.09, 4.985)], -.275, .275)   # wide sloped roof, 0.55 across
    B.box("bronze", (x-.18, -.18, 4.40), (x+.18, .18, 4.46))                # bottom plate
    L.box(None, (x-.15, -.15, 4.45), (x+.15, .15, 4.885))                   # glowing lantern
finish(B, L)
