# Tekko Yard blast furnace after Maaz's picture: round tiers with a ring platform on each, thick pipes that bend down to the ground, a glowing band near the foot.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Tekko"))
from tekko import *
tekko_sheet(); B, H, L, R = Plant("Body"), Plant("Hot"), Plant("Lamps"), Plant("Beacon")
D = [11.15, 20.55, 29.7, 34.65, 38.0]                                   # tops of the five ring platforms
N = 18
at = lambda a, r, z: (r*cos(radians(a)), r*sin(radians(a)), z)
def lamp(a, r, z, n=N, w=.46):
    """lamp on the round wall, looks outward from the middle of the facet nearest to angle a"""
    a = round((a+90)/360*n)/n*360-90
    x, y, _ = at(a, r+.10, z); L.box(None, (x-.22, y-w/2, z-.10), (x+.22, y+w/2, z+.10), turn=a)
def ribs(angles, r0, z0, r1, z1, w=.24, d=.20): [B.rib("girder", at(a, r0, z0), at(a, r1, z1), a, w, d) for a in angles]
def hoop(r, z, h=.40, o=.18): B.drum([(r-.03, z-h/2), (r+o, z, "girder"), (r-.03, z+h/2, "girder")], N)
# foot
S = [(6.4, -9.8), (9.8, -6.4), (9.8, 6.4), (6.4, 9.8), (-6.4, 9.8), (-9.8, 6.4), (-9.8, -6.4), (-6.4, -9.8)]
B.skin([([(*S[i], 0), (*S[(i+1) % 8], 0), (*S[(i+1) % 8], .62), (*S[i], .62)], B.uvs("concrete", *((lambda w: ([0, w, w, 0], [0, 0, .62, .62]))((Vector(S[i])-Vector(S[(i+1) % 8])).length)))) for i in range(8)]+[([(*p, .62) for p in S], B.uvs("concrete", [p[0] for p in S], [p[1] for p in S]))])
F = (-60, -120, 0, 180); B.drum([(5.75, .55), (5.60, 3.8, "sheet", F), (5.40, 5.35, "sheet", (), (.4, 1))], N); H.drum([(5.22, 5.3), (5.18, 7.9, None)], N); B.drum([(5.28, 7.75), (5.0, D[0], "firewall")], N)
[lamp(a, 5.62, 3.72) for a in F]; hoop(5.36, 5.35); hoop(5.24, 7.85)
ribs([20*i for i in range(N)], 5.27, 5.3, 5.23, 7.9, .15, .14); ribs((-100, -80, -30, 30, 70, 130, 150, -150), 5.80, .5, 5.48, 5.3, .42, .40)
B.block("girder", (-1.45, -6.02, .5), (1.45, -5.2, 3.55), "bk"); B.block("sheet", (-1.12, -6.08, .5), (-.02, -5.8, 3.15), "bk"); B.block("sheet", (.02, -6.08, .5), (1.12, -5.8, 3.15), "bk")
# tiers: (radius at the foot, radius at the top), lamps over the platform, lamps under the next one
T = [(4.90, 4.25, D[0], D[1], (-90, -30, -150, 50, 130), (-90,)), (4.0, 3.4, D[1], D[2], (-90, -144, 0, 90), (-90,)), (3.05, 2.55, D[2], D[3], (-54, -126, 90), ()), (2.25, 1.90, D[3], D[4], (-54, -126, 90), ())]
for i, (r0, r1, z0, z1, low, high) in enumerate(T):
    k = 2.7 if i < 2 else 2.0; m = r0+(r1-r0)*k/(z1-z0); n = N if i < 2 else 14
    B.drum([(r0, z0-.06), (m, z0+k, "sheet", low), (r1, z1-.10, "sheet", high)], n); [lamp(a, m, z0+k-.12, n) for a in low]; [lamp(a, r1, z1-.44, n) for a in high]
    if i < 3: ribs([22.5+45*j for j in range(8)], r0+.05, z0-.05, r1+.05, z1-.05)
for z, r0, r1, n in ((D[0], 4.8, 6.10, N), (D[1], 3.9, 5.75, N), (D[2], 2.95, 4.85, 16), (D[3], 2.15, 3.75, 14), (D[4], 1.1, 2.85, 12)):
    B.deck(r0, r1, z, n)
    for a in (22.5+45*j for j in range(8 if n > 14 else 0)):               # brackets under the platform, seen from both sides
        k = r0+.35; p = [at(a, k-.3, z-1.35), at(a, r1-.12, z-.24), at(a, k-.3, z-.24)]; u = B.uvs("girder", [0, 1, 0], [0, 1, 1]); B.skin([(p, u), (p[::-1], u[::-1])])
# stack with two smaller pipes, red lamps, four rods
B.drum([(1.22, D[4]-.1), (1.16, 43.05, "sheet")], 10); B.drum([(1.13, 42.88), (1.32, 42.95, "girder"), (1.32, 43.45, "girder"), (1.0, 43.45, "girder"), (.98, 42.6, "roofing")], 10); B.skin([(B.circle(1.0, 42.7, 10), B.uvs("hollow", [0]*10, [0]*10))])
for x, y, r, z in ((-1.50, -.50, .48, 42.0), (-.60, -1.55, .34, 41.0), (1.85, .30, .28, 40.1)): B.cyl("steelbare" if r < .27 else "iron", (x, y, D[4]-.1), (x, y, z), r, 8)
for a in (45, 135, 225, 315): x, y, _ = at(a, 1.2, 0); B.post("girder", x, y, 42.8, 44.8, .13, skip="b")
for a in (45, 135, 225, 315): x, y, _ = at(a, 1.35, 0); R.box(None, (x-.15, y-.15, 43.02), (x+.15, y+.15, 43.36))
R.box(None, (-1.65, -.65, 41.95), (-1.35, -.35, 42.25))
# thick pipes: angle, height, radius where they go down, foot
for a, z, q, z0, r in ((8, 27.9, 7.1, .5, .66), (172, 25.4, 7.4, .5, .66), (-26, 17.3, 8.6, .5, .70), (-154, 17.3, 8.6, .5, .70), (-52, 15.6, 7.9, .5, .60), (-128, 15.6, 7.9, .5, .60), (38, 17.3, 8.5, .5, .66), (142, 17.3, 8.5, .5, .66), (90, 32.0, 5.35, D[0]-.1, .60)):
    p = B.bend(a, 1.6 if z > 30 else 2.4, z, q, z0); k = B.pipe("sheet", p, r)
    c, s = cos(radians(a)), sin(radians(a)); B.pipe("girder", [p[3], (p[3][0], p[3][1], z-1.62)], r+.08, r2=r-.03, side=k)
    if z0 < 1: B.pipe("girder", [(p[4][0], p[4][1], .5), (p[4][0], p[4][1], 1.0)], r+.12, r2=r-.03, side=k)
# upright vessels at the sides with small round platforms
for x, y, r, z0, z1 in ((-4.75, .7, .50, D[1]-.1, 35.2), (4.55, -.5, .46, D[1]-.1, 35.6)):
    B.drum([(r, z0), (r, z1-.25, "girder"), (r*.2, z1, "girder")], 10, (x, y)); B.deck(0, 1.0, 32.6, 8, (x, y)); L.cyl(None, (x, y, z1-.06), (x, y, z1+.16), .15, 6); B.beam("girder", (x, y, 32.3), (0, y*.5, 32.3), .30, .24)
B.deck(0, 1.5, 18.9, 10, (7.03, .99)); B.beam("girder", (7, .99, 18.6), (3, .4, 18.6), .3, .3)
# pipe stands at the four corners: platform on legs with a railing
for sx in (-1, 1):
    for y0, y1 in ((-7.4, -2.3), (3.0, 7.0)):
        x0, x1, z = 5.1, 9.45, 4.7; lo, hi = sorted((sx*x0, sx*x1)); B.block("girder", (lo, y0, z-.24), (hi, y1, z), "")
        for x, y in ((x1-.12, y0+.12), (x1-.12, y1-.12), (x0+.12, y0+.12 if y0 < 0 else y1-.12)): B.post("girder", sx*x, y, .55, z-.1, .24)
        e = y0+.06 if y0 < 0 else y1-.06; o = y1-.06 if y0 < 0 else y0+.06; B.rail([(sx*x0, e, z), (sx*(x1-.06), e, z), (sx*(x1-.06), o, z)], 1.05, 2.5)
finish(B, H, L, R)
