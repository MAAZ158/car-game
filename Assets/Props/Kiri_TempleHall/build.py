# Kiri_TempleHall: temple hall on a stone platform with a big curved tiled roof. V1 cream plaster and brown wood, wooden steps and a railed veranda; V2 red-brown hall
# with round pillars all round, wide stone stairs and planters. Platform 14.00 x 11.76 m, 11.0 m tall, front -Y; the roof stays inside the platform's outline.
# Body (box collider, Kirigaoka sheet), Windows (neon: lattice doors, windows, two hanging lanterns; joined by slivers hidden inside the hall). No name board text, no crest.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriLamps"))
import kit
from kit import *
from math import hypot
kirigaoka_sheet(); B, W, V1 = Faces(), Faces(), VARIANT == 1; rnd = seeded("stones")
def S(reg, a, b): return sheet_uv(reg, a, min(max(b, 0), 1)) if REGIONS[reg][4] else sheet_uv(reg, .5, .5)
kit.S = S; WOOD, DARK, STONE = "dark_planks", "flat_dark_wood", "concrete" if V1 else "white_plaster"; TIMBER = "flat_brown" if V1 else "flat_rust"; HUB = Vector((0, .5, 3.6))     # boards, shadowed wood, stone, posts and beams
V3 = lambda p: Vector((*p, 0)[:3])
def quad(p, q, z0, z1, reg, n, b0=0, b1=1, F=B):
    p, q = V3(p), V3(q); L = (q-p).length; o = (p.x+p.y) if REGIONS[reg][4] else 0; F.add([p+Z*z0, q+Z*z0, q+Z*z1, p+Z*z1], [S(reg, o, b0), S(reg, o+L, b0), S(reg, o+L, b1), S(reg, o, b1)], n)
def top(x0, x1, y0, y1, z, reg, n=Z, along="x"):
    B.add([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [S(reg, *q) for q in (((x0, 0), (x1, 0), (x1, 1), (x0, 1)) if along == "x" else ((y0, 0), (y0, 1), (y1, 1), (y1, 0)))], n)
def stones(p, q, z0, z1, rows, size, n):
    """a stone wall face: cut blocks of uneven length, 2 cm proud of dark joints"""
    p, q, n = V3(p), V3(q), Vector(n); L = (q-p).length; u = (q-p)/L; quad(p, q, z0, z1, "flat_dark_grey", n)
    for r in range(rows):
        a, h = 0, (z1-z0)/rows; first = True
        while a < L-.01:
            l = size*rnd.uniform(.75, 1.3)*(.6 if first and r % 2 else 1); first = False; e = L if L-a-l < size*.5 else a+l; g = .014; o, b = rnd.uniform(0, 4), rnd.uniform(.15, .5)
            B.add([p+u*x+Z*z+n*t for x, z, t in ((a+g, z0+r*h+g*(r > 0), .008), (e-g, z0+r*h+g*(r > 0), .008), (e-g, z0+(r+1)*h-g*(r < rows-1), .02), (a+g, z0+(r+1)*h-g*(r < rows-1), .02))], [S(STONE, o+x, y) for x, y in ((0, b), (e-a, b), (e-a, b+.45), (0, b+.45))], n); a = e

# ---- roof: hip-and-gable, hollow curve, corners sweeping up. d = metres in from the eave, e = metres from the corner along it
XE, YE, SC = 6.86, 5.74, 1.4
ZE, ZR, XG, LIFT = (5.25, 10.15, 4.7, .62) if V1 else (5.75, 10.0, 3.5, .8); HD = XE-XG; NX, NY = (30, 26)
def h(d): t = d/YE; return ZE+(ZR-ZE)*(.5*t+.5*t*t)
def zr(e, d): return h(d)+LIFT*max(0, 1-e/4.2)**2*max(0, 1-d/(HD+1.2))
NR = 3 if V1 else 2; D = [0, HD*.5, HD]+[HD+(YE-HD)*k/NR for k in range(1, NR+1)]; IN = .3          # IN: the gable wall sits this far inside the verge
cum = [0]
for a, b in zip(D, D[1:]): cum.append(cum[-1]+hypot(b-a, h(b)-h(a)))
BAND = min(range(1, len(D)-1), key=lambda i: abs(cum[i]-cum[-1]/2)); vt = lambda i, hi: (cum[i]-(cum[BAND] if (i > BAND or (i == BAND and not hi)) else 0))/(3.3*SC)     # two lengths of the roof strip up the slope
F = lambda s, x, d: Vector((x, s*(YE-d), zr(XE-abs(x), d))); G = lambda s, y, d: Vector((s*(XE-d), y, zr(YE-abs(y), d)))
def slope(P, lim, d0, d1, i, ks):
    """one row of roof between d0 and d1; the breakpoints ks (0..1 out to the edge) follow the hip line"""
    xs = [[k*lim(d) for k in ks] for d in (d0, d1)]; n = P(0, (d0+d1)/2+.01)-P(0, (d0+d1)/2); n = Vector((n.x and -n.x*0, 0, 1))
    for a, b in zip(range(len(ks)-1), range(1, len(ks))): B.add([P(xs[0][a], d0), P(xs[0][b], d0), P(xs[1][b], d1), P(xs[1][a], d1)], [S("roof", x/SC, t) for x, t in ((xs[0][a], vt(i, 0)), (xs[0][b], vt(i, 0)), (xs[1][b], vt(i+1, 1)), (xs[1][a], vt(i+1, 1)))], n)
KS = [-1, -.9, -.78, -.6, 0, .6, .78, .9, 1]
def roll(P, x, ds, c):
    """a round tile roll up the slope, sharing the roof's own curve"""
    r, t = .092, .085; R = []
    for d in ds:
        q = P(x, d); u = (P(x, d+.02)-P(x, d-.02)).normalized(); n = u.cross(c); n = n if n.z > 0 else -n; R.append([q-c*r-n*.02, q-c*r*.5+n*t, q+c*r*.5+n*t, q+c*r-n*.02])
    for i, (a, b) in enumerate(zip(R, R[1:])):
        j = min(range(len(D)), key=lambda k: abs(D[k]-ds[i])); t0 = vt(j, 0); t1 = min(1, t0+(P(x, ds[i+1])-P(x, ds[i])).length/(3.3*SC))
        for k in range(3): B.add([a[k], a[k+1], b[k+1], b[k]], [S("roof", x/SC, t) for t in (t0, t0, t1, t1)], [-c+Z*.6, Z, c+Z*.6][k])
    B.add(R[0], [S("tile_ends", x/SC, .5)]*4, R[0][0]-R[1][0])
for s in (-1, 1):
    for i, (d0, d1) in enumerate(zip(D, D[1:])):
        slope(lambda x, d: F(s, x, d), lambda d: max(XE-d, XG), d0, d1, i, KS)
        if i < 2: slope(lambda y, d: G(s, y, d), lambda d: YE-d, d0, d1, i, KS)
    p = [G(s, k*(YE-HD), HD) for k in KS]+[G(s, k*(YE-HD-IN), HD+IN) for k in KS[::-1]]; B.add([p[0], p[8], p[9], p[17]], [S("roof", q.y/SC, .5) for q in (p[0], p[8], p[9], p[17])], Z)      # the skirt runs on under the verge
    for k in range(-NX//2, NX//2+1):
        x = k*4/14*SC; lim = YE if abs(x) <= XG-.1 else XE-abs(x)
        if lim > .5: roll(lambda x, d: F(s, x, d), x, [d for d in D if d < lim-.15]+[lim], X)
    for k in range(-NY//2, NY//2+1):
        y = k*4/14*SC; lim = min(HD, YE-abs(y))
        if lim > .5: roll(lambda y, d: G(s, y, d), y, [d for d in D[:3] if d < lim-.2]+[lim], Y)
    # eave: tile ends, a wooden board under them, then the boarded underside with rafters
    WX, WF, WB, ZS = (5.3, -3.3, 3.7, 5.5) if V1 else (5.25, -3.95, 3.95, 5.75); wy = WB if s > 0 else -WF
    for P, lim, wl, n, inner in ((lambda x, d: F(s, x, d), XE, WX, Y*s, lambda k: Vector((k*WX, s*wy, ZS))), (lambda y, d: G(s, y, d), YE, None, X*s, lambda k: Vector((s*WX, (WF+WB)/2+k*(WB-WF)/2, ZS)))):
        for a, b in zip(KS, KS[1:]):
            p, q = P(a*lim, 0), P(b*lim, 0); u = [S("tile_ends", a*lim/SC, 0), S("tile_ends", b*lim/SC, 0), S("tile_ends", b*lim/SC, 1), S("tile_ends", a*lim/SC, 1)]; B.add([p-Z*.17, q-Z*.17, q, p], u, n)
            i0, i1 = p-n*.1*1, q-n*.1; B.add([p-Z*.17, q-Z*.17, i1-Z*.17, i0-Z*.17], [S(DARK, 0, 0)]*4, -Z); B.add([i0-Z*.33, i1-Z*.33, i1-Z*.17, i0-Z*.17], [S(WOOD, x, y) for x, y in ((a*lim, .3), (b*lim, .3), (b*lim, .6), (a*lim, .6))], n)
            B.add([i0-Z*.33, i1-Z*.33, inner(b), inner(a)], [S(WOOD, x, y) for x, y in ((a*lim, .2), (b*lim, .2), (b*lim, .9), (a*lim, .9))], -Z)
        m = (21 if n.y else 16) if V1 else (18 if n.y else 14)
        for k in range(1, m):
            f = 2*k/m-1; o = P(f*lim, 0)-n*.12-Z*.40; i = inner(f)-Z*.05; r = i-o; w = n.cross(Z)*.05
            B.add([o-w, o+w, i+w, i-w], [S(DARK, 0, 0)]*4, -Z)
            for t in (-1, 1): B.add([o+w*t, i+w*t, i+w*t+Z*.1, o+w*t+Z*.1], [S(DARK, 0, 0)]*4, w*t)
            B.add([o-w, o+w, o+w+Z*.1, o-w+Z*.1], [S("flat_beige", 0, 0)]*4, n)
    # gable: dark lattice wall, heavy boards along its edges, a hanging ornament
    x = s*(XG-IN); g = [(-(YE-d), h(d)) for d in D[2:]]; g = g+[(-y, z) for y, z in g[-2::-1]]
    for (y0, z0), (y1, z1) in zip(g, g[1:]): B.add([(x, y0, h(HD)-.02), (x, y1, h(HD)-.02), (x, y1, z1), (x, y0, z0)], [S("lattice", y, (z-h(HD))/(ZR-h(HD))) for y, z in ((y0, h(HD)), (y1, h(HD)), (y1, z1), (y0, z0))], X*s)
    for (y0, z0), (y1, z1) in zip(g, g[1:]):
        xo = s*(XG+.03); A = [Vector((xo, y0, z0+.03)), Vector((xo, y1, z1+.03))]; dn = Z*.42
        B.add([A[0]-dn, A[1]-dn, A[1], A[0]], [S(WOOD, y, b) for y, b in ((y0, .2), (y1, .2), (y1, .7), (y0, .7))], X*s); B.add([A[0]-dn, A[1]-dn, A[1]-dn-X*s*.33, A[0]-dn-X*s*.33], [S(DARK, 0, 0)]*4, -Z)
        B.add([A[0]-Z*.02, A[1]-Z*.02, A[1]+Z*.17-X*s*.02, A[0]+Z*.17-X*s*.02], [S("tile_ends", y/SC, b) for y, b in ((y0, 0), (y1, 0), (y1, 1), (y0, 1))], X*s)      # tile ends over the boards
    B.beam((s*(XG+.05), 0, ZR-1.15), (s*(XG+.05), 0, ZR-.35), (.42, .06), strip=DARK, up=X)
    # ridges: hips down to the corners, verges up the gable, each a rounded bar with an end tile
    def ridge(pts, w, t, end=True):
        R = []
        for i, p in enumerate(pts):
            u = (pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]).normalized(); c = u.cross(Z).normalized(); n = c.cross(u); R.append([p-c*w-n*.05, p-c*w+n*t*.6, p-c*w*.5+n*t, p+c*w*.5+n*t, p+c*w+n*t*.6, p+c*w-n*.05])
        for a, b in zip(R, R[1:]):
            m = (a[2]+a[3])/2-(a[0]+a[5])/2
            for k in range(5): B.add([a[k], a[k+1], b[k+1], b[k]], [S("roof", .02+x, y) for x, y in ((0, .1), (.05, .1), (.05, .6), (0, .6))], (a[k]+a[k+1])/2-(a[0]+a[5])/2-m*.3)
        for q, r in ((R[0], R[1]), (R[-1], R[-2])): B.add(q, [S("flat_dark_grey", 0, 0)]*6, q[0]-r[0])
        if end:
            o, u = pts[0], (pts[0]-pts[1]).normalized(); u.z = 0; u.normalize(); c = u.cross(Z); ct = o+Z*(t*.75)+u*.02      # round end tile standing a little above
            B.add([ct+c*(w*1.5*cos(a))+Z*(w*1.5*sin(a)) for a in (2*pi*k/8 for k in range(8))], [S("tile_ends", 4/28+cos(a)*.1, .5+.45*sin(a)) for a in (2*pi*k/8 for k in range(8))], u)
            for k in range(8): a, b = 2*pi*k/8, 2*pi*(k+1)/8; q = lambda a, d: ct-u*d+c*(w*1.5*cos(a))+Z*(w*1.5*sin(a)); B.add([q(a, 0), q(b, 0), q(b, .1), q(a, .1)], [S("flat_dark_grey", 0, 0)]*4, q(a, 0)+q(b, 0)-ct*2)
    for t in (-1, 1):
        ridge([Vector((t*(XE-d), s*(YE-d), zr(d, d)+.03)) for d in (.16, HD*.33, HD*.66, HD+.15)], .13, .24); ridge([Vector((t*(XG-.16), s*(YE-d), h(d)+.04)) for d in (HD-.35, *D[3:-1], YE-.1)], .12, .24)
up = .0 if V1 else .22                                                   # main ridge: tall, its ends lifted, with standing end tiles
xs = [-XG-.02, -XG*.55, 0, XG*.55, XG+.02]; zt = lambda x: ZR+.48+up*(abs(x)/XG)**2
for a, b in zip(xs, xs[1:]):
    for s in (-1, 1):
        for (w0, z0), (w1, z1) in zip(((.24, -.12), (.20, .22), (.20, .30)), ((.20, .22), (.26, .30), (.12, 0))):
            p = lambda x, w, z, last: Vector((x, s*w, zt(x) if last else ZR+z+(up*(abs(x)/XG)**2 if z > 0 else 0))); l = (z0, z1) == (.30, 0)
            q0, q1 = (.26 if l else w0), w1; B.add([p(a, q0, z0, 0), p(b, q0, z0, 0), p(b, q1, z1, l), p(a, q1, z1, l)], [S("tile_ends", x/SC, y) for x, y in ((a, 0), (b, 0), (b, 1), (a, 1))] if z0 < 0 else [S("flat_dark_grey", 0, 0)]*4, Y*s+Z*(.8 if l else 0))
    B.add([(a, -.12, zt(a)), (b, -.12, zt(b)), (b, .12, zt(b)), (a, .12, zt(a))], [S("flat_dark_grey", 0, 0)]*4, Z)
for s in (-1, 1):
    x = s*(XG+.02); B.beam((x-s*.12, 0, ZR-.25), (x-s*.12, 0, 10.74), (.24, .62), (.24, .5), strip="flat_dark_grey"); B.beam((x-s*.12, 0, 10.74), (x-s*.12, 0, 11.0), (.2, .34), (.12, .16), strip="flat_dark_grey", caps="1")
    B.add([(x+s*.006, .2*cos(a), 10.45+.2*sin(a)) for a in (2*pi*k/10 for k in range(10))], [S("tile_ends", 4/28+cos(a)*.13, .5+.45*sin(a)) for a in (2*pi*k/10 for k in range(10))], X*s)

# ---- walls
def lattice(P, ex, n, a0, a1, z0, z1, nv, nh, dep=.09, w=.032):
    """glowing panel set back in a wooden frame, with bars in front"""
    p = lambda a, z, d=0: P+ex*a+Z*z-n*d; W.add([p(a0, z0, dep), p(a1, z0, dep), p(a1, z1, dep), p(a0, z1, dep)], [(0, 0)]*4, n); W.wire(p(a0, z1, dep), HUB)
    for (a, z), (b, y), m in (((a0, z0), (a1, z0), Z), ((a0, z1), (a1, z1), -Z), ((a0, z0), (a0, z1), ex), ((a1, z0), (a1, z1), -ex)): B.add([p(a, z), p(b, y), p(b, y, dep), p(a, z, dep)], [S(DARK, 0, 0)]*4, m)
    for k in range(1, nv): a = a0+(a1-a0)*k/nv; e = w*(1.7 if nv % 2 == 0 and k == nv//2 else 1)/2; B.add([p(a-e, z0, dep-.03), p(a+e, z0, dep-.03), p(a+e, z1, dep-.03), p(a-e, z1, dep-.03)], [S(DARK, 0, 0)]*4, n)
    for k in range(1, nh): z = z0+(z1-z0)*k/nh; B.add([p(a0, z-w/2, dep-.036), p(a1, z-w/2, dep-.036), p(a1, z+w/2, dep-.036), p(a0, z+w/2, dep-.036)], [S(DARK, 0, 0)]*4, n)
def wall(P, ex, posts, bays, z0, zh, rail, PL, post=.24, skip=False):
    """posts at the distances `posts` along ex; bays: what stands between them. zh: the beam's height, rail: top of the boards"""
    P = Vector(P); n = ex.cross(Z); q = lambda a: P+ex*a
    for a0, a1, k in zip(posts, posts[1:], bays):
        L = a1-a0; m = .16; g = lambda z0, z1, reg, b0=0, b1=1: quad(q(a0), q(a1), z0, z1, reg, n, b0, b1)
        if k in "pwl": g(z0, rail, WOOD)
        if k == "p": g(rail, zh, PL)
        if k == "w":                                                   # small shoji window in a plaster wall
            c = (a0+a1)/2; x0, x1, t0, t1 = c-.45, c+.45, rail+.1, zh-.3; g(rail, t0, PL, 0, .1); g(t1, zh, PL, .85, 1)
            for a, b in ((a0, x0), (x1, a1)): quad(q(a), q(b), t0, t1, PL, n, .1, .85)
            lattice(P, ex, n, x0, x1, t0, t1, 3, 5); [B.beam(q(a)+Z*z+n*.03, q(b)+Z*y+n*.03, (.07, .07), strip=DARK, up=n, caps="") for (a, z), (b, y) in (((x0-.04, t0), (x1+.04, t0)), ((x0-.04, t1), (x1+.04, t1)), ((x0, t0), (x0, t1)), ((x1, t0), (x1, t1)))]
        if k == "l": lattice(P, ex, n, a0+m, a1-m, rail, zh, *((6, 5) if V1 or n.y < 0 else (4, 4)))
        if k == "d":                                                   # sliding doors: boards below, lattice above
            g(z0, z0+.75, WOOD); lattice(P, ex, n, a0+m, a1-m, z0+.75, zh, 10, 6); B.beam(q((a0+a1)/2)+Z*z0+n*.0, q((a0+a1)/2)+Z*zh, (.12, .1), strip=DARK, caps="")
    L = posts[-1]-posts[0]
    for z, t, e in ((zh+.09, .18, .07), (rail, .1, .05), (z0+.07, .14, .06)):   # beam, rail and sill run through
        if z == rail and "d" in bays:
            i = bays.index("d"); segs = [(posts[0], posts[i]), (posts[i+1], posts[-1])]
        else: segs = [(posts[0], posts[-1])]
        for a, b in segs: B.beam(q(a)+Z*z, q(b)+Z*z, (e*2, t), strip=TIMBER, caps="")
    if not skip:
        for a in posts: B.beam(q(a)+Z*(z0-.12), q(a)+Z*(5.5), (post, post), strip=TIMBER, caps="", up=n)
def lantern(x, y, zt, zb):
    """hanging lantern: glowing box in a dark frame"""
    B.beam((x, y, zb+.42), (x, y, zt), (.03, .03), strip="flat_black", caps=""); B.beam((x, y, zb+.40), (x, y, zb+.52), (.36, .36), (.08, .08), strip="flat_dark_grey"); B.beam((x, y, zb-.04), (x, y, zb), (.28, .28), strip="flat_dark_grey")
    for a, n in ((-1, -X), (1, X)): W.add([(x+a*.11, y-.11, zb), (x+a*.11, y+.11, zb), (x+a*.11, y+.11, zb+.41), (x+a*.11, y-.11, zb+.41)], [(0, 0)]*4, n); W.add([(x-.11, y+a*.11, zb), (x+.11, y+a*.11, zb), (x+.11, y+a*.11, zb+.41), (x-.11, y+a*.11, zb+.41)], [(0, 0)]*4, Y*a)
    for a in (-1, 1):
        for b in (-1, 1): B.beam((x+a*.115, y+b*.115, zb-.01), (x+a*.115, y+b*.115, zb+.41), (.03, .03), strip="flat_dark_grey", caps="")
    W.wire((x-.11, y-.11, zb+.41), (x, y, zb+.45), (x, y, zt+.25), HUB+Z*2.6, HUB)
def offering(x, y, z):
    """offering box with a slatted top, and a thick bell rope hanging in front of the doors"""
    B.beam((x, y, z), (x, y, z+.62), (1.3, .6), strip="light_planks", caps=""); B.beam((x, y, z+.62), (x, y, z+.68), (1.4, .7), strip=TIMBER); 
    for k in range(5): yy = y-.22+.11*k; B.add([(x-.58, yy-.025, z+.684), (x+.58, yy-.025, z+.684), (x+.58, yy+.025, z+.684), (x-.58, yy+.025, z+.684)], [S("flat_black", 0, 0)]*4, Z)
def bell(x, y, zt, zb):
    B.rev([(.05, zb+.3), (.065, (zt+zb)/2), (.05, zt)], 6, c=(x, y), strip="flat_beige"); B.rev([(.10, zb), (.045, zb+.32)], 6, c=(x, y), strip="flat_red", cap0=True); B.rev([(.06, zt-.36), (.15, zt-.3), (.16, zt-.18), (.05, zt-.06)], 8, c=(x, y), strip="flat_brass", cap0=True)

if V1:
    Fz, PL, C = 1.5, "white_plaster", 1.7                                # floor, plaster, half width of the gap in the platform for the steps
    X0, Y0, Y1, ys = 7.0, -5.88, 5.88, -4.55
    for z0, z1, i in ((0, .52, 0), (.52, .98, .22)):                       # two steps of rough stone all round
        a, b = X0-.02-i, Y1-.02-i; r = 1
        stones((-a, -b), (-C, -b), z0, z1, r, .95, -Y); stones((C, -b), (a, -b), z0, z1, r, .95, -Y); stones((a, -b), (a, b), z0, z1, r, .95, X); stones((a, b), (-a, b), z0, z1, r, .95, Y); stones((-a, b), (-a, -b), z0, z1, r, .95, -X)
        w = .24 if not i else 1.7
        for s in (-1, 1): top(*sorted((s*(a+.02), s*(a-w))), -b-.02, b+.02, z1, STONE, along="y"); top(*sorted((s*C, s*(a-w))), -b-.02, -b+w+.2, z1, STONE)
        top(-a, a, b-w, b+.02, z1, STONE)
        for s in (-1, 1): quad((s*C, -b, 0), (s*C, ys, 0), z0, z1, STONE, -X*s)
    stones((-C, ys), (C, ys), 0, .98, 2, .8, -Y); 
    WL = Vector((-5.3, -3.3, 0)); px = [0, 2.2, 3.9, 6.7, 8.4, 10.6]; wall(WL, X, px, "lldlp", Fz, 4.1, 2.45, PL)
    for i, k in enumerate("ptttp"):                                      # panels over the beam: plaster at the ends, carved lattice between
        quad(WL+X*px[i], WL+X*px[i+1], 4.28, 4.72, PL if k == "p" else "lattice", -Y, *((0, 1) if k == "p" else (.05, .48)))
    quad(WL, WL+X*10.6, 4.86, 5.5, PL, -Y); B.beam(WL+Z*4.79, WL+X*10.6+Z*4.79, (.12, .14), strip=TIMBER, caps="")
    for P, ex, po, ba in ((Vector((5.3, -3.3, 0)), Y, [0, 2.3, 4.65, 7.0], "pwp"), (Vector((5.3, 3.7, 0)), -X, [0, 2.65, 5.3, 7.95, 10.6], "pwwp"), (Vector((-5.3, 3.7, 0)), -Y, [0, 2.35, 4.7, 7.0], "pwp")):
        n = ex.cross(Z); wall(P, ex, po, ba, Fz-.3, 4.1, 2.45, PL); L = po[-1]; quad(P, P+ex*L, 4.28, 4.72, PL, n); quad(P, P+ex*L, 4.86, 5.5, PL, n); B.beam(P+Z*4.79, P+ex*L+Z*4.79, (.12, .14), strip=TIMBER, caps="")
        if ba == "pwp":                                                # little tiled roof over the side window
            c = P+ex*((po[1]+po[2])/2); a, b = c-ex*.85, c+ex*.85; B.add([a+Z*4.02+n*.006, b+Z*4.02+n*.006, b+Z*3.86+n*.5, a+Z*3.86+n*.5], [S("roof", x, y) for x, y in ((0, .25), (1.7, .25), (1.7, .05), (0, .05))], Z+n)
            B.add([a+Z*3.78+n*.5, b+Z*3.78+n*.5, b+Z*3.86+n*.5, a+Z*3.86+n*.5], [S("tile_ends", x, y) for x, y in ((0, 0), (1.7, 0), (1.7, 1), (0, 1))], n); B.add([a+Z*3.78+n*.5, b+Z*3.78+n*.5, b+Z*3.92+n*.006, a+Z*3.92+n*.006], [S(DARK, 0, 0)]*4, -Z)
            for e, d in ((a, -ex), (b, ex)): B.add([e+Z*3.78+n*.5, e+Z*3.86+n*.5, e+Z*4.02+n*.006, e+Z*3.92+n*.006], [S(DARK, 0, 0)]*4, d)
    top(-5.75, 5.75, -4.85, -3.3, Fz, "light_planks"); quad((-5.75, -4.85, 0), (5.75, -4.85, 0), Fz-.2, Fz, WOOD, -Y, .2, .6); top(-5.75, 5.75, -4.85, -3.3, Fz-.2, DARK, -Z)      # veranda
    for s in (-1, 1):
        quad((s*5.75, -4.85, 0), (s*5.75, -3.3, 0), Fz-.2, Fz, WOOD, X*s, .2, .6)
        for x in (5.6, 3.9, 2.0): B.beam((s*x, -4.7, .98), (s*x, -4.7, Fz-.2), (.2, .2), strip=TIMBER, caps="")
        for x in (5.67, 4.2, 2.7, 1.55): B.beam((s*x, -4.77, Fz), (s*x, -4.77, Fz+.80), (.11, .11), strip=TIMBER, caps="1")              # railing
        for z in (.25, .48, .72): B.beam((s*1.5, -4.77, Fz+z), (s*5.72, -4.77, Fz+z), (.07, .07), strip=TIMBER); B.beam((s*5.67, -4.77, Fz+z), (s*5.67, -3.3, Fz+z), (.07, .07), strip=TIMBER, caps="")
        B.beam((s*1.42, -5.74, .12), (s*1.42, -4.83, 1.42), (.1, .24), strip=TIMBER)                                                  # wooden steps
        lantern(s*6.0, -4.75, 5.22, 4.1)
    for k in range(5): z = .28+.27*k; B.beam((-1.4, -5.68+.2*k, z), (1.4, -5.68+.2*k, z), (.3, .06), strip="light_planks", caps="")
    offering(0, -4.05, Fz); bell(0, -4.45, 4.93, 2.5); BUMP = 0
else:
    Fz, C, X0, Yf, Yb, ys = 1.44, 2.75, 7.0, -5.0, 5.88, -4.38; R1 = [(-C-.35, C+.35)]
    a = X0-.02
    for (p, q, n) in (((-a, Yf+.02), (-C, Yf+.02), -Y), ((C, Yf+.02), (a, Yf+.02), -Y), ((a, Yf+.02), (a, Yb-.02), X), ((a, Yb-.02), (-a, Yb-.02), Y), ((-a, Yb-.02), (-a, Yf+.02), -X)):
        stones(p, q, 0, 1.2, 2, 2.1, n); p, q = Vector((*p, 0)), Vector((*q, 0)); quad(p-n*.0+n*.02, q+n*.02, 1.2, Fz, "white_plaster", n, .3, .8)           # dressed blocks and a pale kerb
    top(-X0, X0, -4.38, -2.3, Fz, STONE); top(-X0, X0, 4.0, Yb, Fz, STONE)
    for s in (-1, 1): top(*sorted((s*C, s*X0)), Yf, -4.38, Fz, STONE); top(*sorted((s*4.3, s*X0)), -2.3, 4.0, Fz, STONE, along="y")
    for k in range(6):                                                 # wide stone stairs
        y, z = -5.88+.25*k, .24*(k+1); quad((-C, y, 0), (C, y, 0), z-.24, z, "concrete", -Y, .3, .55); top(-C, C, y, y+.25, z, "white_plaster")
    for s in (-1, 1):                                                  # sloping side walls of the stairs, planters with bushes
        x0, x1 = sorted((s*C, s*(C+.36))); pr = [(-5.88, 0), (-5.88, .30), (-4.38, 1.62), (-4.38, 0)]
        for x, n in ((x0, -X), (x1, X)): B.add([(x, y, z) for y, z in pr], [S(STONE, y, .2+z*.4) for y, z in pr], n)
        for (y, z), (y1, z1), n in ((pr[0], pr[1], -Y), (pr[1], pr[2], Z-Y), (pr[2], pr[3], Y)): B.add([(x0, y, z), (x1, y, z), (x1, y1, z1), (x0, y1, z1)], [S("white_plaster", x0, .3), S("white_plaster", x1, .3), S("white_plaster", x1, .7), S("white_plaster", x0, .7)], n)
        B.beam((s*4.0, -5.42, .02), (s*4.0, -5.42, .42), (1.3, .8), strip=STONE, caps="1")
        for x, r in ((3.76, .42), (4.26, .38)): B.rev([(r*.75, .40), (r, .40+r*.5), (r*.7, .40+r*1.1), (.02, .40+r*1.3)], 6, c=(s*x, -5.42), strip="leaves", uv=lambda t, z: sheet_uv("leaves", abs((t*2) % 2-1), min(1, z)))
    PL = "dark_planks"; RY = 4.0
    wall((-4.3, -2.4, 0), X, [0, 1.5, 2.8, 5.8, 7.1, 8.6], "lldll", Fz, 4.3, 2.3, PL, .22); wall((4.3, -2.4, 0), Y, [0, 2.1, 4.2, 6.3], "lll", Fz, 4.3, 2.3, PL, .22)
    wall((4.3, 3.9-.0, 0), -X, [0, 1.5, 2.8, 5.8, 7.1, 8.6], "lldll", Fz, 4.3, 2.3, PL, .22); wall((-4.3, 3.9, 0), -Y, [0, 2.1, 4.2, 6.3], "lll", Fz, 4.3, 2.3, PL, .22)
    for p, q, n in (((-4.3, -2.4), (4.3, -2.4), -Y), ((4.3, -2.4), (4.3, 3.9), X), ((4.3, 3.9), (-4.3, 3.9), Y), ((-4.3, 3.9), (-4.3, -2.4), -X)): quad((*p, 0), (*q, 0), 4.48, 5.6, WOOD, n)
    oxf = lambda y: y == -3.95
    colx = [(x, y) for y in (-3.95, 3.95) for x in (-5.25, -3.5, -1.75, 1.75, 3.5, 5.25) if y < 0 or abs(x) != 1.75]+[(s*5.25, y) for s in (-1, 1) for y in (-1.3, 1.35)]
    for x, y in colx:                                                  # round pillars on stone feet, stacked bracket arms on top
        B.rev([(.34, Fz), (.34, Fz+.12), (.24, Fz+.26)], 8 if y < 0 and oxf(y) else 6, c=(x, y), strip="white_plaster"); B.rev([(.21, Fz+.2), (.19, 5.0 if oxf(y) else 5.6)], 9 if oxf(y) else 7, c=(x, y), strip=TIMBER)
        ox, oy = (abs(y) == 3.95), (abs(x) == 5.25)
        for z, l in ((4.98, .5), (5.28, .85)) if y < 0 and oxf(y) else ((5.2, .85),):
            if ox: B.beam((x-l/2, y, z), (x+l/2, y, z), (.2, .16), strip=TIMBER)
            if oy or not ox: B.beam((x, y-l/2, z), (x, y+l/2, z), (.2, .16), strip=TIMBER)
            sy = -1 if y < 0 else 1
            if oxf(y): B.beam((x, y, z), (x, y+sy*l*.6, z), (.16, .16), strip=TIMBER, caps="1")
        if oxf(y): B.beam((x, y, 5.05), (x, y, 5.72), (.24, .24), strip=TIMBER, caps="")
    for z, t in ((4.62, .3), (5.62, .2)):                                 # beams from pillar to pillar
        for s in (-1, 1): B.beam((-5.65, s*3.95, z), (5.65, s*3.95, z), (.16, t), strip=TIMBER); B.beam((s*5.25, -4.3, z), (s*5.25, 4.3, z), (.16, t), strip=TIMBER)
    top(-5.25, 5.25, -3.95, -2.4, 5.55, WOOD, -Z); [top(*sorted((s*4.3, s*5.25)), -2.4, 3.95, 5.55, WOOD, -Z, "y") for s in (-1, 1)]    # ceiling of the walk round the hall
    B.beam((0, -4.12, 4.40), (0, -4.2, 5.15), (2.7, .1), strip="flat_brass", up=-Y); B.add([(-1.25, -4.186, 4.49), (1.25, -4.186, 4.49), (1.25, -4.257, 5.06), (-1.25, -4.257, 5.06)], [S("flat_black", 0, 0)]*4, -Y)     # name board, left without words
    for s in (-1, 1): B.beam((s*1.1, -4.17, 5.1), (s*1.1, -3.95, 5.6), (.05, .05), strip="flat_black", caps="")
    for s in (-1, 1): lantern(s*4.4, -4.6, 5.42, 4.25)
    offering(0, -3.25, Fz); bell(0, -3.75, 5.5, 2.4)
def weld(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(o.data); bm.free(); return o
part("Body", [weld(B.obj("Body"))]); part("Windows", [weld(W.obj("Windows"))])
