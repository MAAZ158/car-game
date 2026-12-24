# Art wall behind the reception desk: marble front with a round picture (art.py) in a bronze frame, light ring round it, bronze slats at both sides, stone panels at the back.
import sys, os; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, os.path.join(H_, "..", "_Deal")]
from deal import *
from art import picture
sheet(); picture("Deal_ArtWall_Picture.png"); B, A, L = Faces(), Faces(), Faces(); W, T, F0, BK, CX, CZ = 1.55, 3.90, -.055, .085, 1.10, 2.16      # half width, top, front, back, half of the marble, middle of the picture
block(B, (-1.59, -.14, 0), (1.59, .14, .04), "bronze", "z"); block(B, (-1.60, -.15, .04), (1.60, .15, .17), "marble", "", .4)      # foot
quad(B, [(CX, F0, .17), (CX, F0, T), (-CX, F0, T), (-CX, F0, .17)], "marble", -Y, .3, .2)      # marble front, the pattern turned upright
quad(B, [(-W, F0, T), (W, F0, T), (W, BK, T), (-W, BK, T)], "marble", Z, 1, 1)
for s in (-1, 1):
    quad(B, [(s*W, F0, .17), (s*W, F0, T), (s*W, BK, T), (s*W, BK, .17)], "bronze", X*s); a, b = sorted((s*CX, s*W)); B.add([(a, F0, .17), (b, F0, .17), (b, F0, T), (a, F0, T)], [S("dark", i, j) for i, j in Q4], -Y)
    for k in range(6): x = s*(CX+.021+k*(W-CX-.042)/5); block(B, (x-.021, F0-.05, .17), (x+.021, F0, T), "bronze", "zY")      # slats
B.add([(-W, BK, .17), (W, BK, .17), (W, BK, T), (-W, BK, T)], [S("grout", i, j) for i, j in Q4], Y); g, ph = .006, (T-.17)/5      # back: stone panels with dark joints
for i in range(3):
    for k in range(5): x0, z0 = -W+i*2*W/3, .17+k*ph; quad(B, [(x0+2*W/3-g, BK+.005, z0+g), (x0+g, BK+.005, z0+g), (x0+g, BK+.005, z0+ph-g), (x0+2*W/3-g, BK+.005, z0+ph-g)], "stone", Y, i*1.9+k*.83)
K = 64; q = lambda r, k, y: Vector((r*cos(2*pi*k/K), y, CZ+r*sin(2*pi*k/K)))
A.add([q(.955, k, F0-.03) for k in range(K)], [(.5+.4985*cos(2*pi*k/K), .5+.4985*sin(2*pi*k/K)) for k in range(K)], -Y)
for k in range(K):
    out = q(1, k+.5, 0)-Vector((0, 0, CZ))
    for F, (r0, y0), (r1, y1), n in ((B, (.95, F0-.03), (.965, F0-.075), -out-Y*.2), (B, (.965, F0-.075), (1.005, F0-.075), -Y), (B, (1.005, F0-.075), (1.015, F0), out), (L, (1.012, F0-.022), (1.045, F0-.001), out-Y)):      # frame, then the light ring behind it
        F.add([q(r0, k, y0), q(r0, k+1, y0), q(r1, k+1, y1), q(r1, k, y1)], [S("bronze", 6.2*(k+i)/K, .1+.8*j) for i, j in ((0, 0), (1, 0), (1, 1), (0, 1))], n)
weld("Body", B); weld("Picture", A); weld("Light", L)
