# Kiri_Torii: red torii gate with a blue shingle roof, gold trim, four pillars and stone steps, after Maaz's second set of photos; for the island of roundabout RB5. Front -Y.
# 34 studs wide like the map's plain torii. The two stone lanterns on the plinths are their own prop, Kiri_Lamp_Torii. No lettering: a painted tree on the name board, clouds and studs in gold.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriTorii"))
from gate import *
gate_sheet(); B = Faces(); PX, PY, TOP = 1.80, .70, .95                # pillars at +-PX, +-PY; TOP = the platform
RH, CH = 4.35, 2.50; lift = lambda x: .50*(x/RH)**2                    # half width of the roof and of its high middle; everything up there curves to the ends

# ---- stone: platform, steps in front, cheeks, plinths for the lanterns
def slab(p, n, a, b, strip="blocks", v=(.02, .98)): B.add(p, [S(strip, x, y, 3) for x, y in ((a, v[0]), (b, v[0]), (b, v[1]), (a, v[1]))], n)
W0, Y0, Y1 = 2.40, -1.30, 2.25
for i in range(2): a, b = (Y0+(Y1-Y0)*k/2 for k in (i, i+1)); slab([(-W0, a, TOP), (W0, a, TOP), (W0, b, TOP), (-W0, b, TOP)], Z, i*.7, i*.7+4.8)
slab([(W0, Y1, 0), (-W0, Y1, 0), (-W0, Y1, TOP), (W0, Y1, TOP)], Y, 0, 4.8)
for s in (-1, 1): slab([(s*W0, Y0, 0), (s*W0, Y1, 0), (s*W0, Y1, TOP), (s*W0, Y0, TOP)], X*s, .4, 3.95)
for i in range(4):
    z0, z1 = TOP*i/4, TOP*(i+1)/4; y = -2.25+i*(Y0+2.25)/3.6; e = Y0 if i == 3 else -2.25+(i+1)*(Y0+2.25)/3.6; v = (.03, .50) if i % 2 else (.53, .98)
    slab([(-2.1, y, z0), (2.1, y, z0), (2.1, y, z1), (-2.1, y, z1)], -Y, i*.55, i*.55+4.2, v=v)
    slab([(-2.1, y, z1), (2.1, y, z1), (2.1, e, z1), (-2.1, e, z1)], Z, i*.55+.3, i*.55+4.5, v=v)
for s in (-1, 1):
    q = [(-2.25, 0), (-2.25, .34), (-2.0, .42), (-1.28, 1.06), (-1.0, 1.06), (-1.0, 0)]; a, b = s*2.08, s*2.44      # cheek beside the steps
    for x, n in ((a, -X*s), (b, X*s)): B.add([(x, y, z) for y, z in q], [S("blocks", y, .06+.40*z) for y, z in q], n)
    for (y0, z0), (y1, z1) in zip(q, q[1:4+1]): B.add([(a, y0, z0), (b, y0, z0), (b, y1, z1), (a, y1, z1)], [pic("stone", u, v) for u, v in ((0, 0), (.4, 0), (.4, .9), (0, .9))], Vector((0, z0-z1, y1-y0)))
    block(B, (s*3.18, -.90, .34), (1.42, 1.42, .68), "blocks", skip="b", taper=.96); block(B, (s*3.18, -.90, .81), (1.18, 1.18, .26), "blocks", skip="b", taper=.96)

# ---- pillars
round_ = lambda c: (lambda a, z: S("pillar", z-1.5, abs((a-.75+.5) % 1-.5)*2, 4.9))
def foot(c):                                                          # stone block with cut corners, gold waves front and back
    O = lambda h, k, z: [Vector((c[0]+x, c[1]+y, z)) for x, y in ((-k, -h), (k, -h), (h, -k), (h, k), (k, h), (-k, h), (-h, k), (-h, -k))]; a, b = O(.52, .34, TOP), O(.42, .27, 1.46)
    for i in range(8): m = (i+1) % 8; B.add([a[i], a[m], b[m], b[i]], [pic("stone" if i % 4 else "wave", x, y) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))], (a[i]+a[m])/2-Vector((*c, TOP)))
for s in (-1, 1):
    for t in (-1, 1):
        c = (s*PX, t*PY)
        foot(c); B.rev([(.40, 1.43), (.42, 1.53), (.33, 1.60)], 10, c, "gold", uv=lambda a, z: S("gold", a*2, (z-1.4)*3.5))
        B.rev([(.315, 1.58), (.275, 6.48)], 12, c, uv=round_(c)); B.rev([(.325, 5.72), (.325, 5.84)], 10, c, "gold", cap0=True)
        block(B, (c[0], t*(PY+.06), 6.27), (.42, .62, .38), "gold", front="stud" if t < 0 else None, back="stud" if t > 0 else None, skip="t"+("n" if t < 0 else "s"))
        for d in (-1, 1): block(B, (c[0]+d*.38, c[1], 6.05), (.30, .20, .20), "gold", front="swirl", back="swirl", skip="e" if d < 0 else "w")
# ---- cross beams with gold ends, blocks between and on them
def beam(L, z, h, w=.34):
    for s in (-1, 1):
        for y, n in ((-PY-w/2, -Y), (-PY+w/2, Y)): B.add([(0, y, z), (s*L, y, z), (s*L, y, z+h), (0, y, z+h)], [S("beam", u, v, 3.4) for u, v in ((3.4-L, 0), (3.4, 0), (3.4, 1), (3.4-L, 1))], n)
        B.add([(s*L, -PY-w/2, z), (s*L, -PY+w/2, z), (s*L, -PY+w/2, z+h), (s*L, -PY-w/2, z+h)], [S("gold", a, b) for a, b in ((0, .1), (.3, .1), (.3, .9), (0, .9))], X*s)
    for q, n in ((z, -Z), (z+h, Z)): B.add([(-L, -PY-w/2, q), (L, -PY-w/2, q), (L, -PY+w/2, q), (-L, -PY+w/2, q)], [S("red", a, b) for a, b in ((0, 0), (2*L, 0), (2*L, .6), (0, .6))], n)
beam(3.02, 4.64, .38); beam(3.36, 5.20, .40)
for s in (-1, 1):
    for x, w in ((1.22, .46), (2.42, .40)): block(B, (s*x, -PY, 5.11), (w, .26, .20), "red", skip="tb", taper=.8)
    for x in (1.24, 2.36): block(B, (s*x, -PY, 5.68), (.50, .24, .18), "red", skip="b", taper=.62)
block(B, (0, -PY, 5.11), (.52, .22, .20), "gold", front="swirl", back="swirl", skip="tb", taper=.6)

# ---- red woodwork under the roof, curved
def xs(h, n): return [h*(2*i/n-1) for i in range(n+1)]
def loft(prof, half, n, strips, lean=0, uv=None):
    """outline [(y, z)] carried along the curve; one strip per edge (None = open); the ends lean outward by `lean` per metre of height; returns the two end outlines"""
    z0 = min(z for _, z in prof); R = [[Vector((x*(1+lean*(z-z0)/half), y, z+lift(x))) for y, z in prof] for x in xs(half, n)]
    for a, b in zip(R, R[1:]):
        for j, s in enumerate(strips):
            if s: (y0, q0), (y1, q1) = prof[j], prof[(j+1) % len(prof)]; k = (j+1) % len(prof); B.add([a[j], b[j], b[k], a[k]], [S(s, p.x+j*.3, v) for p, v in ((a[j], .08), (b[j], .08), (b[k], .92), (a[k], .92))], Vector((0, q1-q0, y0-y1)))
    return R[0], R[-1]
def close(rings, strip):
    for r, n in zip(rings, (-X, X)): z = min(p.z for p in r); h = max(p.z for p in r)-z; B.add(r, [S(strip, p.y, .08+.84*(p.z-z)/h) for p in r], n)
box = lambda y0, y1, a, b, c=0: [(y0+c, a), (y1-c, a), (y1, b), (y0, b)]   # outlines run anticlockwise seen from +X
for t in (-1, 1): close(loft(box(t*PY-.15, t*PY+.15, 6.16, 6.44), 3.10, 6, ["red", "red", None, "red"]), "gold")
close(loft(box(-1.20, 1.20, 6.42, 6.62), 3.50, 8, ["red", "red", None, "red"], lean=.3), "red"); close(loft(box(-1.72, 1.72, 6.60, 6.90, .16), 3.95, 8, ["red", "red", None, "red"], lean=.5), "red")
for s in (-1, 1):
    for y in (-1.25, 0, 1.25): block(B, (s*4.02, y, 6.70+lift(4.0)), (.34, .30, .24), "gold" if y else "red", skip="w" if s > 0 else "e")      # purlin ends

# ---- roof
CP, WP = [(2.0, 7.0), (1.30, 7.28), (.62, 7.86), (.09, 8.62)], [(2.0, 7.0), (1.30, 7.28), (.62, 7.62), (.09, 7.90)]
XC = xs(CH, 8); XW = [CH+(RH-CH)*i/3 for i in range(4)]; P3 = lambda x, y, z: Vector((x, y, z+lift(x)))
run = [0]
for (a, b), (c, d) in zip(CP, CP[1:]): run.append(run[-1]+((c-a)**2+(d-b)**2)**.5)
for t in (-1, 1):
    for xx, prof in ((XC, CP), (XW, WP), ([-x for x in XW], WP)):
        for a, b in zip(xx, xx[1:]):
            for i in range(3):
                (y0, z0), (y1, z1) = prof[i], prof[i+1]; v0, v1 = run[i]/run[-1], run[i+1]/run[-1]; o = 1.7*(t > 0)
                B.add([P3(a, t*y0, z0), P3(b, t*y0, z0), P3(b, t*y1, z1), P3(a, t*y1, z1)], [S("shingle", a+o, v0, 4), S("shingle", b+o, v0, 4), S("shingle", b+o, v1, 4), S("shingle", a+o, v1, 4)], Vector((0, t, 1)))
    M = 24
    for k in range(M):                                                # round tile ends along the eave, hanging a little below it
        x = (k-(M-1)/2)*2*(RH-.13)/(M-1); r = .13; a, b = P3(x, t*1.72, 7.112), P3(x, t*2.07, 6.985); R = [[p+X*(i*r)+Z*j for i, j in ((-1, -.02), (-.55, .075), (.55, .075), (1, -.02))] for p in (a, b)]
        for m, n in enumerate((-X+Z, Z, X+Z)): B.add([R[0][m], R[0][m+1], R[1][m+1], R[1][m]], [S("teal", x+q*.24, w) for q, w in ((.6, .5), (.6, .8), (0, .8), (0, .5))], n)
        B.add(R[1]+[b+X*r*.6-Z*.13, b-X*r*.6-Z*.13], [S("teal", x, w) for w in (.5, .8, .8, .5, .1, .1)], Y*t)
close(loft([(-1.98, 6.88), (1.98, 6.88), (1.98, 6.99), (-1.98, 6.99)], RH, 10, ["teal", "teal", None, "teal"]), "teal")
for s in (-1, 1):                                                     # gable ends: a deep blue board right under the slopes, a wall where the high middle rises over the wings
    q = [(y, z) for y, z in WP]+[(-y, z) for y, z in WP[::-1]]; low = [(y, z-.16) for y, z in q]
    for x, n in ((s*(RH+.05), X*s), (s*(RH-.02), -X*s)): [B.add([P3(x, *low[i]), P3(x, *low[i+1]), P3(x, q[i+1][0], q[i+1][1]+.03), P3(x, q[i][0], q[i][1]+.03)], [S("teal", y, w) for y, w in ((low[i][0], .05), (low[i+1][0], .05), (low[i+1][0], .95), (low[i][0], .95))], n) for i in (range(7) if n.x*s > 0 else ())]
    [B.add([P3(s*(RH+.05), q[i][0], q[i][1]+.03), P3(s*(RH+.05), q[i+1][0], q[i+1][1]+.03), P3(s*(RH-.03), q[i+1][0], q[i+1][1]+.03), P3(s*(RH-.03), q[i][0], q[i][1]+.03)], [S("teal", 0, .8)]*4, Z) for i in range(7)]
    w = [(-1.30, 7.28), (1.30, 7.28), (.62, 7.86), (.09, 8.62), (-.09, 8.62), (-.62, 7.86)]; B.add([P3(s*CH, *p) for p in w], [S("teal", y, (z-7.2)/1.5) for y, z in w], X*s)
    B.add([P3(s*RH, y, z) for y, z in ((-1.98, 6.9), (1.98, 6.9), (1.3, 7.26), (.62, 7.6), (0, 7.9), (-.62, 7.6), (-1.3, 7.26))], [S("teal", y, w) for y, w in ((-2, .1), (2, .1), (1.3, .3), (.6, .4), (0, .5), (-.6, .4), (-1.3, .3))], X*s)
    for t in (-1, 1):                                                 # ridges running down the slope beside the high middle, gold curls at the foot and on the wings
        pts = [Vector((s*(CH+.02), t*y, z+lift(CH)+.10)) for y, z in ((.05, 8.62), (.62, 7.86), (1.36, 7.27))]
        for a, b in zip(pts, pts[1:]): B.beam(a, b, (.30, .24), strip="teal", caps="1")
        for c, r in ((pts[-1]+Vector((0, t*.03, 0)), .19), (Vector((s*(RH-.12), t*1.42, 7.32+lift(RH))), .15)):
            ring = [[c+Vector((r*cos(pi*k/4), t*d, r*sin(pi*k/4))) for k in range(8)] for d in (-.10, .10)]
            for k in range(8): m = (k+1) % 8; B.add([ring[0][k], ring[0][m], ring[1][m], ring[1][k]], [S("gold", k*.1, .2), S("gold", k*.1+.1, .2), S("gold", k*.1+.1, .8), S("gold", k*.1, .8)], (ring[1][k]+ring[1][m])/2-c)
            B.add(ring[1], [pic("swirl", .5+.48*cos(pi*k/4), .5+.48*sin(pi*k/4)) for k in range(8)], Y*t)
        for x in (1.92,): block(B, (s*x, t*.30, 8.46+lift(x)), (.40, .16, .24), "gold", front="swirl", back="swirl", skip="b"+("n" if t < 0 else "s"))
    # ridge of the wing and its lifted tip
    R = [Vector((s*x, 0, 7.98+lift(x)+(.12 if x > 4.5 else 0))) for x in (CH, 3.2, 3.9, 4.45, 4.74)]; B.path(R[:4], .26, .24, "teal", caps=""); B.path([R[3], R[4]], .24, .22, "gold")
    # gold horn at each end of the high ridge
    h = [Vector((s*x, 0, z+lift(CH))) for x, z in ((2.40, 8.84), (2.62, 8.94), (2.84, 9.24))]; B.beam(h[0], h[1], (.44, .40), (.38, .34), strip="gold", caps="01"); B.beam(h[1], h[2], (.36, .32), (.10, .06), strip="gold", caps="1")
    for t in (-1, 1): B.add([h[0]+Vector((s*(a*.38-.10), t*.225, b*.38-.17)) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], [pic("swirl", a, b) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], Y*t)
    block(B, (s*2.62, 0, 8.60+lift(CH)), (.22, .26, .26), "gold", skip="t")
B.path([Vector((x, 0, 8.70+lift(x))) for x in xs(2.46, 8)], .30, .22, "teal", caps=""); B.path([Vector((x, 0, 8.86+lift(x))) for x in xs(2.46, 8)], .40, .12, "teal", caps="")

# ---- name board: painted tree in a gold frame, leaning forward, blossoms at its corners
t = Vector((0, -PY-.42, 6.36)); b = Vector((0, -PY-.24, 5.50)); u = (t-b).normalized(); n = X.cross(u).normalized(); n = n if n.y < 0 else -n
B.add([b-X*.38, b+X*.38, t+X*.38, t-X*.38], [pic("tree", x, y) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))], n); B.add([p-n*.06 for p in (b+X*.38, b-X*.38, t-X*.38, t+X*.38)], [S("red", x, y) for x, y in ((0, 0), (.8, 0), (.8, 1), (0, 1))], -n)
for x in (-.40, .40): B.beam(b+X*x-u*.05, t+X*x+u*.05, (.09, .14), strip="gold", caps="01", up=-n)
for p in (b, t): B.beam(p-X*.36, p+X*.36, (.14, .09), strip="gold", caps="", up=u)
for z, y in ((5.54, .22), (6.32, .38)): B.beam((0, -PY-.10, z), (0, -PY-y, z), (.30, .08), strip="red", caps="")
def flower(c, n, r=.15, turn=0):
    n = Vector(n).normalized(); a = n.orthogonal().normalized(); w = n.cross(a)
    for k in range(5): f = lambda q, d: Vector(c)+(a*cos(q)+w*sin(q))*(r*d)+n*(.03+.03*d); g = turn+2*pi*k/5; B.add([Vector(c), f(g-.42, .75), f(g, 1.05), f(g+.42, .75)], [pic("petal", x, y) for x, y in ((.5, 0), (.1, .7), (.5, 1), (.9, .7))], n)
for p, r, k in ((t+X*.40+n*.07, .17, 0), (b+X*.42+n*.07, .17, .5), (b-X*.40+n*.07, .16, .9)): flower(p, n, r, k)
for x, t_ in ((-2.18, -1), (2.12, -1)): flower(P3(x, t_*.98, 7.56), (0, t_, .9), .15, x)
def tuft(x, y, z, k):                                                  # three broad blades
    for i in range(3): a = k+i*2.1; d = Vector((cos(a), sin(a), 0)); q = d.cross(Z)*.05; p = Vector((x, y, z-.01)); T = p+d*.20+Z*(.26+.05*i); [B.add([p-q, p+q, T], [pic("leaf", .2, 0), pic("leaf", .8, 0), pic("leaf", .5, 1)], m) for m in (Z.cross(q), -Z.cross(q))]
for s in (-1, 1): tuft(s*2.49, -1.75, 0, s); tuft(s*3.93, -.60, 0, s+1); tuft(s*2.28, .28, TOP, s+2)
part("Body", [weld(B.obj("Body"))])
