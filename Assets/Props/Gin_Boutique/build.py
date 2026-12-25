# Ginmon boutique after the owner's picture: curved canopy over the shopfront, arched windows, panel strips. V2: three narrower arches a floor.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Building"))
from building import *
FL = [4.8, 3.7, 3.7]
b = Building(9.52, 9.28, FL, parapet=.70)                                  # 0.8 m less deep: room for the canopy in front and a bronze step at the back
if VARIANT == 1: UP = [("panel", .9), ("stone", .5), ("glass", 2.6, 1), ("stone", .9), ("glass", 2.6, 1), ("stone", .5), ("panel", .9)]
else: UP = [("stone", .35), ("glass", 1.8, 1), ("stone", .5), ("glass", 1.8, 1), ("stone", .5), ("glass", 1.8, 1), ("stone", .35), ("panel", .9)]
b.face("front", 0, [("panel", .9), ("stone", .3), ("glass", 2.3, 1), ("door", 1.5), ("glass", 2.3, 1), ("stone", .3), ("panel", .9)])
b.face("front", "1-2", UP)
b.face("left", "0-2", [("stone", 1)]); b.face("right", "0-2", [("stone", 1)]); b.face("back", "0-2", [("stone", 1)])
b.room(0, "boutique", depth=4); b.room(1, "boutique", depth=4); b.room(2, "gallery", depth=4)
Y, Z = -b.d, [sum(FL[:i]) for i in range(4)]

def fan(colour, loop, y0, y1):
    """closed slab from a star-shaped outline [(x, z), ...] seen from its first point, between y0 and y1"""
    n = len(loop); v = [(x, y0, z) for x, z in loop]+[(x, y1, z) for x, z in loop]
    f = [(0, i, i+1) for i in range(1, n-1)]+[(n, n+i+1, n+i) for i in range(1, n-1)]+[(i, (i+1) % n, (i+1) % n+n, i+n) for i in range(n)]
    b.body.solid(colour, v, f)
def arch(cx, top, r):
    """round arch over a window: marble corners and a bronze half ring"""
    cz, k = top-r, 6
    fan("wall", [(cx-r, top)]+[(cx+r*cos(a), cz+r*sin(a)) for a in np.linspace(pi/2, pi, 4)], Y-.02, Y+.25)
    fan("wall", [(cx+r, top)]+[(cx+r*cos(a), cz+r*sin(a)) for a in np.linspace(0, pi/2, 4)], Y-.02, Y+.25)
    A = np.linspace(0, pi, k+1); ri, ro = r-.07, r+.04; y0, y1 = Y-.07, Y-.01
    ring = [(cx+q*cos(a), cz+q*sin(a)) for q in (ro, ri) for a in A]          # outer then inner
    v = [(x, y, z) for y in (y0, y1) for x, z in ring]; m = k+1; o = 2*m
    f = [(i, i+1, m+i+1, m+i) for i in range(k)]+[(o+i, o+m+i, o+m+i+1, o+i+1) for i in range(k)]          # front, back
    f += [(i, o+i, o+i+1, i+1) for i in range(k)]+[(m+i, m+i+1, o+m+i+1, o+m+i) for i in range(k)]        # outer, inner
    f += [(0, m, o+m, o), (k, o+k, o+m+k, m+k)]
    b.body.solid("trim", v, f)
W = 2*b.w; s = sum(x[1] for x in UP); u = -W/2
for x in UP:
    w = x[1]*W/s
    if x[0] == "glass":
        for f in (1, 2): arch(u+w/2, Z[f+1]-b.head, w/2)
    u += w
# curved bronze canopy over the shopfront, a glowing line under it
def band(piece, colour, x0, x1, z0, sag, h, y0, y1, n=6):
    xs = np.linspace(x0, x1, n+1); zs = [z0+sag*(1-((x-(x0+x1)/2)/((x1-x0)/2))**2) for x in xs]
    v = [(x, y, z+dz) for x, z in zip(xs, zs) for y, dz in ((y0, 0), (y1, 0), (y1, h), (y0, h))]
    f = [(4*i+j, 4*i+(j+1) % 4, 4*(i+1)+(j+1) % 4, 4*(i+1)+j) for i in range(n) for j in range(4)]+[(3, 2, 1, 0), (4*n, 4*n+1, 4*n+2, 4*n+3)]
    piece.solid(colour, v, f)
band(b.body, "trim", -3.75, 3.75, 4.12, .45, .38, -5.03, Y+.12)
band(b.light, None, -3.6, 3.6, 4.09, .45, .04, -4.98, Y+.05)
b.body.box("trim", (-4.2, b.d-.03, 0), (4.2, 5.03, .35))                   # bronze step at the back, keeps the footprint centred
b.finish()
