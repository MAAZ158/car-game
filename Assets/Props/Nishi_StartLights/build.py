import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
colours(steel=(78, 80, 82, "metal"), concrete=(150, 146, 136, "concrete"), dark=(40, 40, 42, "metal"), rust=(112, 70, 44, "metal"))
B, A, Gr, Rd, L = Piece("Body"), Piece("Amber"), Piece("Green"), Piece("Red"), Piece("Lamps")
B.box("concrete", (-.42, -.42, 0), (.42, .42, .3))                                     # foot
B.box("steel", (-.07, -.07, .28), (.07, .07, 3.56))                                    # post
for z in (3.58, 3.34): B.box("steel", (-.42, -.05, z-.05), (.42, .05, z+.05))         # cross bars
for z in (3.42, 3.18):
    for s in (-1, 1): L.box(None, (s*.18 if s > 0 else -.38, -.06, z), (.38 if s > 0 else -.18, .06, z+.125))   # staging bulbs under the bars
B.box("dark", (-.12, -.09, 1.0), (.12, .09, 1.4))                                      # junction box
for i, (z, part) in enumerate(((2.95, A), (2.66, A), (2.37, A), (2.08, Gr), (1.79, Rd))):
    for s in (-1, 1):
        x0, x1 = sorted((s*.06, s*.38)); B.box("dark", (x0, -.13, z-.13), (x1, .13, z+.13))       # lamp housing, open both sides
        part.cyl(None, (s*.24, -.155, z), (s*.24, .155, z), .1, 6)                     # lens, lit on both sides
t = sum(len(f)-2 for p in (B, A, Gr, Rd, L) for f in p.f); assert t <= 500, t
finish(B, A, Gr, Rd, L)
