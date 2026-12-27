# Kita tunnel front after the owner's picture: brick piers, stone arch, plaster band, tiled roof, two lanterns. The opening follows KITA_BUILDINGS.md.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
import quick; from quick import *
_n, _l, _s, U, V = quick._noise, quick._line, quick._stagger, quick._u, quick._v
quick.PATTERNS["bricks"] = lambda s: ((.78+.30*_n(s, 20, 48)+.08*_n(s+1, 60, 60))*(1-.45*np.maximum(_l(V, 64, .09), _s(U, 64, 30, .05))), 1-np.maximum(_l(V, 64, .12), _s(U, 64, 30, .06)), .85, 0)
quick.PATTERNS["rooftile"] = lambda s: ((.70+.40*np.abs(np.sin(np.pi*U*44)))*(1-.35*_l(V, 3, .05))*(.92+.12*_n(s, 6, 3)), np.abs(np.sin(np.pi*U*44)), .55, .1)
colours(brick=(128, 60, 46, "bricks"), stone=(150, 147, 138, "stone"), cap=(140, 138, 130, "concrete"), plaster=(214, 204, 180), wood=(78, 55, 38, "wood"), tile=(68, 77, 92, "rooftile"), ridge=(60, 68, 82, "metal"), iron=(38, 38, 40, "metal"))
def level(P, f0, K=8.0):
    """brick faces since face f0: courses level, one scale for all (K metres per cell), heights measured from the ground"""
    y_, x_ = divmod(quick.NAMES["brick"], quick.N//quick.CELL); g = 2/quick.CELL
    for i in range(f0, len(P.f)):
        p = [P.v[j] for j in P.f[i]]; nv = (p[1]-p[0]).cross(p[2]-p[0]).normalized(); up = abs(nv.z) < .9
        h = Vector((0, 0, 1)).cross(nv).normalized() if up else Vector((1, 0, 0)); a = [q.dot(h) for q in p]; b = [q.z for q in p] if up else [q.y for q in p]; a0, b0 = min(a), (0 if up else min(b))
        P.uv[i] = [((x_+g+(1-2*g)*(c-a0)/K)*quick.CELL/quick.N, (y_+g+(1-2*g)*(d-b0)/K)*quick.CELL/quick.N) for c, d in zip(a, b)]
def brick(P, kind, *a):
    f0 = len(P.f); getattr(P, kind)("brick", *a); level(P, f0)
Lp, Rp, Tp, Lm = Piece("Left"), Piece("Right"), Piece("Top"), Piece("Lamps")
A, S, BZ, BT, D = 3.92, 4.48, 2.02, 7.22, .50                           # half opening, spring of the arch, its rise, top of the brick, half thickness
def pier(P, s):
    q = lambda x0, x1: sorted((s*x0, s*x1))
    a, b = q(3.92, 6.0); brick(P, "box", (a, -D, .50), (b, D, BT))
    a, b = q(3.91, 6.08); P.box("stone", (a, -.62, 0), (b, .62, .55))
    a, b = q(5.50, 6.06); brick(P, "box", (a, -.60, .52), (b, .60, 5.72)); P.box("cap", (a-.04, -.66, 5.70), (b+.04, .66, 5.94))      # pilaster with a stone cap
    for z0, z1, w in ((.53, 1.40, .42), (1.75, 2.55, .32), (2.90, 3.70, .42), (4.0, 4.55, .32)): a, b = q(3.91, 3.92+w); P.box("stone", (a, -.55, z0), (b, .55, z1))      # stones along the jamb
    x = s*4.95; P.bar("iron", (x, -D+.02, 5.45), (x, -.72, 5.45), .045); P.cyl("iron", (x, -.72, 5.26), (x, -.72, 5.47), .15, 6, .03); P.cyl("iron", (x, -.72, 4.88), (x, -.72, 4.97), .09, 6, .02)
    Lm.cyl(None, (x, -.72, 4.93), (x, -.72, 5.30), .11, 6)
pier(Lp, -1); pier(Rp, 1)
n = 10; t = [pi*i/n for i in range(n+1)]
inner = [(-A*cos(a), S+BZ*sin(a)) for a in t]; outer = [(-(A+.42)*cos(a), S+(BZ+.42)*sin(a)) for a in t]
for i in range(n):
    (x0, z0), (x1, z1) = inner[i], inner[i+1]
    brick(Tp, "prism", [(x0, z0+.02), (x1, z1+.02), (x1, BT), (x0, BT)], -D, D)                      # brick over the arch, slice by slice
    Tp.prism("stone", [inner[i], inner[i+1], outer[i+1], outer[i]], -.55, .55)                     # stone ring
Tp.box("stone", (-.30, -.60, S+BZ-.05), (.30, .60, S+BZ+.62)); brick(Tp, "box", (-A-.04, -D, 6.40), (A+.04, D, BT))      # keystone, brick band tying the slices to the piers
Tp.box("wood", (-6.04, -.55, BT-.04), (6.04, .55, BT+.12)); Tp.box("plaster", (-5.98, -.44, BT+.10), (5.98, .44, 7.70)); Tp.box("wood", (-6.06, -.56, 7.66), (6.06, .56, 7.80))
for i in range(11): x = -5.85+11.7*i/10; Tp.box("wood", (x-.07, -.48, BT+.10), (x+.07, .48, 7.68))
for s in (-1, 1): Tp.prism("tile", [(s*.84, 7.62), (s*.84, 7.76), (0, 8.30), (0, 8.06)][::s], -6.16, 6.16, "x")
Tp.box("ridge", (-6.18, -.12, 8.22), (6.18, .12, 8.40))
finish(Lp, Rp, Tp, Lm, box=[((-3.90, -.9, .01), (3.90, .9, 4.46)), ((-3.0, -.9, 4.4), (3.0, .9, 5.32))])
