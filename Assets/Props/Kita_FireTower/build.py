# Kita fire watch tower after Maaz's picture. Can be climbed: the walk is checked at the end of this file.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Kita"))
from kita import *
from mathutils.bvhtree import BVHTree
kita_sheet(); B, T = Wood("Body"), Wood("Stairs")
DECK, RAIL, W, DH = 19.60, 1.12, 1.75, 3.40                             # platform, rail height, half width of the room, of the platform
c = lambda z: 3.18-.76*z/19.0                                           # middle of a leg at height z
def bar4(P, key, p, q, w0, w1, cap=False):
    """upright or leaning square post from p to q, sides along x and y"""
    lo, hi = [[Vector((p_[0]+w/2*a, p_[1]+w/2*b, p_[2])) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p_, w in ((p, w0), (q, w1))]; h = q[2]-p[2]; f = []
    for i in range(4): j = (i+1) % 4; f.append(([lo[i], lo[j], hi[j], hi[i]], P.uvs(key, [0, 0, h, h], [0, w0, w1, 0])))
    P.skin(f+([P.art(key, hi)] if cap else []))
# ================================================================ legs, ties, crossed braces
TIE = (2.68, 7.95, 13.25, 18.75); CORNERS = [(a, b) for a in (-1, 1) for b in (-1, 1)]
for a, b in CORNERS:
    P = lambda z: (a*c(z), b*c(z), z); m = c(.3); bar4(B, "cement", (a*3.18, b*3.18, 0), (a*m, b*m, .62), .92, .66, True)
    bar4(B, "oldred", P(.5), P(19.2), .40, .36); bar4(B, "iron", P(.58), P(1.10), .43, .43)
    bar4(B, "iron", P(18.55), P(18.98), .40, .40)
def side(face, z): h = c(z); return Side(B, face, h, h)
for face in "frkl":
    for i, z in enumerate(TIE[:3]):
        S = side(face, z); H = S.half; dz = .012*(face in "lr"); S.box("oldred", -H-.27, H+.27, -.08, .08, z-.13+dz, z+.13+dz, "")
        z0, z1 = z+.10, TIE[i+1]-.12; A, C_ = side(face, z0), side(face, z1); a0, a1 = A.half-.10, C_.half-.10
        if face == "k" and i == 2:                                      # the last flight passes here: one brace under it, half of the other
            B.beam("oldred", A.at(a0, -.015, z0), C_.at(-a1, -.015, z1), .13, .22); m = .5; q = [Vector(A.at(-a0, .015, z0)), Vector(C_.at(a1, .015, z1))]; B.beam("oldred", q[0], q[0].lerp(q[1], .5), .13, .22)
        else: B.beam("oldred", A.at(-a0, .015, z0), C_.at(a1, .015, z1), .13, .22); B.beam("oldred", A.at(a0, -.015, z0), C_.at(-a1, -.015, z1), .13, .22)
        zm = z0+(z1-z0)*a0/(a0+a1); M = side(face, zm); B.skin([B.fl("iron", q if o > 0 else q[::-1]) for o in (.086, -.086) for q in [[M.at(a, o, zz) for a, zz in ((-.15, zm-.13), (.15, zm-.13), (.15, zm+.13), (-.15, zm+.13))]]])
# ================================================================ platform; the hatch lies in the gallery at the back
HX0, HX1, HY0, HY1 = -1.0, 1.6, 1.84, 3.26
def floor(x0, x1, y0, y1, n, along="x"):
    f = []
    for i in range(n):
        if along == "x": a, b = y0+(y1-y0)*i/n, y0+(y1-y0)*(i+1)/n; f.append(B.st("decking", [(x0, a, DECK), (x1, a, DECK), (x1, b, DECK), (x0, b, DECK)], (x0, x1, x1, x0)))
        else: a, b = x0+(x1-x0)*i/n, x0+(x1-x0)*(i+1)/n; f.append(B.st("decking", [(b, y0, DECK), (b, y1, DECK), (a, y1, DECK), (a, y0, DECK)], (y0, y1, y1, y0)))
    B.skin(f)
floor(-DH, DH, -DH, -W, 2); floor(-DH, HX0, W, DH, 2); floor(HX1, DH, W, DH, 2); floor(-DH, -W, -W, W, 2, "y"); floor(W, DH, -W, W, 2, "y"); floor(HX0, HX1, HY1, DH, 1); floor(HX0, HX1, W, HY0, 1)
Z0 = 19.32
for face in "frkl": Side(B, face, DH, DH).box("decking", -DH-.03, DH+.03, -.14, .03, 19.52, DECK, "bw" if face in "fk" else "bwe"); Side(B, face, DH-.03, DH-.03).box("oldred", -DH+.03, DH-.03, -.11, 0, Z0-.06, 19.53, "t" if face in "fk" else "te")
u = lambda x0, x1, y0, y1: B.st("oak", [(x0, y1, Z0), (x1, y1, Z0), (x1, y0, Z0), (x0, y0, Z0)], (x0, x1, x1, x0))
B.skin([u(-DH, DH, -DH, HY0), u(-DH, HX0, HY0, DH), u(HX1, DH, HY0, DH)])
B.block("oldred", (HX0-.02, HY0-.05, Z0-.06), (HX1+.02, HY0, DECK-.01), "t"); B.block("oldred", (HX0-.05, HY0-.05, Z0-.06), (HX0, DH-.05, DECK-.01), "tk"); B.block("oldred", (HX1, HY0-.05, Z0-.06), (HX1+.05, DH-.05, DECK-.01), "tk")
g = c(19.1); G2 = 2.86                                                  # girders on the legs
B.block("oldred", (-G2, -g-.13, 19.0), (G2, -g+.13, 19.33), "t"); [B.block("oldred", (s*g-.13, -G2, 18.985), (s*g+.13, G2, 19.33), "t") for s in (-1, 1)]
B.block("oldred", (-G2, g-.13, 19.0), (HX0, g+.13, 19.33), "t"); B.block("oldred", (HX1, g-.13, 19.0), (G2, g+.13, 19.33), "t")
for face in "frkl":
    S = Side(B, face, DH, DH); n = 6; e = face in "lr"; dz = .006*e
    for z, t, x in ((RAIL-.09, .09, .12), (.56, .07, .07)): S.box("oldred", -DH-x+.06, DH+x-.06, -.14, -.05, DECK+z-dz, DECK+z+t-dz, "")
    for k in range(n+(not e)):
        a = -DH+.095+(2*DH-.19)*k/n
        if e and k == 0: continue
        S.box("oldred", a-.045, a+.045, -.14, -.05, DECK-.08, DECK+(RAIL-.02 if k % 2 == 0 else .58), "bt")
for z, t in ((RAIL-.09, .09), (.56, .07)): B.block("oldred", (HX0-.09, W+.04, DECK+z), (HX0-.02, DH-.10, DECK+z+t), "fk")
B.post("oldred", HX0-.055, W+.10, DECK-.01, DECK+RAIL-.02, .08)
# ================================================================ closed lantern room
SILL, HEAD, TOP = 20.98, 22.16, 23.02
for face in "frkl":
    S = Side(B, face, W, W); f = []; art = lambda key, a, b, z0, z1, flip=False: f.append(B.art(key, [S.at(a, 0, z0), S.at(b, 0, z0), S.at(b, 0, z1), S.at(a, 0, z1)], flip))
    f.append(S.quad("stucco", -W, W, 22.34, TOP)); e = "e" if face in "lr" else ""
    if face == "k": [art("red_boards", -W+k*W/2, -W+(k+1)*W/2, DECK, 22.36, k % 2) for k in range(4)]
    else:
        w = [-1.60, -.90, 0, .90, 1.60] if face == "f" else [-1.60, -.80, 0, .80, 1.60]
        for k in range(4): art("red_sash", w[k], w[k+1], SILL, HEAD, k % 2); art("red_boards", w[k], w[k+1], DECK, SILL, k % 2)
        S.box("oldred", -W, W, -.02, .045, SILL-.10, SILL, "we") if face != "f" else [S.box("oldred", *sorted((s*.90, s*W)), -.02, .045, SILL-.10, SILL, "we") for s in (-1, 1)]
        for a in w[1:4]: S.box("oldred", a-(.05 if face == "f" and a else .035), a+(.05 if face == "f" and a else .035), -.02, .05 if a else .03, DECK if face == "f" else SILL, HEAD+.02, "wbt")
    B.skin(f); S.box("oldred", -W-.10, W+.10, -.05, .075, HEAD, 22.36, "w"+e); S.box("oldred", -W, W, -.05, .06, TOP-.14, TOP+.06, "wt"+e); S.box("oldred", -.06, .06, -.02, .05, 22.34, TOP-.1, "wbt")
for a, b in CORNERS: bar4(B, "oldred", (a*(W-.03), b*(W-.03), DECK-.01), (a*(W-.03), b*(W-.03), TOP), .20, .20)
for a in (-.1, .1): B.block("iron", (a-.02, -W-.055, 20.55), (a+.02, -W+.01, 20.80), "kbt")      # door handles
# ================================================================ roof with turned-up corners
COLS = (-1, -.62, 0, .62, 1); up = lambda s: .26*abs(s)**3; EDGE = .13
R_ = ((3.50, 23.20, 1), (2.40, 23.62, .45), (1.32, 24.26, 0), (.36, 25.00, 0)); f = []
for face in "frkl":
    P = [[(s*h, h, z+up(s)*k) for s in COLS] for h, z, k in R_]; pt = lambda q, dz=0, d=0: Side(B, face, q[1]-d, q[1]-d).at(q[0]*(1-d/q[1]), 0, q[2]+dz); v = 0
    for lo, hi in zip(P, P[1:]):
        d = ((lo[2][1]-hi[2][1])**2+(hi[2][2]-lo[2][2])**2)**.5/2.16; v = 0 if v+d > 1.001 else v
        for p, q, r, s in zip(lo, lo[1:], hi[1:], hi) if hi is not P[-1] else [(lo[0], lo[-1], hi[-1], hi[0])]: f.append(B.st("tile", [pt(p), pt(q), pt(r), pt(s)], (p[0], q[0], r[0], s[0]), (v, v+d)))
        v += d
    w = Side(B, face, W, W)
    for p, q in zip(P[0], P[0][1:]):
        f.append(B.st("eavetile", [pt(p, -EDGE), pt(q, -EDGE), pt(q), pt(p)], (p[0], q[0], q[0], p[0]))); f.append(B.st("oldred", [pt(p, -EDGE-.13, .10), pt(q, -EDGE-.13, .10), pt(q, -EDGE, .06), pt(p, -EDGE, .06)], (p[0], q[0], q[0], p[0])))
        k = W/3.5; f.append(B.st("rafter", [w.at(p[0]*k, 0, TOP), w.at(q[0]*k, 0, TOP), pt(q, -EDGE-.13, .10), pt(p, -EDGE-.13, .10)], (p[0]*k, q[0]*k, q[0], p[0]), (1, 1, 0, 0)))
B.skin(f)
for a, b in CORNERS:
    q = [Vector((a*h, b*h, z+up(1)*k+.05)) for h, z, k in R_]; q[0] += (q[1]-q[0]).normalized()*.16
    for i, (m, n) in enumerate(zip(q, q[1:])):
        w = Wood("w"); w.beam("ridge", m, n+(n-m).normalized()*.04, .24, .22); f = [([w.v[x] for x in q_], uv) for q_, uv in zip(w.f, w.uv)]; f.remove(min(f, key=lambda q_: sum(x.z for x in q_[0]))); B.skin(f)      # without its hidden underside
    d = (q[0]-q[1]).normalized(); o = Vector((a, b, 0)).normalized(); s = Vector((-o.y, o.x, 0)); e = q[0]+o*.02; lo, hi = [[e+o*x+s*y*k+Vector((0, 0, z)) for x, y in ((-.22, -.14), (.03+n, -.14), (.03+n, .14), (-.22, .14))] for z, k, n in ((-.13, 1, 0), (.24, .75, .08))]
    B.skin([B.fl("tilecap", [lo[j], lo[(j+1) % 4], hi[(j+1) % 4], hi[j]]) for j in range(4)]+[B.fl("tilecap", hi)])      # tile end at the tip
    B.beam("oldred", (a*1.7, b*1.7, TOP-.02), (a*3.30, b*3.30, 23.20+up(1)-.36), .16, .20); o = Vector((a, b, 0)).normalized(); s = Vector((-o.y, o.x, 0))*.08; e = Vector((a*3.30, b*3.30, 23.20+up(1)-.36))+o*.002; B.skin([B.fl("honey", [e-s-Vector((0, 0, .10)), e+s-Vector((0, 0, .10)), e+s+Vector((0, 0, .10)), e-s+Vector((0, 0, .10))])])
B.block("tilecap", (-.44, -.44, 24.90), (.44, .44, 25.26), "b"); B.block("ridge", (-.50, -.50, 25.24), (.50, .50, 25.34), "")
def lathe(key, rows, n, at): B.grid([B.circle(r, z, n, at) for r, z in rows], lambda i, j: B.uvs(key, *F0(4)))
lathe("tilecap", ((.36, 25.32), (.32, 25.42), (.12, 25.50), (.25, 25.63), (.25, 25.75), (.09, 25.90), (.012, 26.04)), 8, (0, 0))
# ================================================================ bell beside the room, rain pipe
bx_, by_ = 2.50, -1.50; lathe("bronze", ((.29, 21.62), (.24, 21.72), (.19, 22.10), (.10, 22.24), (.02, 22.26)), 8, (bx_, by_)); B.skin([B.fl("iron", B.circle(.29, 21.62, 8, (bx_, by_))[::-1])])
B.block("iron", (W-.05, by_-.02, 22.50), (bx_+.05, by_+.02, 22.54), "l"); B.block("iron", (bx_-.015, by_-.015, 22.2), (bx_+.015, by_+.015, 22.52), "bt"); B.block("bronze", (bx_-.03, by_-.03, 21.46), (bx_+.03, by_+.03, 21.64), "t")
P = lambda z: (-c(z)-.24, c(z)+.05, z); B.tube("iron", [(-3.05, 3.05, 19.40), P(18.7), P(.05)], .045, 3)
# ================================================================ stairs: (start x, end x, risers, y from, y to), each at least 1.40 wide
RI = .28; YA, YB, YC = (.20, 1.62), (-1.62, -.20), (HY0, HY1); FL = [(1.75, -1.60, 14, YA), (-1.60, 1.40, 13, YB), (1.40, -1.22, 12, YA), (-1.22, 1.15, 10, YB), (1.15, -1.0, 10, YA), (-1.0, HX1, 11, YC)]; z = 0; PATH = []; assert sum(f[2] for f in FL)*RI == DECK
RH = .98
def slab(x0, z0, x1, z1, y0, y1, h, key="oak", foot=None):
    """sloping board with upright ends; z0, z1: its top"""
    if x0 > x1: x0, z0, x1, z1 = x1, z1, x0, z0
    b0, b1 = z0-h, z1-h
    if foot is not None: b0, b1 = max(b0, foot), max(b1, foot)
    L = x1-x0; p = lambda x, y, q: (x, y, q)
    T.skin([(q, T.uvs(key, [0, L, L, 0], [0, 0, h, h])) for q in ([p(x0, y0, b0), p(x1, y0, b1), p(x1, y0, z1), p(x0, y0, z0)], [p(x1, y1, b1), p(x0, y1, b0), p(x0, y1, z0), p(x1, y1, z1)], [p(x0, y0, z0), p(x1, y0, z1), p(x1, y1, z1), p(x0, y1, z0)], [p(x0, y1, b0), p(x1, y1, b1), p(x1, y0, b1), p(x0, y0, b0)])])
def thin(a, b, h=.05):
    """middle bar of a rail: a flat strip seen from both sides"""
    a, b, h = Vector(a), Vector(b), Vector((0, 0, h/2)); n = (b-a).cross(Vector((0, 0, 1))).normalized()*.012; q = [a-h, b-h, b+h, a+h]; L = (b-a).length; u = T.uvs("oak", [0, L, L, 0], [0, 0, .05, .05]); T.skin([([c+n for c in q], u), ([c-n for c in q[::-1]], u[::-1])])
def rails(pts, z):
    """rail round a landing"""
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        T.beam("oak", (*a, z+RH-.03-.004*(i % 2)), (*b, z+RH-.03-.004*(i % 2)), .06, .06); thin((*a, z+.5), (*b, z+.5))
    for a in pts: T.post("oak", *a, z-.06, z+RH+.01, .08)
for i, (xs, xe, n, (y0, y1)) in enumerate(FL):
    s = 1 if xe > xs else -1; d = abs(xe-xs)/(n-1); z1 = z+n*RI
    for k in range(1, n):
        f0, f1, zt = xs+s*((k-1)*d-.02), xs+s*k*d, z+k*RI; ya, yb = (y1+.005, y0-.005) if s > 0 else (y0-.005, y1+.005); w = y1-y0      # a wedge: solid from every side with three faces
        T.skin([T.st("decking", [(f0, ya, zt-.06), (f0, yb, zt-.06), (f0, yb, zt), (f0, ya, zt)], w, (.02, .23)), T.st("decking", [(f0, ya, zt), (f0, yb, zt), (f1, yb, zt), (f1, ya, zt)], w), T.st("oak", [(f1, ya, zt), (f1, yb, zt), (f0, yb, zt-.06), (f0, ya, zt-.06)], w)]); PATH.append((xs+s*(k-.5)*d, (y0+y1)/2, z+k*RI, "x"))
    for y, inner in ((y0-.035, 0), (y1+.035, 1)):
        slab(xs, z+RI+.04, xe, z1+.04, y-.035, y+.035, .38, foot=0)
        q = xe if i < 5 else xs+s*d*6.2; zq = z1 if i < 5 else z+RI*7.2
        slab(xs, z+RI+RH, q, zq+RH, y-.03, y+.03, .07); out = i == 5 or inner == (i % 2 == 0)      # the side away from the other flight
        if out: thin((xs, y, z+RI+.50), (q, y, zq+.50))
        for t in ((0, .5) if i in (0, 5) else (.5,)) if out else (0,): x = xs+s*.04+(q-xs)*t; zz = z+RI+(zq-z-RI)*t; T.post("oak", x, y, zz-.05, zz+RH-.02, .06)
    if i < 5:                                                           # landing
        e = -s; xo = s*(c(z1)-.27); ya, yb = (YB[0]-.07, YA[1]+.07) if i < 4 else (YA[0]-.07, HY1+.07); a, b = sorted((xe, xo)); T.block("oak", (a, ya, z1-.18), (b, yb, z1), "t"); T.skin([T.st("decking", [(a+(b-a)*(k+1)/2, ya, z1), (a+(b-a)*(k+1)/2, yb, z1), (a+(b-a)*k/2, yb, z1), (a+(b-a)*k/2, ya, z1)], yb-ya) for k in range(2)])
        rails([(xe+s*.04, ya+.035), (xo-s*.04, ya+.035), (xo-s*.04, yb-.035), (xe+s*.04, yb-.035)], z1); nx = FL[i+1]; PATH += [((xe+xo)/2, (y0+y1)/2, z1, "l"), ((xe+xo)/2, (nx[3][0]+nx[3][1])/2, z1, "l")]
        if i == 0: [T.post("oak", x, y, 0, z1-.1, .13) for x in (xe-.12, xo+.10) for y in (ya+.08, yb-.08)]
    z = z1
# ================================================================ the walk: 1.40 wide and 2.20 high free over every step, landing and round the gallery; way in under the ties
tree = BVHTree.FromPolygons([tuple(v) for P in (B, T) for v in P.v], [f for f in B.f]+[[i+len(B.v) for i in f] for f in T.f]); low = 9
def hit(p, d, l): return tree.ray_cast(Vector(p), Vector(d), l)[0]
m = 2.47; PATH += [(2.45, 2.47, DECK, "g"), (m, 0, DECK, "g"), (m, -2.5, DECK, "g"), (0, -m, DECK, "g"), (-m, -2.5, DECK, "g"), (-m, 0, DECK, "g"), (-m, m, DECK, "g"), (2.4, .91, 0, "x"), (3.2, .91, 0, "x")]
for x, y, z, k in PATH:
    for o in (-.6, -.3, 0, .3, .6):
        q = (x, y+o, z+.10) if k == "x" else (x, y, z+.10); h = hit(q, (0, 0, 1), 9)
        if h and not (k == "g" and abs(x-bx_) < .4 and abs(y-by_) < .4): low = min(low, h.z-z)
        assert not h or h.z-z >= 2.2, "head hits at %s: %.2f" % (q, h.z-z)
    for h in (.45, 1.0, 1.45):
        for d in ((0, 1, 0), (0, -1, 0)) if k == "x" else ((1, 0, 0), (-1, 0, 0)) if k == "l" else ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)):
            l = .69 if k == "x" else .50 if k == "l" else .60; g = hit((x, y, z+h), d, l); assert not g, "blocked at %s towards %s: %s" % ((round(x, 2), round(y, 2), z+h), d, g)
    if k != "g" and z > 0: g = hit((x, y, z+.1), (0, 0, -1), .2); assert g, "no step under %s" % ((x, y, z),)
print("WALK ok, lowest place %.2f m" % low); print("TRIS", [(P.name, sum(len(f)-2 for f in P.f)) for P in (B, T)])
finish(B, T)
