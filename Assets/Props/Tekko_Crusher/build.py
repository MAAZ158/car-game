# Tekko Yard car crusher after Maaz's picture: yellow frame, press head on four cylinders, open chamber to the front, red cabin on a platform to the right.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Tekko"))
from tekko import *
tekko_sheet(); B, L = Plant("Body"), Plant("Lamps")
XL, XR, YF, YB = (-4.19, -3.67), (2.21, 2.73), (-2.04, -1.52), (.93, 1.45)    # the four columns
MID, TOP, CX, CY, PY = 6.16, 9.35, (-2.15, .65), (-1.15, .56), -.30           # platform, top of the frame, cylinders, line of the main pipe
def two(c, p, a, b): u = B.uvs(c, [0, a, a, 0], [0, 0, b, b]); return [(p, u), (p[::-1], u[::-1])]
def strap(c, a, b, w, n, both=True):
    """flat bar from a to b whose face looks along n"""
    a, b = Vector(a), Vector(b); s = (b-a).cross(Vector(n)).normalized()*w/2; f = two(c, [a+s, b+s, b-s, a-s], (b-a).length, w); return f if both else [q for q in f if (q[0][1]-q[0][0]).cross(q[0][2]-q[0][0]).dot(Vector(n)) > 0]
def rail(pts, h=.92, step=3.3, hide=()):
    """railing of flat bars, seen from both sides; hide: points whose post would stand inside a column"""
    out = []
    for e, (a, b) in enumerate(zip(pts, pts[1:])):
        a, b = Vector(a), Vector(b); n = max(1, round((b-a).length/step)); d = (b-a).normalized(); o = d.cross((0, 0, 1)); U = Vector((0, 0, 1))
        for k in (h, h*.52): out += strap("ochre", a+U*k, b+U*k, .075, o)
        for i in range(e > 0, n+1):
            if e+i/n in hide: continue
            p = a+(b-a)*i/n; out += strap("ochre", p-U*.05, p+U*h, .07, o)
    return out
def lamp(x, y, z, dx, dy, w=.13):
    """wall lamp: a pyramid that points outward"""
    t = Vector((-dy, dx, 0))*w; c = Vector((x, y, z)); u = Vector((0, 0, w)); p = [c-t-u, c+t-u, c+t+u, c-t+u]; L.skin([([p[i], p[(i+1) % 4], c+Vector((dx, dy, 0))*.24], [(.5, .5)]*3) for i in range(4)])
def stripes(k, lo, hi, skip="b"):
    """hazard block with k times narrower stripes; a minus sign leans them to the right"""
    a = len(B.uv); B.block("hazard", lo, hi, skip); B.uv[a:] = [[(u*k, v) for u, v in q] for q in B.uv[a:]]
# foot
B.block("concrete", (-4.76, -2.55, 0), (4.76, 3.08, .35)); [B.block("concrete", (a, -2.78, 0), (b, -2.5, .35), "bk") for a, b in ((-4.76, -3.2), (1.7, 3.2))]
for a, b in ((-4.53, -3.37), (1.87, 3.02)): stripes(-2, (a, -2.36, .33), (b, 1.74, 1.13))
# frame: columns, beams on top and at platform height, braces
for x in (XL, XR):
    for y in (YF, YB): B.block("ochre", (x[0], y[0], 1.1), (x[1], y[1], 8.70), "bt")
    B.block("ochre", (x[0], YF[1]-.02, 8.68), (x[1], YB[0]+.02, 9.31), "fk"); B.block("ochre", (x[0]+.08, YF[1]-.02, 5.80), (x[1]-.08, YB[0]+.02, 6.12), "fk")
for y in (YF, YB): B.block("ochre", (XL[0]-.06, y[0]-.05, 8.64), (XR[1]+.06, y[1]+.05, TOP), ""); B.block("ochre", (XL[1]-.02, y[0]+.06, 5.77), (XR[0]+.02, y[1]-.06, MID), "lr")
S = []
for x, n in ((-4.0, -1), (2.54, 1)):
    for z0, z1, two_sided in ((6.1, 8.7, True), (3.7, 5.8, False), (1.1, 3.7, False)):
        S += strap("ochre", (x, YF[1]-.1, z0), (x, YB[0]+.1, z1), .24, (n, 0, 0), two_sided)+strap("ochre", (x+n*.03, YF[1]-.1, z1), (x+n*.03, YB[0]+.1, z0), .24, (n, 0, 0), two_sided)
    S += strap("ochre", (x+n*.05, YF[1]-.1, 3.7), (x+n*.05, YB[0]+.1, 3.7), .24, (n, 0, 0), False)
B.skin(S)
for y in (-1.78, 1.19):
    for x, k in ((XL[1]-.05, CX[0]), (XR[0]+.05, CX[1])):
        a, b = (x, y, 6.75), (k+(.1 if k < 0 else -.1), y, 8.72)
        if y < 0: B.beam("ochre", a, b, .2, .22)
        else: B.skin(strap("ochre", a, b, .22, (0, 1, 0)))
B.skin([f for x in (-3.72, 2.26) for f in strap("ochre", (-.73+(.25 if x > 0 else -.25), 1.27, 5.85), (x, 1.27, 1.25), .24, (0, 1, 0), False)])
# press: bed, chamber, back wall with ribs, head with gussets
B.block("ochre", (-3.40, -1.80, .33), (1.90, .98, 1.15), "btlr"); stripes(-1.5, (-3.40, -1.95, 1.08), (1.90, -1.6, 1.5), "bklr")
B.block("sheet", (-3.36, -1.62, 1.3), (1.86, .80, 1.47), "blrfk")
for a, b in ((-3.52, -3.34), (1.84, 2.02)): B.block("sheet", (a, -1.62, 1.0), (b, 1.0, 5.15), "b")
B.skin([B.sheet("sheet", (-3.36, .74), (1.86, .74), 1.4, 4.8)]); B.block("ochre", (-3.36, .72, 1.1), (1.86, 1.0, 4.74), "blrf")
R = [f for x in (-2.3, -1.25, -.2, .85) for f in strap("ochre", (x, 1.004, 1.1), (x, 1.05, 4.76), .15, (0, 1, 0), False)]+[f for z in (2.0, 2.9, 3.8) for f in strap("ochre", (-3.72, 1.06, z), (2.26, 1.06, z), .13, (0, 1, 0), False)]
B.skin(R); B.block("sheet", (-3.36, -1.78, 3.87), (1.86, .76, 4.17), "klr"); B.block("ochre", (-3.36, -1.30, 4.15), (1.86, .60, 4.74), "blr")
G = []
for x in np.linspace(-2.95, 1.45, 5):
    q = [(x, -1.72, 4.15), (x, -1.28, 4.15), (x, -1.28, 4.72)]; u = B.uvs("ochre", [0, .4, .4], [0, 0, .5]); w = .05; a, b = [(x+s*w, *c[1:]) for s, c in ((1, q[0]), (1, q[2]))], [(x-w, *c[1:]) for c in (q[0], q[2])]; G += [([(c[0]+w, *c[1:]) for c in q], u), ([(c[0]-w, *c[1:]) for c in q][::-1], u[::-1]), ([b[0], a[0], a[1], b[1]], B.uvs("ochre", [0, .1, .1, 0], [0, 0, .6, .6]))]
B.skin(G)
# cylinders with their heads on two cross beams
for x in CX:
    B.block("ochre", (x-.36, YF[1]-.02, 8.95), (x+.36, YB[0]+.02, TOP-.03), "fk")
    for y in CY:
        B.block("ochre", (x-.34, y-.34, TOP-.05), (x+.34, y+.34, 10.10)); B.drum([(.40, 10.08), (.40, 10.36, "sheet")], 6, (x, y)); B.skin([(B.circle(.40, 10.36, 6, (x, y)), B.uvs("iron", [0]*6, [0]*6))])
        B.drum([(.16, 4.72), (.16, 6.6, "sheet")], 4, (x, y)); B.drum([(.36, 6.5), (.36, 8.97, "sheet")], 6, (x, y)); B.skin([(B.circle(.36, 6.5, 6, (x, y))[::-1], B.uvs("iron", [0]*6, [0]*6))])
# platform: front right, right, back
def deck(x0, y0, x1, y1, skip): B.block("roofing", (x0, y0, MID-.06), (x1, y1, MID), "lrfkb"); B.block("ochre", (x0, y0, 5.82), (x1, y1, MID), "t"+skip)
deck(1.36, -3.08, 4.65, -2.0, "k"); deck(2.71, -2.0, 4.65, 1.43, "fkl"); deck(-1.0, 1.43, 4.65, 2.65, "f")
K = []
for a, b, n in (((2.47, -2.0, 4.6), (2.47, -3.0, 5.84), (1, 0, 0)), ((2.71, -1.78, 4.4), (4.4, -1.78, 5.84), (0, -1, 0)), ((2.71, 1.19, 4.4), (4.4, 1.19, 5.84), (0, -1, 0)), ((2.47, 1.43, 4.6), (2.47, 2.55, 5.84), (1, 0, 0))): K += strap("ochre", a, b, .2, n)
B.skin(K)
B.skin(rail([(-3.7, -1.95, MID), (1.36, -1.95, MID), (1.36, -3.04, MID), (4.61, -3.04, MID), (4.61, -2.55, MID)], hide=(0,))+rail([(4.61, -.75, MID), (4.61, 2.61, MID)])+rail([(3.8, 2.61, MID), (-.96, 2.61, MID), (-.96, 1.36, MID), (-3.7, 1.36, MID)], hide=(3,))+rail([(-1.7, -1.98, TOP), (2.68, -1.98, TOP), (2.68, 1.39, TOP)], .62))
# ladder
y = 2.70; B.skin([f for x in (3.88, 4.48) for f in strap("ochre", (x, y, .3), (x, y, 7.05), .09, (0, 1, 0))]+[f for z in np.arange(.85, 6.1, .72) for f in strap("ochre", (3.86, y, z), (4.50, y, z), .07, (0, 1, 0))])
# cabin
x0, x1, y0, y1, h0, h1 = 2.75, 4.55, -2.55, -.75, 8.50, 8.18; C = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; H = [h0, h1, h1, h0]
B.skin([B.sheet("rust", C[i], C[(i+1) % 4], MID-.03, 8.5, v=(0, .98), top=(H[i], H[(i+1) % 4])) for i in range(4)])
e = .10; D = [(x0-.02, y0-e), (x1+e, y0-e), (x1+e, y1+e), (x0-.02, y1+e)]; lo = [(*d, h-.02) for d, h in zip(D, H)]; hi = [(*d, h+.10) for d, h in zip(D, H)]
B.skin([B.slope("rust", [hi[1], hi[2], hi[3], hi[0]])]+[([lo[i], lo[(i+1) % 4], hi[(i+1) % 4], hi[i]], B.uvs("rust", [0, 1.8, 1.8, 0], [0, 0, .1, .1])) for i in range(3)])
def panel(c, a, b, z0, z1):
    """panel on the cabin wall: its lower edge touches the wall, its upper edge stands 3 cm off; a door is upright and stands on the platform"""
    p, u = B.sheet(c, a, b, z0, z1); n = Vector((b[1]-a[1], a[0]-b[0], 0)).normalized(); return [Vector(q)+n*(.015 if z0 < MID else .03 if q[2] > z0+.01 else .004) for q in p], u
f, r, k = y0, x1, y1; flat = lambda p, c: (p[0], B.uvs(c, [0]*4, [0]*4))
B.skin([flat(panel("win", (3.02, f), (3.66, f), MID-.03, 8.05), "iron"), panel("win", (3.12, f-.017), (3.56, f-.017), 7.05, 7.90), panel("win", (3.80, f), (4.38, f), 6.98, 7.90), panel("win", (r, -2.32), (r, -.98), 6.98, 7.86), flat(panel("win", (4.3, k), (3.65, k), MID-.03, 8.05), "iron")])
# main pipe: from the vessel up behind the cabin, across the top, down on the left
P = B.pipe("sheet", [(3.45, PY, 1.7), (3.45, PY, 3.0), (3.08, PY, 3.5), (3.08, PY, 9.35), (2.72, PY, 9.76), (-3.05, PY, 9.76), (-3.42, PY, 9.38), (-3.42, PY, 7.9)], .16, 4)
for x in CX:                                                             # hoses beside the front cylinders
    s = 1 if x < 0 else -1; B.pipe("sheet", [(x+s*.36, -1.3, 8.45), (x+s*.82, -1.3, 8.2), (x+s*.82, -1.3, 4.6)], .05, 3)
def lying(c, p, d, r, n, tip, both=True):
    """tank on its side: wall and two shallow round ends"""
    p, d = Vector(p), Vector(d); e = d.normalized(); s = e.cross((0, 0, 1)); t = Vector((0, 0, 1)); ring = lambda q, r: [q+r*(cos(2*pi*(j+.5)/n)*t+sin(2*pi*(j+.5)/n)*s) for j in range(n)]
    A, C = ring(p, r), ring(p+d, r); u = lambda j, a, b: [(a, B.at(c, j/n)), (a, B.at(c, (j+1)/n)), (b, B.at(c, (j+1)/n)), (b, B.at(c, j/n))]
    B.grid([A, C], lambda i, j: u(j, .1, .3)); B.skin([([p-e*tip, A[(j+1) % n], A[j]], u(j, 0, .1)[:3]) for j in range(n)]+[([p+d+e*tip, C[j], C[(j+1) % n]], u(j, 0, .1)[:3]) for j in range(n) if both])
lying("sheet", (3.45, -1.05, 1.34), (0, 1.5, 0), .44, 7, .16); B.block("iron", (3.25, -.85, .33), (3.65, .25, 1.05), "bt")
# pump and oil tank at the back
B.block("sheet", (-.74, 1.78, .33), (1.47, 2.86, 1.70), "bf"); B.block("sheet", (.80, 2.15, 1.68), (1.10, 2.45, 2.35), "b"); lying("sheet", (-2.2, 2.3, .68), (1.48, 0, 0), .37, 5, .12, False)
B.pipe("sheet", [(-1.4, 2.3, .95), (-1.4, 2.3, 1.45), (-.7, 2.3, 1.45)], .08, 3); B.pipe("sheet", [(.3, 2.3, 1.68), (.3, 2.3, 2.85), (3.45, 2.3, 2.85), (3.45, .2, 1.68)], .08, 3)
# lamps
for x, y, a, b in ((XL[0], YF[0], -1, -1), (2.47, YF[0], 0, -1), (XL[0], YB[1], -1, 1), (2.47, YB[1], 0, 1)): k = 1/(a*a+b*b)**.5; lamp(x-a*.05, y-b*.05, 3.75, a*k, b*k, .16)      # the left ones sit on the corner: seen from two sides
lamp(2.47, YF[0]+.01, 7.75, 0, -1); 
# red lamp
B.post("ochre", 2.47, -1.78, TOP-.05, 10.2, .08, skip="btk"); B.block("beacon", (2.35, -1.90, 10.18), (2.59, -1.66, 10.64), "")
finish(B, L)
