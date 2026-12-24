# Reception desk: a marble ring open at the back (+Y), thicker at its two ends, bronze bands, light strip hidden under the lower band, low worktop inside. All walls are one outline pushed in by d.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Deal"))
from deal import *
from math import asin
sheet(); B, L = Faces(), Faces(); R, RB, RI, H = 1.80, 1.10, 1.30, 1.12      # outside, inside of the thick ends, inside of the ring, height
A0, A1, E = radians(130), radians(410), radians(17); NO, NI = 36, 22          # the ring runs from A0 round the front to A1 (280 degrees); E: a thick end
def outline(d):
    """[(point, wall kind of the piece that starts there, metres along the outside)], the outside first, all walls moved in by d"""
    o, b, i = R-d, RB+d, RI+d; q = lambda r, a: Vector((r*cos(a), r*sin(a), 0)); e = lambda r: asin(d/r); out = []
    for k in range(NO+1): out.append((q(o, A0+e(o)+(A1-A0-2*e(o))*k/NO), "out" if k < NO else "end", (A1-A0)*R*k/NO))
    for k in range(3): out.append((q(b, A1-e(b)-(E-2*e(b))*k/2), "thick" if k < 2 else "step", 9.6+.17*k))
    for k in range(NI+1): out.append((q(i, A1-E+e(i)-(A1-A0-2*E+2*e(i))*k/NI), "in" if k < NI else "step", 10.3+k*.27))
    for k in range(3): out.append((q(b, A0+E-e(b)-(E-2*e(b))*k/2), "thick" if k < 2 else "end", 16.6+.17*k))
    return out
def wall(d0, z0, d1, z1, strip, only=None, F=B, inside=None):
    """a band of the outline from (d0, z0) up to (d1, z1); inside: other material for the inner wall between the thick ends"""
    P, Q = outline(d0), outline(d1); n = len(P)
    for k in range(n):
        (a, kind, s), (b, _, t), c, e = P[k], P[(k+1) % n], Q[k][0], Q[(k+1) % n][0]
        if only and kind not in only: continue
        t = t if t > s else s+(b-a).length; m = inside if inside and kind == "in" else strip; side = (b-a).cross(Z).normalized(); up = z1-z0; nn = side*up+Z*(d1-d0) if up else Z*(1 if d1 > d0 else -1)
        uv = [(0, 0)]*4 if F is L else [(M(m, u, z) if m in ("marble", "stone") else S(m, u, v)) for u, z, v in ((s, z0, 0), (t, z0, 0), (t, z1, 1), (s, z1, 1))]
        F.add([a+Z*z0, b+Z*z0, e+Z*z1, c+Z*z1], uv, nn)
wall(.12, 0, .12, .11, "dark"); wall(.12, .11, 0, .11, "bronze")              # set-back foot, underside of the band
wall(0, .11, 0, .185, "bronze"); wall(0, .185, .014, .192, "bronze")
wall(.014, .192, .014, .965, "marble", inside="taupe"); wall(.006, .965, .006, 1.03, "bronze", inside="taupe")
wall(.006, 1.03, 0, 1.042, "marble"); wall(0, 1.042, 0, H-.012, "marble"); wall(0, H-.012, .012, H, "marble")
top = [p for p, _, _ in outline(.012)]; B.add([p+Z*H for p in top], [M("marble", (p.x+2)*.95, (p.y+1.8)*.80) for p in top], Z)
# worktop inside, between the thick ends
a0, a1 = A0+E-.012, A1-E+.012; W = [(a0+(a1-a0)*k/NI) for k in range(NI+1)]; q = lambda r, a, z: Vector((r*cos(a), r*sin(a), z)); r0, r1 = RB+.03, RI+.03
for a, b in zip(W, W[1:]):
    m = -q(1, (a+b)/2, 0); u = [(x-W[0])*1.2 for x in (a, b)]
    for p, n, v in (([(r0, .76), (r1, .76)], Z, (.0, .2)), ([(r0, .72), (r0, .76)], m, (.2, .24)), ([(r0, .72), (r1, .72)], -Z, (0, .2))): B.add([q(p[0][0], a, p[0][1]), q(p[0][0], b, p[0][1]), q(p[1][0], b, p[1][1]), q(p[1][0], a, p[1][1])], [M("stone", u[0], v[0]), M("stone", u[1], v[0]), M("stone", u[1], v[1]), M("stone", u[0], v[1])], n)
wall(.045, .028, .045, .108, None, ("out", "end"), L)                         # the glow: a strip under the band, outside only
weld("Body", B); weld("Light", L)
