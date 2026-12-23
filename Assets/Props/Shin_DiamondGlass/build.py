# Glass building with a diamond grid, after Maaz's picture: six walls, slanting glass roof, light line round the roof edge. Extra building, not on the Shinbaya list. Metres, front -Y. DRAFT sheet: see _ShinTowers/tower.py.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_ShinTowers"))
from walls import *
from math import ceil, hypot
HX, HY = 9.80, 8.70
PLAN = [Vector((x, y, 0)) for x, y in ((-6.1, -HY), (6.1, -HY), (HX, 3.3), (6.9, HY), (-6.9, HY), (-HX, 3.3))]; CELLS = (4, 4, 2, 5, 2, 4)      # corners; diamonds across each wall
CH, BAR = 4.40, .24                                                    # height of a diamond, width of the bars
roof = lambda x, y: 27.313+.345*y-.07*x                                # highest at the back left: 30.8
Hub.LEVELS, Hub.ROOF = (3, 9, 15, 21), 999                             # every sliver ends below the lowest eave; the building is convex, so all of it stays inside
sheet(); rnd = random.Random(14); B, L, SH, A, C = Faces(), Hub(), Hub(), Hub(), Hub()
def clip(poly, cuts):
    """part of a convex polygon where a*u+b*v <= c for every (a, b, c)"""
    for a, b, c in cuts:
        out = []
        for p, q in zip(poly, poly[1:]+poly[:1]):
            dp, dq = a*p[0]+b*p[1]-c, a*q[0]+b*q[1]-c
            if dp <= 1e-9: out.append(p)
            if dp*dq < -1e-12: t = dp/(dp-dq); out.append((p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t))
        poly = [p for i, p in enumerate(out) if hypot(p[0]-out[i-1][0], p[1]-out[i-1][1]) > .004]
        if len(poly) < 3: return []
    return poly
def grid(P, n, cuts, cw, u0, u1, v0, v1, pick, low=[]):
    """diamond panes and bars between u0..u1 and v0..v1, cut to cuts; P(u, v, d) gives the point; pick(u, v) the lit part or None; low: extra cut for bars and lit panes"""
    cu, cv = round((u1-u0)/cw)*2, ceil((v1-v0)/CH)*2
    for i in range(-1, cu+2):
        for j in range(-1, cv+2):
            if (i+j) % 2: continue
            u, v = u0+i*cw/2, v0+j*CH/2; q = clip([(u, v-CH/2), (u+cw/2, v), (u, v+CH/2), (u-cw/2, v)], cuts)
            if not q: continue
            a, b = rnd.randint(0, 11), rnd.randint(0, 4); B.add([P(*x, 0) for x in q], [cell("glass", (a+.5+.75*(x[0]-u)/cw)/12, (b+.64+.55*(x[1]-v)/CH)/5) for x in q], n)      # inside of one window of the sheet
            F = pick(u, v)
            r = [P(*x, .03) for x in clip(q, low)]
            if F and r: F.add(r, [(.5, .5)]*len(r), n); F.hub(r[0], r[0]+(r[1]-r[0]).normalized()*.006)
    l = hypot(cw, CH); m = BAR/2*l/CH                                  # half width of a bar measured along u
    for s, d in ((1, .10), (-1, .09)):
        for i in range(-cv-1, cu+cv+2):
            if i % 2 == 0: continue                                    # along the edges of the panes
            c = u0+i*cw/2; h = v1-v0+CH; t = s*h*cw/CH; q = clip([(c-m, v0), (c+m, v0), (c+m+t, v0+h), (c-m+t, v0+h)], cuts+low)
            if len(q) < 3: continue
            B.add([P(*x, d) for x in q], [cell("dark", .1+.1*(k % 2), .1+.2*(k//2)) for k in range(len(q))], n)
            for a, b in zip(q, q[1:]+q[:1]):                           # the two long edges only
                e = (b[0]-a[0], b[1]-a[1])
                if abs(e[0]*CH-s*e[1]*cw) < 1e-4*l*hypot(*e): o = P(a[0], a[1], d)-P(sum(x[0] for x in q)/len(q), sum(x[1] for x in q)/len(q), d); B.add([P(*a, -.005), P(*b, -.005), P(*b, d), P(*a, d)], [cell("dark", *x) for x in Q4], o)
# walls
WL = []
for i, (a, b) in enumerate(zip(PLAN, PLAN[1:]+PLAN[:1])):
    r = (b-a).normalized(); w = Wall((a+b)/2, r.cross(Z)); h = (b-a).length/2; WL.append((w, h)); za, zb = roof(a.x, a.y), roof(b.x, b.y); sl = (zb-za)/(2*h)
    def pick(u, v):
        x = rnd.random()
        if v < 3: return SH if i in (0, 1, 5) and x < .8 else None
        return L if x < .25 else C if x < .29 else None
    grid(w, w.n, [(-1, 0, h), (1, 0, h), (0, -1, 0), (-sl, 1, (za+zb)/2)], 2*h/CELLS[i], -h, h, 0, max(za, zb), pick, [(0, -1, -.05), (-sl, 1, (za+zb)/2-.65)])      # only the walls touch the ground; bars and lit panes end below the light line
# roof: the same grid on the slope
cuts = [((b-a).y, -(b-a).x, (b-a).y*a.x-(b-a).x*a.y) for a, b in zip(PLAN, PLAN[1:]+PLAN[:1])]
rn = Vector((.07, -.345, 1)).normalized(); grid(lambda x, y, d: Vector((x, y, roof(x, y)))+rn*d, rn, cuts, 3.27, -HX, HX, -HY, HY, lambda u, v: None, [(a, b, c-.31*hypot(a, b)) for a, b, c in cuts])      # bars end at the roof's edge strip
def mitre(i, d): n0, n1 = WL[i-1][0].n, WL[i][0].n; return (n0+n1)*(d/(1+n0.dot(n1)))
def band(F, z, d0, d1, name=None):
    """band round the six walls between the heights z[0] and z[1] (functions of the corner)"""
    for i in range(6):
        j = (i+1) % 6; p = lambda k, t, d: PLAN[k]+mitre(k, d)+Z*z[t](PLAN[k]); n = WL[i][0].n; u = [cell(name, a, b*.4) for a, b in Q4] if name else Q4
        for q, m in (((p(i, 0, d1), p(j, 0, d1), p(j, 1, d1), p(i, 1, d1)), n), ((p(i, 0, d0), p(j, 0, d0), p(j, 0, d1), p(i, 0, d1)), -Z), ((p(i, 1, d0), p(j, 1, d0), p(j, 1, d1), p(i, 1, d1)), Z)): F.add(q, u, m)
        if d0 < -.1: F.add([p(i, 0, d0), p(j, 0, d0), p(j, 1, d0), p(i, 1, d0)], u, -n)
        if isinstance(F, Hub): a = p(i, 0, d0); F.hub(a, a+Z*.006)
top = lambda o: lambda p: roof(p.x, p.y)+o
band(B, (top(-.80), top(-.50)), 0, .10, "dark"); band(A, (top(-.50), top(-.16)), 0, .10); band(B, (top(-.16), top(.20)), -.30, .10, "metal"); band(B, (lambda p: .05, lambda p: .42), 0, .11, "dark")
for i in range(6):                                                     # corner posts
    p, a, b = PLAN[i], WL[i-1], WL[i]; zt = roof(p.x, p.y)-.6; m = p+mitre(i, .11); e = [a[0](a[1]-.2, 0, 0), a[0](a[1]-.2, 0, .11), m, b[0](-b[1]+.2, 0, .11), b[0](-b[1]+.2, 0, 0)]
    for (q, r), n in zip(zip(e, e[1:]), (-a[0].r, a[0].n, b[0].n, b[0].r)): B.add([q+Z*.1, r+Z*.1, r+Z*zt, q+Z*zt], [cell("dark", x, y) for x, y in Q4], n)
# door frame on the front (only 0.30 m is allowed below 5 m), glass doors, light line; service door and vent at the back
w = WL[0][0]
for a, b in ((-2.35, -1.95), (1.95, 2.35)): box(B, w, a, b, .02, 4.10, 0, .24, "dark", "b")
box(B, w, -2.35, 2.35, 3.70, 4.10, 0, .24, "dark"); glow(SH, w, -1.96, 1.96, .06, 3.72, .14)
for u in (-.98, 0, .98): box(B, w, u-.05, u+.05, .05, 3.72, .10, .20, "dark", "bt")
box(B, w, -1.96, 1.96, 2.72, 2.84, .10, .20); box(B, w, -.26, .26, 1.0, 1.45, .13, .23, "metal")
tube(A, w, -2.35, 2.35, 3.84, 3.96, .24, .29)
w = WL[3][0]; box(B, w, -1.5, 1.5, .05, 3.2, 0, .18, "dark"); box(B, w, -1.2, 1.2, .06, 2.95, .17, .20, "dark", front="door"); box(B, w, 2.6, 4.4, 1.0, 2.8, 0, .16, "dark", front="vent")
for F in (L, SH, A, C): F.chain()
check(B, L, SH, A, C, hx=HX, hy=HY, h=30.80)
finish_(Body=B, Windows=L, Shops=SH, Neon_A=A, Neon_B=C)
