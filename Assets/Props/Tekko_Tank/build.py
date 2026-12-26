# Tekko Yard oil tank after Maaz's picture: pale steel plates with rust runs, stairs round the outside, railing on the roof.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Tekko"))
from tekko import *
tekko_sheet(); B, L = Plant("Body"), Plant("Lamps")
N, R, Z0, Z1 = 28, 5.95, .5, 8.06                                        # sides, radius of the tank, top of the plate, edge of the roof
FLAT = R*cos(pi/N)                                                       # wall in the middle of a side
P = lambda a, r, z, s=0: Vector((r*cos(radians(a))-s*sin(radians(a)), r*sin(radians(a))+s*cos(radians(a)), z))      # a: angle, 0 = +X, -90 = front; s: metres sideways
def both(c, p, a, b): u = B.uvs(c, [0, a, a, 0], [0, 0, b, b]); return [(p, u), (p[::-1], u[::-1])]
def strap(c, a, b, w, n):
    """flat bar from a to b whose face looks along n, seen from both sides"""
    a, b = Vector(a), Vector(b); s = (b-a).cross(Vector(n)).normalized()*w/2; return both(c, [a+s, b+s, b-s, a-s], (b-a).length, w)
def lamp(a, z, w=.17):
    """wall lamp: a pyramid that points outward"""
    r = FLAT-.05; p = [P(a, r, z-w, -w), P(a, r, z-w, w), P(a, r, z+w, w), P(a, r, z+w, -w)]; L.skin([([p[i], p[(i+1) % 4], P(a, r+.36, z)], [(.5, .5)]*3) for i in range(4)])
def drum(c, a, r, z0, z1, n=6, r2=None):
    """short round piece on the roof with a flat lid"""
    at = tuple(P(a, r, 0))[:2]; r2 = r2 or .2; B.drum([(r2, z0), (r2, z1, c)], n, at); B.skin([(B.circle(r2, z1, n, at), B.uvs("iron", [0]*n, [0]*n))])
# plate, wall of five rows of steel plates, roof
e = 7.56/cos(pi/N); B.drum([(e, 0), (e, Z0, "concrete", (), (.5, .6))], N); q = B.circle(e, Z0, N); B.skin([(q, B.uvs("concrete", [p[0] for p in q], [p[1] for p in q]))])
def plates(rows, wraps):
    """each row takes the whole pale strip: its dark edges are the seams, its chips become upright rust runs; joints stand half a plate off from row to row"""
    def uv(i, j): k = wraps/N; u = j*k+(i % 2)/16+i*.25; v0, v1 = B.at("band_pale", 0), B.at("band_pale", 1); return [(u, v0), (u+k, v0), (u+k, v1), (u, v1)]
    B.grid([B.circle(r, z, N) for r, z in rows], uv)
plates([(R, Z0-.1)]+[(R, Z0+(Z1-Z0)*i/5) for i in range(1, 6)], 3); B.drum([(R+.004, 7.80), (R+.09, 7.97, "girder")], N)
plates([(R+.09, 7.97), (2.7, 8.52)], 2); q = B.circle(2.7, 8.52, N); B.skin([([q[j], q[(j+1) % N], (0, 0, 8.70)], [(j*2/N, B.at("band_pale", 0)), ((j+1)*2/N, B.at("band_pale", 0)), ((j+.5)*2/N, B.at("band_pale", 1))]) for j in range(N)])
# stairs: two flights, a landing in front, a landing at the roof
FL = ((-134, -92, Z0, 3.6, 5, 12), (-92, -81, 3.6, 3.6, 1, 0), (-81, -8, 3.6, Z1, 8, 18), (-8, 8, Z1, Z1, 2, 0)); RO, RI = 7.06, FLAT-.03
S, path = [], []
for a0, a1, z0, z1, n, steps in FL:
    for i in range(n+(a1 == 8)): path.append((a0+(a1-a0)*i/n, z0+(z1-z0)*i/n))
    for i in range(steps): a, b, z = a0+(a1-a0)*i/steps, a0+(a1-a0)*(i+.85)/steps, z0+(z1-z0)*(i+1)/steps-.06; S += both("girder", [P(a, RI, z), P(a, RO, z), P(b, RO, z), P(b, RI, z)], 1.1, .4)
    if not steps:
        for i in range(n): a, b = a0+(a1-a0)*i/n, a0+(a1-a0)*(i+1)/n; S += both("roofing", [P(a, RI, z0), P(a, RO, z0), P(b, RO, z0), P(b, RI, z0)], 1.1, .8)
        for a in (a0+1.5, a1-1.5): S += strap("girder", P(a, RI, z0-1.1), P(a, RO-.05, z0-.1), .16, P(a+90, 1, 0))
for (a, z), (b, w) in zip(path, path[1:]):
    S += both("girder", [P(a, RO, z-.32), P(b, RO, w-.32), P(b, RO, w+.03), P(a, RO, z+.03)], 1.3, .35)
    for h in (1.0, .52): S += both("ochre", [P(a, RO-.02, z+h-.045), P(b, RO-.02, w+h-.045), P(b, RO-.02, w+h+.045), P(a, RO-.02, z+h+.045)], 1.3, .09)
for a, z in path: S += strap("ochre", P(a, RO-.02, z-.05), P(a, RO-.02, z+1.0), .08, P(a, 1, 0))
for h in (1.0, .52): S += strap("ochre", P(8, RO-.02, Z1+h), P(8, R-.1, Z1+h), .09, P(98, 1, 0))
B.skin(S)
# railing on the roof, open at the stairs
K, T = 15, R-.12; A = [12+(336)*i/(K-1) for i in range(K)]; S = []
for a, b in zip(A, A[1:]):
    for h in (.95, .5): S += both("ochre", [P(a, T, Z1+h-.045), P(b, T, Z1+h-.045), P(b, T, Z1+h+.045), P(a, T, Z1+h+.045)], 2.4, .09)
for a in A: S += strap("ochre", P(a, T, Z1-.1), P(a, T, Z1+.95), .08, P(a, 1, 0))
B.skin(S)
# ladder at the back
a, r = 128, FLAT+.22
B.skin([f for s in (-.28, .28) for f in strap("ochre", P(a, r, .4, s), P(a, r, 9.2, s), .09, P(a, 1, 0))]+[(p, B.uvs("ochre", [0, .6, .6, 0], [0, 0, .1, .1])) for z in np.arange(.95, 8.1, .5) for p in ([P(a, r, z, -.3), P(a, r, z, .3), P(a, r, z+.08, .3), P(a, r, z+.08, -.3)],)]
       +[f for z in (1.2, 7.6) for s in (-.28, .28) for f in strap("ochre", P(a, FLAT-.05, z, s), P(a, r+.02, z, s), .08, (0, 0, 1))])
# pipes on the wall and at the foot
for a in (180, 90): B.pipe("sheet", [P(a, 5.7, 7.35), P(a, 6.28, 7.35), P(a, 6.28, 1.45), P(a, 6.95, 1.1), P(a, 6.95, .4)], .13, 5)
for a in (-150, 40): B.pipe("sheet", [P(a, 5.7, 1.15), P(a, 6.45, 1.15), P(a, 6.45, .4)], .15, 4)
# on the roof: pipe, vents, lids, red hut, red lamps
B.pipe("sheet", [P(45, .8, 8.5), P(45, .8, 9.15), P(45, 4.6, 9.15), P(45, 5.1, 8.8), P(45, 5.1, 8.0)], .15, 5)
drum("sheet", 0, .0, 8.55, 9.0, 6, .26); drum("sheet", 125, 2.9, 8.35, 8.62, 6, .5); drum("sheet", -125, 3.0, 8.35, 8.62, 6, .5); drum("sheet", -50, 2.7, 8.4, 8.95); drum("sheet", 20, 3.9, 8.2, 8.75)
B.block("rust", (4.0, -.5, 8.1), (5.0, .5, 9.05), "bt"); B.skin([(p, B.uvs("rust", [0, 1.2, 1.2, 0], [0, 0, 1.2, 1.2])) for p in ([(3.9, -.6, 9.25), (5.1, -.6, 9.0), (5.1, .6, 9.0), (3.9, .6, 9.25)], [(3.9, .6, 9.25), (5.1, .6, 9.0), (5.1, -.6, 9.0), (3.9, -.6, 9.25)])])
for a in (180, 90, -90): x, y, _ = P(a, R-.3, 0); B.post("iron", x, y, 8.0, 9.7, .1); B.block("beacon", (x-.13, y-.13, 9.68), (x+.13, y+.13, 10.08), "")
# lamps: over the stairs, by the ladder, round the back
for a, z in ((-115.7, 3.4), (-90, 5.4), (-51.4, 7.2), (0, 3.2), (64.3, 3.2), (141.4, 3.2), (-167.1, 3.2)): lamp(a, z)
finish(B, L)
