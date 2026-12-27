# Kita lantern post after the owner's picture: wooden post, stone foot, square paper lantern, tiny tiled roof. 150 triangles.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
colours(wood=(72, 52, 38, "wood"), stone=(142, 140, 132, "stone"), tile=(64, 72, 86, "slats"), ridge=(56, 62, 74, "metal"))
B, L = Piece("Body"), Piece("Lamps")
B.box("stone", (-.20, -.20, 0), (.20, .20, .18)); B.box("wood", (-.07, -.07, .16), (.07, .07, 2.32))
B.prism("tile", [(-.35, 2.27), (.35, 2.27), (.35, 2.33), (0, 2.58), (-.35, 2.33)], -.35, .35)      # tiny gable roof, ridge front to back
B.box("ridge", (-.05, -.35, 2.54), (.05, .35, 2.66))
y0, y1 = -.35, -.06                                                       # lantern on the front of the post
B.box("wood", (-.15, y0, 1.68), (.15, y1+.01, 1.73)); B.box("wood", (-.15, y0, 2.05), (.15, y1+.01, 2.10))
for x in (-.135, .135):
    for y in (y0+.015, y1-.005): B.bar("wood", (x, y, 1.72), (x, y, 2.06), .03)
L.box(None, (-.12, y0+.03, 1.72), (.12, y1-.01, 2.06))
finish(B, L)
