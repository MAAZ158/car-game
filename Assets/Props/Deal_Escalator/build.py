# One escalator lane rising to +Y, without steps (the game makes them): y runs along the lane, everything follows the line of the steps, h(y). V1 rises 5.32 m, V2 3.92 m.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Deal"))
from deal import *
RISE = (5.32, 3.92)[VARIANT-1]; RUN = 3.78; K = RISE/(2*RUN); F, END = .45, 4.58      # the slope runs from y -RUN to RUN; F: half length of the rounded bends; END: ends of the stone
XI, XO, XG = .56, .87, .715; DECK = .17; T = K*.80                    # inside, outside, middle of the glass and rail; stone above the steps; stone below them: it leaves the floor 0.80 behind the first bend, so the pivot is the bend itself
def h(y):
    for s, b in ((1, -RUN), (-1, RUN)):
        if abs(y-b) < F: q = s*(y-b)+F; z = K*q*q/(4*F); return z if s > 0 else RISE-z
    return min(max(K*(y+RUN), 0), RISE)
low = lambda y: max(0, h(y)-T); YS = sorted([-END, -RUN+.80, END]+[s*RUN+k*F/2 for s in (-1, 1) for k in range(-2, 3)])
sheet(); g = np.ones((32, 256, 4)); g[..., :3] = (.86, .92, .91); g[..., 3] = .13; g[:, :3] = (.55, .62, .61, .55); maps("Deal_Escalator_Glass.png", g, None, {"rough": .12})      # one pane, 1.9 m long, with a joint
G, U, Q = Faces(), Faces(), Faces()
def side(name, s):
    B = Faces(); d = [0]
    for a, b in zip(YS, YS[1:]): d.append(d[-1]+np.hypot(b-a, h(b)-h(a)))
    for i, (a, b) in enumerate(zip(YS, YS[1:])):
        u, v = d[i]+2.1*(s > 0), d[i+1]+2.1*(s > 0); za, zb = h(a)+DECK, h(b)+DECK; up = Vector((0, h(a)-h(b), b-a))
        for x, n, o in ((s*XO, X*s, 0), (s*XI, -X*s, 3)): B.add([(x, a, low(a)), (x, b, low(b)), (x, b, zb), (x, a, za)], [M("stone", u+o, 0), M("stone", v+o, 0), M("stone", v+o, zb-low(b)), M("stone", u+o, za-low(a))], n)
        B.add([(s*XI, a, za), (s*XI, b, zb), (s*XO, b, zb), (s*XO, a, za)], [M("stone", u+1, .1), M("stone", v+1, .1), M("stone", v+1, .41), M("stone", u+1, .41)], up)
        if low(b) > 0: B.add([(s*XI, a, low(a)), (s*XI, b, low(b)), (s*XO, b, low(b)), (s*XO, a, low(a))], [M("stone", u+4, .1), M("stone", v+4, .1), M("stone", v+4, .41), M("stone", u+4, .41)], -up)
    for y, n in ((-END, -Y), (END, Y)): B.add([(s*XI, y, low(y)), (s*XO, y, low(y)), (s*XO, y, h(y)+DECK), (s*XI, y, h(y)+DECK)], [M("stone", i*.31, j*(h(y)+DECK-low(y))) for i, j in Q4], n)
    # handrail: along the lane and round both ends down to the stone
    top, r = 1.065, .43; c = 4.62-.035-r; arc = [(c+r*sin(k*pi/12), top-r+r*cos(k*pi/12)) for k in range(1, 12)]+[(c-.02, top-2*r), (c-.16, DECK-.03)]
    path = [(-y, z) for y, z in reversed(arc)]+[(y, h(y)+top) for y in [-c]+[y for y in YS[1:-1] if abs(y) < c-.05 and abs(y+RUN-.80) > .01]+[c]]+[(y, RISE+z) for y, z in arc]; R = [Vector((s*XG, y, z)) for y, z in path]
    sec = ((-.055, -.030), (-.055, .008), (-.032, .035), (.032, .035), (.055, .008), (.055, -.030)); ring = []; L_ = [0]
    for i, p in enumerate(R):
        t = (R[min(i+1, len(R)-1)]-R[max(i-1, 0)]).normalized(); out = X.cross(t).normalized(); ring.append([p+X*a+out*b for a, b in sec]); L_.append(L_[-1]+((R[i+1]-p).length if i+1 < len(R) else 0))
    for i in range(len(R)-1):
        for j in range(6): m = (j+1) % 6; f = [ring[i][j], ring[i][m], ring[i+1][m], ring[i+1][j]]; B.add(f, [S("bronze", L_[i+a]*.35, .40+.03*(j+b)) for a, b in ((0, 0), (0, 1), (1, 1), (1, 0))], sum(f, Vector())/4-(R[i]+R[i+1])/2)
    # glass: from the stone up to the middle of the rail, a fan in each round end
    n0 = len(arc); mid = path[n0:len(path)-n0]; gu = lambda y, z: ((y+5)/1.9, .1+.8*min(1, max(0, (z-h(y))/1.1)))
    for (a, za), (b, zb) in zip(mid, mid[1:]): p = [(a, h(a)+DECK-.03), (b, h(b)+DECK-.03), (b, zb), (a, za)]; G.add([(s*XG, *q) for q in p], [gu(*q) for q in p], X*s)
    for e, z0 in ((path[2:n0+1], 0), (path[len(path)-n0-1:-2], RISE)): y0 = e[-1][0] if z0 == 0 else e[0][0]; p = e+[(y0, z0+DECK-.03)] if z0 == 0 else [(y0, z0+DECK-.03)]+e; G.add([(s*XG, *q) for q in p], [gu(*q) for q in p], X*s)
    weld(name, B); bpy.data.objects[name].data.set_sharp_from_angle(angle=radians(60))
side("Side_L", -1); side("Side_R", 1)
W = [y for y in YS if y > -RUN+.79]                                    # underside between the two sides, and the upper end
for a, b in zip(W, W[1:]): U.add([(-XI-.01, a, low(a)), (XI+.01, a, low(a)), (XI+.01, b, low(b)), (-XI-.01, b, low(b))], [S("stone", y, .05+.9*x) for y, x in ((a, 0), (a, 1), (b, 1), (b, 0))], Vector((0, h(b)-h(a), a-b)))
quad(U, [(XI+.01, END, RISE-T), (-XI-.01, END, RISE-T), (-XI-.01, END, RISE-.05), (XI+.01, END, RISE-.05)], "stone", Y, .5)
e = RUN-F; G.wire(*[(x, e, h(e)+z) for x, z in ((-XG, DECK-.03), (-XG, -T*.8), (XG, -T*.8), (XG, DECK-.03))])      # joins the two panes inside the stone, below the steps
for n, p in ((Z, [(-XI, -RUN-.018, .014), (XI, -RUN-.018, .014), (XI, -RUN+.018, .014), (-XI, -RUN+.018, .014)]), (-Y, [(-XI, -RUN-.018, 0), (XI, -RUN-.018, 0), (XI, -RUN-.018, .014), (-XI, -RUN-.018, .014)])): Q.add(p, [(0, 0)]*4, n)
weld("Under", U); weld("Glass", G); weld("Gold", Q)
