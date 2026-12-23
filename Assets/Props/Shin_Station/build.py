# Shinbaya no. 11, the train station, after Maaz's picture: long hall with a curved roof, glass front with a clock, both short ends open so cars can drive through. Metres, front -Y, X along the street.
# Joins between the glowing pieces run inside the walls, the roof and the posts: the hall is open, so nothing may cross it.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_ShinTowers"))
from walls import *
HX, HY, H = 36.40, 13.44, 17.92                                        # half walls, top of the roof
RX, RY, EAVE, N = 36.46, 13.76, 13.20, 12                              # half roof, its lower edge, facets of the curve
IX, IY = 35.20, 12.94                                                  # inside faces of the walls
OW, OH = 8.50, 9.50                                                    # drive-through opening: half width, height
RAD = (RY**2+(H-EAVE)**2)/(2*(H-EAVE)); A0 = np.arcsin(RY/RAD); ys = [RAD*np.sin(-A0+2*A0*i/N) for i in range(N+1)]; zs = [H-RAD+np.sqrt(RAD**2-y*y) for y in ys]
top = lambda y: float(np.interp(y, ys, zs))                            # roof surface, facet by facet
CAV, CEIL = .28, .55                                                   # below the roof surface: the hidden joins, the ceiling
sheet(); rnd = random.Random(11); B, T, G, L, SH, A, C = (Faces() for _ in range(7))      # Body, Trim, Glass, Windows, Shops, Neon_A, Neon_B
maps("Shin_Station_Glass.png", np.ones((64, 64, 4))*np.array((.62, .56, .46, .16)), None, {"rough": .12})

class Pl:
    """flat plane: u along ex, v along ey, d in front of it"""
    def __init__(s, o, ex, ey): s.m, s.r, s.e = Vector(o), Vector(ex), Vector(ey); s.n = s.r.cross(s.e)
    def __call__(s, u, v, d=0): return s.m+s.r*u+s.e*v+s.n*d
front, right, back, left = Pl((0, -HY, 0), X, Z), Pl((HX, 0, 0), Y, Z), Pl((0, HY, 0), -X, Z), Pl((-HX, 0, 0), -Y, Z)
iback, ifront, iright, ileft = Pl((0, IY, 0), X, Z), Pl((0, -IY, 0), -X, Z), Pl((IX, 0, 0), -Y, Z), Pl((-IX, 0, 0), Y, Z)
def cut(P, k, t, above):
    o = []
    for p, q in zip(P, P[1:]+P[:1]):
        a, b = (p[k] >= t) == above, (q[k] >= t) == above
        if a: o.append(p)
        if a != b: f = (t-p[k])/(q[k]-p[k]); o.append(tuple(p[i]+f*(q[i]-p[i]) for i in (0, 1)))
    return [p for i, p in enumerate(o) if (Vector(p)-Vector(o[i-1])).length > 1e-5]
def tiles(F, w, P, d=0, name="roof", tw=8.76, th=8.40):
    """convex shape on a plane, cut along the pattern's grid, so the pattern keeps its real size"""
    us, vs = [p[0] for p in P], [p[1] for p in P]
    for i in range(int(np.floor(min(us)/tw+1e-6)), int(np.ceil(max(us)/tw-1e-6))):
        for j in range(int(np.floor(min(vs)/th+1e-6)), int(np.ceil(max(vs)/th-1e-6))):
            q = P
            for k, t, a in ((0, i*tw, True), (0, (i+1)*tw, False), (1, j*th, True), (1, (j+1)*th, False)): q = cut(q, k, t, a) if len(q) > 2 else q
            if len(q) > 2: F.add([w(*p, d) for p in q], [cell(name, p[0]/tw-i, p[1]/th-j) for p in q], w.n)
rect = lambda a, b, c, d: [(a, c), (b, c), (b, d), (a, d)]
def bar(F, w, u0, u1, z0, z1, d0, d1, name="dark", skip=""): box(F, w, u0, u1, z0, z1, d0, d1, name, skip); q = [w(u0, z0, d0), w(u1, z0, d0), w(u1, z1, d0), w(u0, z1, d0)]; F.add(q, [cell(name, a*.5, b*.5) for a, b in Q4], -w.n)      # box closed at the back as well
def lit(F, w, u0, u1, z0, z1, d, *via): q = [w(u0, z0, d), w(u1, z0, d), w(u1, z1, d), w(u0, z1, d)]; F.add(q, Q4, w.n); F.wire(q[0], *via)      # glowing pane, joined to `via` inside the wall

# ---- roof, ceiling, ribs
for i in range(N):
    (y0, z0), (y1, z1) = (ys[i], zs[i]), (ys[i+1], zs[i+1]); n = Vector((0, z0-z1, y1-y0))
    for j in range(9):
        x0, x1 = -RX+j*2*RX/9, -RX+(j+1)*2*RX/9
        B.add([(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)], [cell("louvre", (i % 4+a)/4, b) for b, a in Q4], n)
    c0, c1 = max(y0, -IY), min(y1, IY); e0, e1 = top(c0)-CEIL, top(c1)-CEIL
    for j in range(8): x0, x1 = -IX+j*IX/4, -IX+(j+1)*IX/4; B.add([(x0, c0, e0), (x1, c0, e0), (x1, c1, e1), (x0, c1, e1)], [cell("stone", a, (i % 4+b)/4) for a, b in Q4], -n)
    for s in (1, -1):
        B.add([(s*RX, y0, z0-.45), (s*RX, y1, z1-.45), (s*RX, y1, z1), (s*RX, y0, z0)], [cell("dark", a*.3, b*.3) for a, b in Q4], X*s)
        B.add([(s*RX, y0, z0-.45), (s*RX, y1, z1-.45), (s*(HX-.1), y1, z1-.45), (s*(HX-.1), y0, z0-.45)], [cell("dark", a*.3, b*.1) for a, b in Q4], -Z)
        A.add([(s*(RX+.06), y0, z0-.36), (s*(RX+.06), y1, z1-.36), (s*(RX+.06), y1, z1-.08), (s*(RX+.06), y0, z0-.08)], Q4, X*s); A.add([(s*RX, y0, z0-.36), (s*RX, y1, z1-.36), (s*(RX+.06), y1, z1-.36), (s*(RX+.06), y0, z0-.36)], Q4, -Z); A.add([(s*RX, y0, z0-.08), (s*RX, y1, z1-.08), (s*(RX+.06), y1, z1-.08), (s*(RX+.06), y0, z0-.08)], Q4, Z)
    for k in range(13):                                                # ribs under the ceiling, one at every heavy post
        x = -33+k*5.5; lo = lambda y: top(y)-CEIL-.50
        T.add([(x-.18, c0, lo(c0)), (x+.18, c0, lo(c0)), (x+.18, c1, lo(c1)), (x-.18, c1, lo(c1))], [cell("stone", b*.5, a*.1) for a, b in Q4], -Z)
        for s in (1, -1): T.add([(x+s*.18, c0, lo(c0)), (x+s*.18, c1, lo(c1)), (x+s*.18, c1, lo(c1)+.5), (x+s*.18, c0, lo(c0)+.5)], [cell("stone", a*.5, b*.1) for a, b in Q4], X*s)
for w in (front, back):
    box(B, w, -RX, RX, EAVE-.45, EAVE, -.1, RY-HY, "dark", "t"); box(A, w, -RX-.06, RX+.06, EAVE-.36, EAVE-.08, RY-HY, RY-HY+.08)
for k in range(13):
    for w in (iback, ifront): x = -33+k*5.5; box(T, w, x-.24, x+.24, .05, top(IY)-CEIL-.05, -.02, .34, "stone", "bt")

# ---- floor, sloped at the openings
fl = Pl((0, 0, .05), X, Y); tiles(B, fl, rect(-IX, IX, -IY, IY), 0, "stone")
for s in (1, -1):
    a, b = sorted((s*IX, s*(HX-.2))); tiles(B, fl, rect(a, b, -OW, OW), 0, "stone"); B.add([(s*(HX-.2), -OW, .05), (s*(HX-.2), OW, .05), (s*HX, OW, 0), (s*HX, -OW, 0)], [cell("stone", a, b*.05) for a, b in Q4], Z)
tiles(B, fl, rect(-15, 15, -HY+.2, -IY), 0, "stone"); B.add([(-15, -HY+.2, .05), (15, -HY+.2, .05), (15, -HY, 0), (-15, -HY, 0)], [cell("stone", a, b*.05) for a, b in Q4], Z)

# ---- short ends: wall round the opening, pale frame, pink line, striped guards, windows under the roof
def stripes(w, a, b, inner):
    """dark guard on the plane w between u = a and b with slanting glowing stripes; inner: a point inside the wall"""
    box(B, w, a, b, .06, 3.80, -.02, .05); m, z = (a+b)/2, .10; v = [w(m, .5, .02), w(m, 3.5, .02)]; SH.wire(*v); SH.wire(v[0], inner)
    while z < 3.7:
        P = [(a+.03, z), (b-.03, z+.62), (b-.03, z+.94), (a+.03, z+.32)]; P = cut(P, 1, 3.74, False); z += .62
        if len(P) > 2: SH.add([w(*p, .08) for p in P], [(0, 0)]*len(P), w.n); SH.wire(w(*P[0], .08), w(m, min(max(P[0][1], .5), 3.5), .02))
cuts = sorted({y for y in ys if abs(y) < IY} | {-OW, OW})
for w, iw, s in ((right, iright, 1), (left, ileft, -1)):
    for F, pl, e, d, tp, nm in ((B, w, HY-.08, -.08, .40, "roof"), (B, iw, IY, 0, CEIL-.02, "stone")):
        c = [-e]+cuts+[e]
        for a, b in zip(c, c[1:]): z = OH if abs(a+b)/2 < OW else 0.05; tiles(F, pl, [(a, z), (b, z), (b, top(b)-tp), (a, top(a)-tp)], d, nm)
    for q in (1, -1):
        a, b = sorted((q*OW, q*(OW+.9))); box(B, w, a, b, 0, OH+.9, -.1, 0, "stone", "b"); a, b = sorted((q*(OW+.9), q*HY)); box(B, w, a, b, 0, .9, -.1, 0, "stone", "b")
        jamb = Pl((0, q*OW, 0), X*q, Z); a, b = sorted((s*q*IX, s*q*HX)); tiles(B, jamb, rect(a, b, 0, OH), 0, "stone")
        hid = Vector((s*35.8, q*9.0, .8)); a, b = sorted((q*OW, q*(OW+.9))); stripes(w, a, b, hid); a, b = sorted((s*q*(HX-.95), s*q*(HX-.02))); stripes(jamb, a, b, hid)
        SH.wire(hid, (s*35.8, q*9.0, 12)); a, b = sorted((q*8.84, q*9.08)); box(C, w, a, b, 3.95, OH+.32, 0, .10)
    box(B, w, -OW, OW, OH, OH+.9, -.1, 0, "stone", "b"); B.add([(s*IX, -OW, OH), (s*IX, OW, OH), (s*HX, OW, OH), (s*HX, -OW, OH)], [cell("stone", a, b*.15) for a, b in Q4], -Z)
    box(C, w, -9.08, 9.08, OH+.32, OH+.56, 0, .10); SH.wire((s*35.8, -9, 12), (s*35.8, 9, 12), (s*35.8, 13.15, 12), (s*35.8, 13.15, 4.6))
    C.wire(w(-9.08, OH+.32, 0), (s*35.8, -s*9, OH+.6), (s*35.8, 0, OH+.6), (s*35.8, 0, top(0)-CAV))
    for pl, d in ((w, .0), (iw, .06)):
        box(B, pl, -7.2, 7.2, 11.5, 14.3, -.09, d)
        for i in range(8):
            u = -7.2+i*1.8; on = rnd.random() < .5
            if on: lit(L, pl, u+.09, u+1.71, 11.6, 14.2, d+.04, (s*35.8, 0, 12.6))
            else: quad(B, pl, u+.09, u+1.71, 11.6, 14.2, d+.008, "glass", (i/12+.004, .06, (i+1)/12-.004, .19))
    L.wire((s*35.8, 0, 12.6), (s*35.8, 0, top(0)-CAV))
C.wire((-35.8, 0, top(0)-CAV), (35.8, 0, top(0)-CAV))

# ---- front: stone foot, dark corners, glass between posts, set-back doors under a flat roof
w = front
for s in (1, -1):
    a, b = sorted((s*15, s*HX)); box(B, w, a, b, 0, .9, -.5, 0, "stone", "b"); a, b = sorted((s*15, s*IX)); tiles(B, ifront, rect(-b, -a, .05, .9), 0, "stone")
    a, b = sorted((s*33, s*(HX-.08))); tiles(B, w, rect(a, b, .9, 12), -.08); a, b = sorted((s*33, s*IX)); tiles(B, ifront, rect(-b, -a, .9, 12), 0, "stone")
    p = Pl((s*33, 0, 0), Y*-s, Z); a, b = sorted((s*(HY-.08), s*IY)); tiles(B, p, rect(a, b, .9, 12), 0, "stone")
    a, b = sorted((s*15, s*15.4)); bar(B, w, a, b, 0, 5.2, -1.62, 0, "stone", "bt")
    G.add([w(u, z, -.25) for u, z in rect(*sorted((s*15, s*33)), .9, 12)], Q4, w.n); a, b = sorted((s*15, s*33)); bar(T, w, a, b, 3.84, 3.96, -.33, -.15, skip="lr")
tiles(B, w, rect(-HX+.08, HX-.08, 12, EAVE-.45), -.08); tiles(B, ifront, rect(-IX, IX, 12, top(IY)-CEIL+.02), 0, "stone"); B.add([w(-33, 12, -.08), w(33, 12, -.08), w(33, 12, -.5), w(-33, 12, -.5)], [cell("stone", a, b*.1) for a, b in Q4], -Z)
G.add([w(u, z, -.25) for u, z in rect(-15, 15, 5.7, 12)], Q4, w.n)
for z in (6.9, 9.5): bar(T, w, -33, 33, z-.06, z+.06, -.33, -.15, skip="lr")
low = lambda u: .9 if abs(u) > 15.4 else 5.7
for k in range(37):
    u = -33+k*11/6
    if k % 3 == 0: bar(T, w, u-.18, u+.18, low(u), 12, -.52, .02, skip="bt")
    else: bar(T, w, u-.05, u+.05, low(u), 12, -.33, -.15, skip="bt")
bar(T, w, -15.6, 15.6, 5.2, 5.75, -1.62, 1.18, "dark")                 # flat roof over the doors: above 5 m it may reach 1.20 m forward
OPEN = (3, 8, 9, 14); P = 30/18                                        # doorways without glass: wide enough for a player, too narrow for a car
for i in range(19): u = -15+i*P; bar(T, w, u-.06, u+.06, .05, 5.2, -1.58, -1.42, skip="bt")
bar(T, w, -15, 15, 2.9, 3.04, -1.58, -1.42, skip="lr"); 
for a, b in zip((0, 3, 4, 8, 10, 14, 15), (3, 4, 8, 10, 14, 15, 18)): G.add([w(u, z, -1.5) for u, z in rect(-15+a*P, -15+b*P, 2.97, 5.2)], Q4, w.n)
for a, b in ((0, 3), (4, 8), (10, 14), (15, 18)): G.add([w(u, z, -1.5) for u, z in rect(-15+a*P, -15+b*P, .05, 2.97)], Q4, w.n)
G.wire(w(-15, 5.2, -1.5), w(-15, 5.7, -.25)); G.wire(w(15, 5.2, -1.5), w(15, 5.7, -.25))
for i in range(8): x = -13.1+i*3.743; L.add([(x-.25, -HY-.25, 5.17), (x+.25, -HY-.25, 5.17), (x+.25, -HY-.75, 5.17), (x-.25, -HY-.75, 5.17)], Q4, -Z); L.wire((x-.25, -HY-.25, 5.17), (x, -HY+.2, 5.45))      # small lamps under it
L.wire((-13.1, -HY+.2, 5.45), (13.1, -HY+.2, 5.45)); L.wire((0, -HY+.2, 5.45), (0, -HY+.2, 12.9), (0, -13.15, top(13.15)-CAV))
# clock on the middle post: lit face, dark rim, twelve strokes, two hands, no numbers
cz, ci = 9.1, lambda r, k, d, n=24: w(r*sin(2*pi*k/n), cz+r*cos(2*pi*k/n), d)
for r, d, nn in ((2.25, .14, 1), (2.25, -.53, -1)): T.add([ci(r, k, d) for k in range(24)], [cell("dark", .5+.4*cos(k), .5+.4*sin(k)) for k in range(24)], w.n*nn)
for k in range(24): m = 2*pi*(k+.5)/24; T.add([ci(2.25, k, -.53), ci(2.25, k+1, -.53), ci(2.25, k+1, .14), ci(2.25, k, .14)], [cell("dark", a*.1, b*.1) for a, b in Q4], w.r*sin(m)+Z*cos(m))
L.add([ci(1.98, k, .19) for k in range(24)], [(0, 0)]*24, w.n); L.wire(ci(1.98, 0, .19), (0, -HY+.2, 10.5))
def stroke(an, r0, r1, t, d):
    e, f = w.r*sin(an)+Z*cos(an), w.r*cos(an)-Z*sin(an); o = w(0, cz); q = [o+e*r+f*k for r, k in ((r0, -t), (r1, -t), (r1, t), (r0, t))]; T.add([p+w.n*d for p in q], [cell("dark", a*.2, b*.1) for a, b in Q4], w.n)
    for a, b in zip(q, q[1:]+q[:1]): T.add([a+w.n*.13, b+w.n*.13, b+w.n*d, a+w.n*d], [cell("dark", i*.2, j*.1) for i, j in Q4], (a+b)/2-(q[0]+q[2])/2)
for k in range(12): stroke(k*pi/6, 1.50, 1.82, .075 if k % 3 == 0 else .04, .22)
stroke(radians(305), -.25, 1.0, .09, .24); stroke(radians(60), -.3, 1.55, .06, .26)

# ---- back: stone foot, dark panels, four high window rows, doors
w = back; box(B, w, -HX, HX, 0, .9, -.1, 0, "stone", "b"); tiles(B, w, rect(-HX+.08, HX-.08, .9, EAVE-.45), -.08); tiles(B, iback, rect(-IX, IX, .05, top(IY)-CEIL+.02), 0, "stone")
L.wire((0, 13.15, top(13.15)-CAV), (0, 13.15, 10.8)); L.wire((-30, 13.15, 10.8), (30, 13.15, 10.8))
for g in range(4):
    u0 = -28.6+g*14.9
    for pl, d in ((w, 0), (iback, .06)):
        box(B, pl, u0, u0+12.5, 9.7, 11.8, -.09, d); on = set(rnd.sample(range(5), 3))
        for i in range(5):
            a, b = u0+.1+i*2.46, u0+2.36+i*2.46
            if i in on: lit(L, pl, a+.05, b-.05, 9.85, 11.65, d+.04, ((a+b)/2*(-1 if pl is w else 1), 13.15, 10.8))
            else: quad(B, pl, a+.05, b-.05, 9.85, 11.65, d+.008, "glass", (i/6+.004, .06, (i+1)/6-.004, .19))
for u in range(-28, 29, 8): box(B, w, u-.25, u+.25, .9, EAVE-.45, -.09, .02, "metal", "bt")
for a, b, z0, z1, nm in ((-14.9, -11.9, .06, 3.3, "door"), (-22.8, -21.4, .06, 2.5, "door"), (17.2, 18.6, .06, 2.5, "door"), (5.6, 10.4, .06, 3.9, "shutter"), (-6.6, -4.4, 1.5, 2.9, "vent"), (21.4, 23.0, 1.5, 2.9, "vent")): box(B, w, a, b, z0, z1, -.09, .06, "dark", "", front=nm)
for w in (front, back):                                                # rain pipes at the corners
    for s in (1, -1): box(B, w, s*35.5-.09, s*35.5+.09, .06, EAVE-.45, -.09, .12, "metal", "t")

# ---- inside, along the back wall: shops, ticket gates before the way to the trains, ticket machines. The lane between the openings stays empty.
w = iback; SH.wire((-35.8, 13.15, 4.6), (35.8, 13.15, 4.6)); mid = lambda u: (u, 13.15, 4.6)
box(B, w, -5.4, 5.4, .05, 4.7, -.01, .20, "dark", "b")
for a, b in ((-5.1, -2.8), (-2.6, -.3), (.3, 2.6), (2.8, 5.1)): lit(SH, w, a, b, .25, 3.9, .24, mid((a+b)/2))      # everything stands between the posts
for i in range(7): u = -5.1+i*1.7; bar(B, w, u-.16, u+.16, .05, 1.10, 1.5, 3.1, "metal", "b"); bar(B, w, u-.10, u+.10, 1.09, 1.35, 2.7, 3.0, "dark", "b")
for u0 in (-21.7, -16.2, 11.3, 16.8):
    box(B, w, u0, u0+4.9, .05, 3.2, -.01, .20, "dark", "b"); box(B, w, u0-.02, u0+4.92, 3.2, 4.1, -.01, .55, "metal")
    for i in range(3):
        a, b = u0+.1+i*1.58, u0+1.62+i*1.58
        if i == 1: quad(B, w, a, b, .5, 3.0, .208, "inside", (0, 0, 1/3, 1))
        else: lit(SH, w, a+.03, b-.03, .5, 3.0, .24, mid(a+.8))
for m in (23.3, 24.75, 26.2, 28.8, 30.25, 31.7):
    for s in (-1, 1): u = s*m; box(B, w, u-.5, u+.5, .05, 2.0, -.01, .60, "metal", "b"); lit(SH, w, u-.35, u+.35, 1.15, 1.70, .64, mid(u))

# ---- ceiling lamps between the ribs, in four rows; skylight on top
arc = [-13.15]+[y for y in ys if abs(y) < 13.1]+[13.15]; L.wire(*[(0, y, top(y)-CAV) for y in arc]); L.wire((-35.8, 0, top(0)-CAV), (35.8, 0, top(0)-CAV))
for y in (-9, -3.4, 3.4, 9):
    zc = top(y)-CAV; L.wire((-31.55, y, zc), (31.55, y, zc)); L.wire((0, y, zc), (0, min(arc, key=lambda a: abs(a-y)), top(min(arc, key=lambda a: abs(a-y)))-CAV))
    for i in range(12):
        x = -30.25+i*5.5; a, b = y-.17, y+.17; L.add([(x-1.3, a, top(a)-CEIL-.06), (x+1.3, a, top(a)-CEIL-.06), (x+1.3, b, top(b)-CEIL-.06), (x-1.3, b, top(b)-CEIL-.06)], Q4, -Z); L.wire((x-1.3, a, top(a)-CEIL-.06), (x-1.3, y, zc))
sk = Pl((0, 0, 18.14), X, Y); lo = top(2.4)-.05
for a, b, n in (((-26, -2.4), (26, -2.4), -Y), ((26, -2.4), (26, 2.4), X), ((26, 2.4), (-26, 2.4), Y), ((-26, 2.4), (-26, -2.4), -X)): B.add([(*a, lo), (*b, lo), (*b, 18.14), (*a, 18.14)], [cell("dark", i, j*.2) for i, j in Q4], n)
B.add([sk(*p) for p in rect(-26, 26, -2.4, 2.4)], [cell("dark", *a) for a in Q4], Z); lamp = set(rnd.sample(range(16), 6))
for i in range(16):
    a, b = -26+i*3.25+.12, -26+(i+1)*3.25-.12
    if i in lamp: lit(L, sk, a, b, -2.2, 2.2, .04, (a, 0, top(0)-CAV))
    else: quad(B, sk, a, b, -2.2, 2.2, .008, "glass", ((i % 6)/6+.004, .06, (i % 6+1)/6-.004, .19))

check(B, T, G, L, SH, A, C, hx=HX, hy=HY, h=H)
v = np.array([p for F in (B, T, G, L, SH, A, C) for p in F.v]); lane = v[(np.abs(v[:, 1]) < OW-.10) & (v[:, 2] > .06) & (v[:, 2] < OH-.01)]; assert not len(lane), "something stands in the lane: %s" % lane[:3]
finish_(Body=B, Trim=T, Glass=G, Windows=L, Shops=SH, Neon_A=A, Neon_B=C)
bpy.data.objects["Trim"].data.set_sharp_from_angle(angle=radians(40))  # square posts stay square
