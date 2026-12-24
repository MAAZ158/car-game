import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
paint = {1: (18, 18, 20), 2: (228, 178, 22), 3: (28, 96, 56)}[VARIANT]
colours(paint=paint+("gloss",), glass=(36, 40, 46, "gloss"), tyre=(22, 22, 22), hub=(172, 174, 178, "metal"), chrome=(165, 167, 170, "metal"),
        grille=(58, 60, 64, "metal"), orange=(232, 120, 20, "gloss"), under=(30, 30, 32))
B, L, T = Piece("Body"), Piece("Lamps"), Piece("TailLamps")
# length runs along y, front at -y
for y0, y1 in ((-2.30, -1.78), (1.78, 2.30)): B.box("paint", (-.85, y0, .28), (.85, y1, .84))   # front and rear ends
B.box("paint", (-.845, -1.80, .60), (.845, 1.80, .835))                                     # waist over the wheels: arches
B.box("paint", (-.74, -1.80, .27), (.74, 1.80, .62))                                        # narrow sill between the wheels
B.prism("paint", [(-2.30, .84), (2.30, .84), (2.30, .86), (1.32, .87), (-.98, .87), (-2.30, .85)][::-1], -.84, .84, axis="x")  # hood and boot lids, a little crown
B.prism("glass", [(-.98, .85), (1.30, .85), (.88, 1.38), (-.36, 1.38)], -.73, .73, axis="x")   # greenhouse, dark windows
B.box("paint", (-.72, -.40, 1.37), (.72, .93, 1.42))                                       # roof
B.box("paint", (-.745, .22, .85), (.745, .32, 1.39))                                       # B pillars
B.box("under", (-.80, -1.95, .16), (.80, 1.95, .29))                                       # dark underside between the wheels
for y in (-1.40, 1.40):                                                                    # wheels
    for s in (-1, 1):
        B.cyl("tyre", (s*.64, y, .32), (s*.84, y, .32), .32, 14)
        B.cyl("hub", (s*.83, y, .32), (s*.85, y, .32), .19, 12)
for y0, y1 in ((-2.34, -2.22), (2.22, 2.34)): B.box("chrome", (-.86, y0, .30), (.86, y1, .46))   # bumpers
B.box("chrome", (-.855, -2.1, .52), (.855, 2.1, .555))                                     # side trim line
B.box("grille", (-.36, -2.315, .50), (.36, -2.28, .74))                                    # grille
for s in (-1, 1):
    B.box("orange", (s*.55, -2.36, .35), (s*.78, -2.33, .41))                              # indicators in the bumper
    L.box(None, (s*.40, -2.315, .54), (s*.76, -2.29, .72))                                 # headlights
    T.box(None, (s*.30, 2.29, .58), (s*.80, 2.315, .72))                                   # tail lights
    B.bar("grille", (s*.72, -1.50, .84), (s*.72, -1.50, 1.0), .025)                        # fender mirror stalk
    B.box("grille", (s*.66, -1.53, .98), (s*.78, -1.47, 1.08))                             # fender mirror
L.box(None, (-.22, .02, 1.41), (.22, .20, 1.60))                                           # roof sign, lit
finish(B, L, T)
