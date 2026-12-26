# Ginmon glass arcade after the owner's picture: arched glass roof on bronze ribs and side beams, ring lamp. Cars drive through; only the columns collide.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
colours(bronze=(150, 105, 55, "metal"))
g = np.zeros((16, 16, 4)); g[..., :3] = (.78, .82, .84); g[..., 3] = .35
maps("Gin_Arcade_Glass.png", g, None, P["materials"]["glass"], rough=np.full((16, 16), .1))
X, HY, Z0, RISE, N = 5.62, 5.6, 7.5, 2.2, 6
arc = lambda x: Z0+RISE*(1-(x/X)**2)                                       # roof line across the street, top 9.7

def sweep(p, colour, y0, y1, d0, d1):
    """arched slab across the street from y0 to y1, from d0 to d1 above the roof line"""
    xs = np.linspace(-X, X, N+1); v = [(x, y, arc(x)+d) for x in xs for y, d in ((y0, d0), (y1, d0), (y1, d1), (y0, d1))]
    f = [(4*i+j, 4*i+(j+1) % 4, 4*(i+1)+(j+1) % 4, 4*(i+1)+j) for i in range(N) for j in range(4)]+[(3, 2, 1, 0), (4*N, 4*N+1, 4*N+2, 4*N+3)]
    p.solid(colour, v, f)
CL, CR, B, G, L = Piece("Column_L"), Piece("Column_R"), Piece("Body"), Piece("Glass"), Piece("Lamps")
for y in ((-HY+.31,) if VARIANT == 1 else (-HY+.31, HY-.31)):
    for x, C in ((-X, CL), (X, CR)):
        C.cyl("bronze", (x, y, 0), (x, y, 7.0), .2, 8); C.cyl("bronze", (x, y, 0), (x, y, .3), .3, 8); C.box("bronze", (x-.27, y-.27, 6.95), (x+.27, y+.27, 7.2))
for x, C in ((-X, CL), (X, CR)):
    C.box("bronze", (x-.18, -HY, 7.15), (x+.18, HY, 7.55))                 # side beam: joins the columns of one side
    s = 1 if x > 0 else -1; L.box(None, (x-s*.20, -HY+.05, 7.18), (x-s*.17, HY-.05, 7.60))   # light line on the inner face
for y in (-HY+.07, 0, HY-.07): sweep(B, "bronze", y-.07, y+.07, -.08, .10)  # arched ribs
for y in (-HY+.07, HY-.07): sweep(L, None, y-.05, y+.05, -.12, -.07)          # light under the end ribs: one loop with the side lines
for x in (-3.0, 3.0): B.box("bronze", (x-.05, -HY+.01, arc(x)-.06), (x+.05, HY-.01, arc(x)+.06))   # purlins join the ribs
sweep(G, None, -HY, HY, .0, .03)                                            # glass roof
B.ring("bronze", (0, 0, 7.30), 1.5, .12, 12)                                # ring lamp frame, hung from the middle rib
for a in (0, 2*pi/3, 4*pi/3): B.bar("bronze", (1.5*cos(a), 1.5*sin(a), 7.33), (1.5*cos(a)*.1, 1.5*sin(a)*.1, arc(0)-.05), .04)
R = Piece("Ring"); R.ring(None, (0, 0, 7.215), 1.5, .07, 12)                                   # the glowing ring, lowest point 7.18
finish(CL, CR, B, G, L, R, box=[((-5.3, -HY, 0), (5.3, HY, 6.5))], clear=(G,))
