import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
paint = {1: (236, 237, 237), 2: (176, 179, 183), 3: (92, 140, 190), 4: (184, 208, 170)}[VARIANT]
colours(paint=paint+("gloss",), glass=(36, 40, 46, "gloss"), tyre=(22, 22, 22), hub=(172, 174, 178, "metal"), black=(34, 35, 37),
        grille=(70, 72, 76, "metal"), orange=(232, 120, 20, "gloss"), line=(120, 122, 125))
B, L, T = Piece("Body"), Piece("Lamps"), Piece("TailLamps")
# length along y, front at -y; the body seen from the side
B.prism("paint", [(-1.70, .50), (1.70, .50), (1.70, 1.84), (1.64, 1.90), (-1.24, 1.90), (-1.40, 1.82), (-1.70, .98)], -.75, .75, axis="x")
B.box("black", (-.64, -1.40, .24), (.64, 1.40, .52))                                         # sill and underside between the wheels
for y0, y1 in ((-1.74, -1.48), (1.48, 1.73)): B.box("black", (-.76, y0, .22), (.76, y1, .56))  # black bumpers
o = Vector((0, -.0113, .004)); p0, p1 = Vector((0, -1.685, 1.022)), Vector((0, -1.415, 1.778))
B.prism("glass", [(p0.y, p0.z), (p1.y, p1.z), (p1.y+o.y, p1.z+o.z), (p0.y+o.y, p0.z+o.z)], -.66, .66, axis="x")   # windscreen on the slope
for s in (-1, 1):
    B.box("glass", (s*.745, -1.36, 1.12), (s*.758, -.68, 1.70))                              # cab door windows
    for y in (-.64, .44): B.box("line", (s*.745, y-.006, .56), (s*.753, y+.006, 1.80))       # door and side panel seams
    B.box("black", (s*.745, .40, .78), (s*.758, 1.62, .82))                                  # rub strip
    for y in (-1.05, 1.10):                                                                  # wheels
        B.cyl("tyre", (s*.54, y, .27), (s*.74, y, .27), .27, 14)
        B.cyl("hub", (s*.73, y, .27), (s*.75, y, .27), .15, 12)
    B.box("orange", (s*.50, -1.755, .40), (s*.68, -1.735, .46))                              # indicators
    L.box(None, (s*.44, -1.715, .62), (s*.68, -1.685, .80))                                  # headlights
    T.box(None, (s*.60, 1.685, .64), (s*.72, 1.715, 1.06))                                   # tall tail lights
    B.bar("black", (s*.70, -1.38, 1.30), (s*.76, -1.38, 1.30), .03)                          # mirror arm
    B.box("black", (s*.74, -1.42, 1.18), (s*.78, -1.34, 1.38))                               # mirror
B.box("grille", (-.36, -1.715, .64), (.36, -1.695, .78))                                     # grille
T.box(None, (-.12, 1.685, 1.78), (.12, 1.715, 1.84))                                         # high stop light
finish(B, L, T)
