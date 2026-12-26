# Ginmon cafe after the owner's picture: one-storey glass pavilion, glass front and both sides, marble back, glowing roof band, real cafe inside.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Building"))
from building import *
b = Building(11.20, 7.84, [4.2], parapet=.80)
b.face("front", 0, [("glass", 3.5, 3), ("door", 2.2), ("glass", 3.5, 3)])
b.face("right", 0, [("glass", 1, 4)]); b.face("left", 0, [("glass", 1, 4)])
b.face("back", 0, [("stone", 1)])
b.room(0, "cafe")
# more cafe inside (the kit's cafe: counter and bottle shelf at the back, one row of tables at the front, two trees)
D = b.d-T_; Y1 = min(D, -b.d+7.5); Z0, Z1 = .03, 4.2-.06; R, L = b.rooms, b.light
R.box("floor", (-2.03, Y1-1.575, Z0), (2.03, Y1-1.545, Z0+1.03))           # marble front on the counter
R.box("silver", (-1.35, Y1-1.45, Z0+1.07), (-.75, Y1-1.12, Z0+1.50))         # coffee machine
R.box("black", (-1.28, Y1-1.47, Z0+1.12), (-.82, Y1-1.40, Z0+1.22))          # its drip tray
R.box("cream", (.55, Y1-1.48, Z0+1.07), (1.55, Y1-1.12, Z0+1.42))            # pastry case
L.box(None, (.6, Y1-1.50, Z0+1.12), (1.5, Y1-1.47, Z0+1.38))                # its lit glass front
L.box(None, (-2.0, Y1-.06, Z0+2.38), (2.0, Y1+.01, Z0+2.42))                 # glowing line under the back shelf
for x in (-3.3, 3.3):                                                       # a second row of tables with chairs and pendants
    y = -D+3.0; R.cyl("gold", (x, y, Z0-.01), (x, y, Z0+.74), .16, 8, .05); R.cyl("white", (x, y, Z0+.72), (x, y, Z0+.79), .45, 12)
    for q in (-.72, .72):
        k = "cream" if q < 0 else "cognac"; R.box(k, (x+q-.23, y-.23, Z0+.40), (x+q+.23, y+.23, Z0+.50)); R.box(k, (x+q-.23, y+.17, Z0+.46), (x+q+.23, y+.24, Z0+.95))
        R.cyl("black", (x+q, y, Z0-.01), (x+q, y, Z0+.42), .20, 6, .04)
    R.box("black", (x-.012, y-.012, Z1-1.05), (x+.012, y+.012, Z1+.01)); R.turned("lampshade", [(.2, -1.26), (.09, -1.0)], (x, y, Z1), 8)
for x in (-2.75, 2.75):                                                     # trees in white pots beside the counter, as in the picture
    y = Y1-1.0; R.cyl("white", (x, y, Z0-.01), (x, y, Z0+.48), .22, 8, .18); R.cyl("wood", (x, y, Z0+.45), (x, y, Z0+.95), .03, 4)
    for i, (dx, dy, q, k) in enumerate(((0, 0, 1.15, .6), (.16, -.1, .85, .42), (-.17, .08, .95, .45))):
        R.turned("leaf" if i % 2 else "leaf2", [(0, -k*.55), (k*.62, -k*.05), (k*.42, k*.45), (0, k*.75)], (x+dx, y+dy, Z0+q), 6)
b.finish()
