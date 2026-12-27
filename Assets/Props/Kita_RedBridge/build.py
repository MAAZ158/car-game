# Kita red garden bridge after the owner's picture: smooth arched deck along Y, red rails, stone ends, four lantern posts.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
colours(red=(168, 42, 32), deck=(122, 88, 60, "planks"), stone=(140, 138, 130, "stone"), dark=(70, 50, 36, "wood"))
B, L = Piece("Body"), Piece("Lamps")
H, E, W = .29, 4.40, 1.12                                                 # top of the stone ends, half length of the arch, half path width
Z = lambda y: H+.555*(1+cos(pi*max(-E, min(E, y))/E))                    # deck surface: flat where it meets the stone, 1.40 in the middle
n = 8; ys = [-E+2*E*i/n for i in range(n+1)]
for a, b in zip(ys, ys[1:]):
    B.prism("deck", [(a, Z(a)-.16), (b, Z(b)-.16), (b, Z(b)), (a, Z(a))], -W, W, "x")
    for s in (-1, 1): B.bar("red", (s*(W+.05), a-.01, Z(a)-.08), (s*(W+.05), b+.01, Z(b)-.08), .10, .26)      # red edge beams
ps = [-E+2*E*i/4 for i in range(5)]
for s in (-1, 1):
    x = s*(W+.07)
    for y in ps: B.bar("red", (x, y, Z(y)-.20), (x, y, Z(y)+1.0), .10)
    for a, b in zip(ps, ps[1:]):
        for h in (.92, .48): B.bar("red", (x, a, Z(a)+h), (x, b, Z(b)+h), .08, .07)
for s in (-1, 1):                                                         # stone ends with a step
    B.box("stone", (-1.68, s*(E-.06), 0), (1.68, s*5.30, H)); B.box("stone", (-1.60, s*5.28, 0), (1.60, s*5.60, .15))
    for x in (-1.50, 1.50):                                               # lantern posts
        y = s*4.95; B.bar("dark", (x, y, H-.02), (x, y, 2.32), .10); B.box("dark", (x-.12, y-.12, 2.30), (x+.12, y+.12, 2.34)); B.cyl("dark", (x, y, 2.60), (x, y, 2.80), .19, 4, .03)
        L.box(None, (x-.10, y-.10, 2.33), (x+.10, y+.10, 2.61))
finish(B, L)
