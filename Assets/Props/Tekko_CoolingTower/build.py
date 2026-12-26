# Tekko cooling tower after Maaz's picture: curved shell of weathered plates on slanted legs, open at the top (dark floor inside), walkway round the foot
# with a yellow railing and lamps on posts, a ladder with three platforms and lamps up the +x side, red lamp at the top.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Tekko"))
from tekko import *
tekko_sheet(); B, L, K = Plant("Body"), Plant("Lamps"), Plant("Beacon")
N, TOP = 24, 41.0
PROF = [(13.2, 6.0), (11.7, 14.0), (10.45, 22.0), (9.75, 30.0), (9.65, 36.0), (10.0, TOP)]    # shell: (radius, height) from the foot up
rad = lambda z: float(np.interp(z, [p[1] for p in PROF], [p[0] for p in PROF]))
B.drum([PROF[0]]+[(r, z, "sheet") for r, z in PROF[1:]], N)                                    # outside
IN = [(9.70, TOP), (9.35, 36.0), (9.45, 30.0)]; B.drum([IN[0]]+[(r, z, "sheet") for r, z in IN[1:]], N)     # inside, seen from above (top down: faces look in)
o, i = B.circle(10.0, TOP, N), B.circle(9.70, TOP, N); B.skin([([i[j], o[j], o[(j+1) % N], i[(j+1) % N]], B.uvs("concrete", [0, 1, 1, 0], [0, 0, .3, .3])) for j in range(N)])   # rim
d = B.circle(9.5, 30.0, N); B.skin([(d, B.uvs("iron", [c[0] for c in d], [c[1] for c in d]))])      # dark floor inside
# ---- ring beam, slanted legs, feet
B.drum([(13.0, 5.55), (13.35, 5.85, "girder"), (13.05, 6.15, "girder")], N)
for k in range(12):
    a = radians(30*k); fx, fy = 14.15*cos(a), 14.15*sin(a); B.block("concrete", (fx-.55, fy-.55, 0), (fx+.55, fy+.55, .45), "b")
    for s in (-1, 1): t = a+s*radians(15); B.beam("girder", (fx, fy, .40), (13.05*cos(t), 13.05*sin(t), 5.75), .42)
# ---- walkway round the foot, lamps on posts
ZW = 6.25; B.deck(13.10, 14.45, ZW, N, step=3)
for k in range(10):
    a = radians(18+36*k); x, y = 14.25*cos(a), 14.25*sin(a); B.post("ochre", x, y, ZW-.02, ZW+1.6, .08); L.box(None, (x-.13, y-.13, ZW+1.57), (x+.13, y+.13, ZW+1.80))
# ---- ladder up the +x side, platforms with a rail and a lamp, red lamp on top
P = lambda z, out=.45: (rad(z)+out, 0, z)
LV = [ZW, 16.0, 26.0, 34.0, 40.5]
for z0, z1 in zip(LV, LV[1:]):
    for y in (-.25, .25): a, b = P(z0), P(z1); B.beam("ochre", (a[0], y, z0-.02), (b[0], y, z1+.02), .06)
    for q in (.33, .66): z = z0+(z1-z0)*q; x = a[0]+(b[0]-a[0])*q; B.beam("ochre", (x, -.27, z), (x, .27, z), .05)
for z in LV[1:]:
    r = rad(z); B.block("roofing", (r-.10, -.95, z-.12), (r+1.45, .95, z), ""); e = r+1.40
    for zz in (z+.55, z+1.05): B.beam("ochre", (e, -.95, zz), (e, .95, zz), .06)
    for y in (-.92, .92): B.post("ochre", e, y, z-.02, z+1.08, .07)
    B.post("ochre", r+.25, .80, z-.02, z+1.55, .08); L.box(None, (r+.13, .68, z+1.52), (r+.37, .92, z+1.75))
r = rad(40.5); B.post("ochre", r+1.0, -.6, 40.48, 41.52, .10); K.cyl(None, (r+1.0, -.6, 41.50), (r+1.0, -.6, 41.98), .20, 8)
n = sum(len(f)-2 for p in (B, L, K) for f in p.f); assert n <= 2000, n
finish(B, L, K)
