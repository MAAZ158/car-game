# Tekko Yard chimney after Maaz's picture: concrete stack, five red and white bands over the middle platform, ring platform and red lamps on top.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Tekko"))
from tekko import *
tekko_sheet(); B, L, R = Plant("Body"), Plant("Lamps"), Plant("Beacon")
N, A, FOOT, MID, TOP = 12, -30, 3.4, 30.2, 54.9                          # A: side of the ladder; tops of the foot and of the two platforms
at = lambda a, r, z, s=0: (r*cos(radians(a))-s*sin(radians(a)), r*sin(radians(a))+s*cos(radians(a)), z)      # s: metres sideways
flat = lambda r: r*cos(pi/N)                                             # wall in the middle of a facet
low = lambda z: 2.62+(2.14-2.62)*(z-FOOT)/(MID-FOOT)                     # radius of the concrete shaft, of the banded one
high = lambda z: 1.98+(1.52-1.98)*(z-MID)/(TOP-MID)
def lamp(a, r, z, w=.27):
    """lamp on the wall: a pyramid that points outward, seen from every side with four triangles"""
    p = [at(a, r-.02, z-w, -w), at(a, r-.02, z-w, w), at(a, r-.02, z+w, w), at(a, r-.02, z+w, -w)]; L.skin([([p[i], p[(i+1) % 4], at(a, r+.36, z)], [(.5, .5)]*3) for i in range(4)])
def quad(c, a, r0, z0, r1, z1, s0, s1, both=False):
    p = [at(a, r0, z0, s0), at(a, r0, z0, s1), at(a, r1, z1, s1), at(a, r1, z1, s0)]; u = B.uvs(c, [0, .1, .1, 0], [0, 0, .1, .1]); B.skin([(p, u)]+([(p[::-1], u[::-1])] if both else []))
REG["concrete_lamp"] = REG["sheet_lamp"]                                 # lamp light on concrete: the grey strip with a light pool has nearly the same tone
# foot, shaft, bands, open top
e = 3.08/cos(pi/N); B.drum([(e, 0), (e, .62, "concrete"), (2.6, .62, "concrete")], N); B.drum([(2.92, .5), (2.88, FOOT, "concrete", (-90, 0, 90, 180), (0, .98)), (2.4, FOOT, "concrete")], N)
Z = [FOOT-.1+(MID-FOOT+.1)*i/3 for i in range(4)]; B.drum([(low(Z[0]), Z[0])]+[(low(k), k, "concrete", F, (0, .98)) for k, F in zip(Z[1:], ((150,), (-60,), ()))], N)
B.drum([(high(MID-.1), MID-.1)]+[(high(k), k, c) for k, c in ((32.7, "band_red"), (37.9, "band_pale"), (43.2, "band_red"), (48.3, "band_pale"), (TOP, "band_red"))], N)
B.drum([(1.46, TOP-.1), (1.42, 57.75, "concrete", (), (0, .98))], N); B.drum([(1.42, 57.74), (1.02, 57.75, "concrete"), (.95, 57.0, "roofing")], N); B.skin([(B.circle(1.0, 57.1, N), B.uvs("hollow", [0]*N, [0]*N))])
# platforms: brackets underneath, railing with two bars; the upper one of the middle platform is seen from both sides
for r0, r1, z, wall in ((1.9, 3.10, MID, low), (1.45, 2.52, TOP, high)):
    B.deck(r0, r1, z, N, rail=False); r = r1-.06
    for a, b, k in ((.95, 1.05, 2), (.46, .55, 1)):
        P, Q = B.circle(r, z+a, N), B.circle(r, z+b, N); u = B.uvs("ochre", [0, 1.3, 1.3, 0], [0, 0, .1, .1]); F = [[P[j], P[(j+1) % N], Q[(j+1) % N], Q[j]] for j in range(N)]; B.skin([(p, u) for p in F]+[(p[::-1], u[::-1]) for p in F if k == 2 and z == MID])
    for j in range(0, N, 2): quad("ochre", -105+30*j, r, z-.05, r, z+1, -.05, .05, z == MID)
    for a in range(-75, 285, 90): k = wall(z-1.2)-.05; p = [at(a, k, z-1.2), at(a, r1-.1, z-.2), at(a, k, z-.2)]; u = B.uvs("girder", [0, 1, 0], [0, 1, 1]); B.skin([(p, u), (p[::-1], u[::-1])])
# ladder: two rails, rungs, small landing
for f, z0, z1 in ((low, FOOT-.1, MID+.1), (high, MID-.1, TOP+.1)):
    g = lambda z: flat(f(z))+.26
    for s in (-.30, .30): B.rib("ochre", at(A, g(z0), z0, s), at(A, g(z1), z1, s), A, .09, .09)
    for i in range(27):                                                  # rungs: close together up to the landing, where players see them
        z = FOOT+.7+1.1*i if i < 7 else 13.2+(i-7)*2.15
        if z0+.3 < z < z1-.3: quad("ochre", A, g(z), z, g(z), z+.09, -.32, .32)
g = flat(low(11.7)); x, y, _ = at(A, (g+2.95)/2, 0); d = (3.15-g)/2; B.box("girder", (x-d, y-.62, 11.5), (x+d, y+.62, 11.7), turn=A)
for z in (12.6,): quad("ochre", A, 3.02, z, 3.02, z+.09, -.62, .62); [B.skin([(p, B.uvs("ochre", [0, .6, .6, 0], [0, 0, .1, .1]))]) for p in ([at(A, g-.05, z, -.62), at(A, 3.02, z, -.62), at(A, 3.02, z+.09, -.62), at(A, g-.05, z+.09, -.62)], [at(A, 3.02, z, .62), at(A, g-.05, z, .62), at(A, g-.05, z+.09, .62), at(A, 3.02, z+.09, .62)])]
# lamps
for a, r, z in ((150, low(12), Z[1]-.4), (-60, low(21), Z[2]-.4), (-90, high(53), 53.2)): lamp(a, flat(r), z)
for a in (-90, 0, 90, 180): lamp(a, 2.72, FOOT-.4); lamp(a, 2.72, MID+.24)
# red lamps on top
for a in (0, 180): x, y, _ = at(a, 1.30, 0); R.box(None, (x-.2, y-.2, 57.7), (x+.2, y+.2, 58.8))
finish(B, L, R)
