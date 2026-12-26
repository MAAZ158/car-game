# Ginmon fountain after the owner's picture, without water (owner's wish): marble basin, bronze rims, glowing lines, two bronze bowls on columns.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
colours(marble=(226, 216, 198), bronze=(180, 130, 60, "metal"))
B, L = Piece("Body"), Piece("Lamps")
B.turned("marble", [(0, .03), (2.95, .03), (2.95, .74), (2.78, .74), (2.78, .28), (0, .28)])   # basin: wall and dry floor
B.ring("bronze", (0, 0, .05), 2.94, .10, 16)                                # bronze foot band
L.ring(None, (0, 0, .12), 2.955, .04, 16)                                   # glowing line above it
B.ring("bronze", (0, 0, .78), 2.90, .12, 16)                                # bronze rim on the basin wall
B.cyl("bronze", (0, 0, .27), (0, 0, 1.45), .32, 10)                         # lower column
B.turned("bronze", [(.35, 1.40), (1.55, 1.62), (1.55, 1.72), (0, 1.72)], sides=12)   # middle bowl
R = Piece("BowlLamp"); R.ring(None, (0, 0, 1.64), 1.565, .05, 12)                                # glowing line round its rim
B.cyl("bronze", (0, 0, 1.70), (0, 0, 2.25), .20, 10)                        # upper column
B.turned("bronze", [(.25, 2.18), (.85, 2.33), (.85, 2.41), (0, 2.41)], sides=12)     # top bowl
B.cyl("bronze", (0, 0, 2.39), (0, 0, 2.60), .08, 8, .04)                    # spout
finish(B, L, R)
