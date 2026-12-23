# Shinbaya no. 10, the sky tower: our own mix of Maaz's pictures. Square foot with shops, lit shaft behind a steel net, two round decks, lit mast. Metres, front -Y.
# Lights by zone, both white here so a script can give them any colour at any time: Neon_A = shaft, Neon_B = rings, deck edges and mast.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_ShinTowers"))
from walls import *
import tower; from math import hypot
tower.LIMIT["up"] = 14.00                                              # the owner's limit for this mast (SHINBAYA_BUILDINGS.md, section 4)
BASE, ROOF, TOP, TIP = 15.40, 7.70, 156.80, 170.75
P0, P1, C0, C1 = 91.0, 109.6, 121.2, 131.0                             # first deck: bottom, roof; second deck: bottom, roof
class Lit(Hub):
    """every glowing piece gets a flat sliver to the middle axis at its own height, inside the shaft, a platform or a deck"""
    def __init__(s): super().__init__(); s.z = []
    def hub(s, a, b): s.add([a, b, (0, 0, a[2])], [(0, 0)]*3, (b-a).cross(Vector((0, 0, a[2]))-a)); s.z.append(round(a[2], 3))
    def chain(s): z = sorted(set(s.z)); s.wire(*[(0, 0, k) for k in z])
sheet(); rnd = random.Random(10); B, L, SH, A, C = Faces(), Lit(), Lit(), Lit(), Lit()
P_ = lambda n, j, r, z: Vector((r*sin(2*pi*(j-.5)/n), -r*cos(2*pi*(j-.5)/n), z))      # corner j of an n-sided ring, side 0 looks to the front
def side(F, n, j, r0, z0, r1, z1, name=None, u=(0, 1), v=(0, 1), a=0, b=1, out=0):
    """side j of a cone ring; a, b: part of its width; out: metres in front of it"""
    p, q, s, t = P_(n, j, r0, z0), P_(n, j+1, r0, z0), P_(n, j+1, r1, z1), P_(n, j, r1, z1); nm = (q-p).cross(t-p if r1 > .01 else s-p).normalized(); m = (p+q)/2; m.z = 0
    if abs(z1-z0) > .01 and nm.dot(m) < 0: nm = -nm
    if abs(z1-z0) <= .01: nm = Z*(1 if r0 > r1 else -1)
    c = [p.lerp(q, a), p.lerp(q, b), t.lerp(s, b), t.lerp(s, a)]; c = [x+nm*out for x in c]
    F.add(c, [cell(name, u[0]+(u[1]-u[0])*i, v[0]+(v[1]-v[0])*k) for i, k in Q4] if name else Q4, nm); return c
def cone(F, n, pts, name="metal"):
    for (r0, z0), (r1, z1) in zip(pts, pts[1:]):
        for j in range(n): side(F, n, j, r0, z0, r1, z1, name, (j % 4/4, (j % 4+1)/4), (.1, .1+min(.8, hypot(r1-r0, z1-z0)/8)))
def halo(F, n, r, z0, z1, t=.10):      # ring of light, t deep, no top (nobody looks down on it)
    for (a, b), (c, d) in (((r+t, z0), (r+t, z1)), ((r-.03, z0), (r+t, z0))):
        q = [side(F, n, j, a, b, c, d) for j in range(n)][0]
    p = P_(n, 0, r-.03, z0); F.hub(p, p+Z*.006)
def steel(p, q, w, o, flat=False):
    """bar seen from outside only (o: outwards): two sloping faces, or three square ones"""
    p, q = Vector(p), Vector(q); d = (q-p).normalized(); s = d.cross(o).normalized(); o = s.cross(d); o = o if o.dot(p) > 0 else -o; h = w/2; e = [(-h, -h), (-h, h), (h, h), (h, -h)] if flat else [(-h, -.02), (0, h), (h, -.02)]
    for (a, b), (c, f) in zip(e, e[1:]): m = s*(a+c)+o*(b+f+(.2 if flat else 0)); B.add([p+s*a+o*b, p+s*c+o*f, q+s*c+o*f, q+s*a+o*b], [cell("metal", x, y) for x, y in ((.05, .1), (.3, .1), (.3, .9), (.05, .9))], m)
def net(n, Zs, R, K, leg, bar, floors):
    """steel net round the lit shaft: Zs heights, R and K radius of the net and of the shaft at a height, floors: heights with a platform and a ring of light"""
    for i, (a, b) in enumerate(zip(Zs, Zs[1:])):
        k = i/max(1, len(Zs)-2); wl, wb = leg[0]+(leg[1]-leg[0])*k, bar[0]+(bar[1]-bar[0])*k; cone(B, n, [(K(a), a), (K(b), b)], "dark")
        e = (K(b)-K(a))*.45/(b-a)
        for j in range(n):
            o = P_(n, j, 1, 0); m = P_(n, j+.5, 1, 0); p, q, s, t = P_(n, j, R(a), a), P_(n, j+1, R(a), a), P_(n, j+1, R(b), b), P_(n, j, R(b), b)
            steel(p, t, wl, o, True); steel(p, s, wb, m); steel(q, t, wb, m)
            if b not in floors and b != Zs[-1]: steel(t, s, wb, m)
            c = side(A, n, j, K(a)+e, a+.45, K(b)-e, b-.45, a=.17, b=.83, out=.05); A.hub(c[0], c[0]+Z*.006)
    for z in floors:
        r = R(z)+.32; cone(B, n, [(K(z)-.05, z-.32), (r, z-.32), (r, z+.32), (K(z)+.3, z+.32)]); halo(C, n, r, z-.17, z+.17)
def lit(n, r0, z0, r1, z1):      # warm windows in a glass ring, neighbours joined, about 4 of 10
    j = rnd.randint(0, 2)
    while j < n-1:
        k = min(n, j+rnd.choice((2, 2, 3, 4))); c = [side(L, n, i, r0+.06, z0, r1+.06, z1) for i in range(j, k)][0]; L.hub(c[0], c[0]+Z*.006); j = k+rnd.randint(2, 4)
def glass(n, r0, z0, r1, z1, rows=1, on=True):
    for i in range(rows):
        f = lambda k: (r0+(r1-r0)*k, z0+(z1-z0)*k); a, b = f(i/rows), f((i+1)/rows)
        for j in range(n): side(B, n, j, *a, *b, "glass", (j % 4/4, (j % 4+1)/4), (.2*(i % 5), .2*(i % 5)+.2))
        if on: g = lambda k: (a[0]+(b[0]-a[0])*k, a[1]+(b[1]-a[1])*k); lit(n, *g(.30), *g(.96))

# foot: shops all round, one glass storey over them
G = BASE-.35; bw = 2*BASE/12
for k, w in enumerate(square(G)):
    quad(B, w, -G, G, 0, SHOP, 0, "stone", (0, 0, 1, .5)); quad(B, w, -G, G, SHOP, ROOF, 0, "glass", (0, 0, 1, .2))
    for i in range(1, 12): u = -BASE+i*bw; box(B, w, u-.28, u+.28, 5.0 if (k, i) == (0, 6) else .44, 7.0, 0, .33, "metal", "bt")
    for u, s in ((-BASE, "l"), (BASE-.62, "r")): box(B, w, u, u+.62, .44, 7.0, 0, .35, "metal", "bt"+s)
    for i in range(12):
        a, b = -BASE+i*bw+(.32 if i else .66), -BASE+(i+1)*bw-(.32 if i < 11 else .66)
        if rnd.random() < .4: glow(L, w, a, b, SHOP+1.0, 6.95, .04)
        if k == 0 and i in (5, 6): continue
        if k == 0 or (k != 2 and i not in (4, 5, 9)): glow(SH, w, a, b, .55, 3.75, .04); continue
        n = ("vent", "shutter", "door")[i % 3]; box(B, w, a, b, 1.4 if n == "vent" else .44, 3.0 if n != "shutter" else 3.5, -.01, .06, "dark", front=n)
    tube(C, w, -BASE, BASE, 7.25, 7.45, .34, .45)
w = square(G)[0]; glow(SH, w, -bw+.32, bw-.32, .10, 3.75, .04)
for u in (-1.1, 0, 1.1): box(B, w, u-.05, u+.05, .05, 3.86, 0, .13, "dark", "bt")
box(B, w, -bw+.3, bw-.3, 2.70, 2.82, 0, .14); box(B, w, -.26, .26, 1.0, 1.45, .10, .20, "metal")
box(B, w, -4.2, 4.2, 5.03, 5.32, 0, 1.46, "metal"); tube(C, w, -4.2, 4.2, 5.11, 5.24, 1.46, 1.52)
ring(B, G, 0, .45, 0, .35, "metal", bot=False); ring(B, G, 3.85, 4.15, 0, .20, "dark"); ring(B, G, 7.0, 8.40, 0, .35, "metal", top=False)
for w in square(G): B.add([w(-G, 8.4), w(G, 8.4), w(BASE, 8.4, .35), w(-BASE, 8.4, .35)], [cell("metal", a, b*.1) for a, b in Q4], Z)
deck(B, G, ROOF, .70)
for x in (-1, 1): unit(B, *sorted((x*11.4, x*14.0)), 11.2, 14.0, ROOF, 1.7, "fan"); unit(B, *sorted((x*11.6, x*13.8)), -13.8, -11.8, ROOF, 1.2, "fan")

# shaft: wide foot, narrowest at 78 m, opening again under the first deck
R = lambda z: 5.2+7.4*max(0, (78-z)/70)**1.7+1.5*max(0, (z-78)/13)**2
K = lambda z: R(z)*.76
ZS = [ROOF-.05, 19.4, 30.4, 40.8, 50.4, 59.4, 67.8, 75.6, 83.2, P0+.6]
net(12, ZS, R, K, (.75, .46), (.46, .30), (19.4, 40.8, 59.4, 75.6, 83.2))
# first deck: glass bowl, wide edge, glass ring over it
N = 20
cone(B, N, [(5.6, P0), (7.7, P0), (8.0, P0+.9), (8.7, P0+2.2)]); glass(N, 8.7, P0+2.2, 12.5, P0+9.2, 2)
cone(B, N, [(12.5, P0+9.2), (13.3, P0+9.6), (13.3, P0+10.8), (12.3, P0+11.1)]); glass(N, 12.3, P0+11.1, 11.3, P0+14.6)
cone(B, N, [(11.3, P0+14.6), (11.7, P0+14.8), (11.7, P0+15.6), (9.2, P0+16.0)]); glass(N, 9.2, P0+16.0, 8.6, P0+18.3, on=False); cone(B, N, [(8.6, P0+18.3), (8.6, P1), (0, P1)], "roof")
halo(C, N, 8.0, P0+.35, P0+.70, .14); halo(C, N, 13.3, P0+9.95, P0+10.45, .12); halo(C, N, 11.7, P0+15.05, P0+15.35)
# neck between the decks
net(8, [P1-.05, 115.4, C0+.5], lambda z: 4.7-.5*(z-P1)/12, lambda z: 3.5-.3*(z-P1)/12, (.40, .36), (.28, .26), (115.4,))
# second deck
N = 16
cone(B, N, [(3.2, C0), (5.0, C0), (7.0, C0+2.6), (7.5, C0+2.9), (7.5, C0+3.8), (6.9, C0+4.0)]); glass(N, 6.9, C0+4.0, 6.3, C0+7.5)
cone(B, N, [(6.3, C0+7.5), (6.6, C0+7.7), (6.6, C0+8.3), (3.9, C1-.4), (0, C1)]); halo(C, N, 7.5, C0+3.15, C0+3.55, .12); halo(C, N, 6.6, C0+7.85, C0+8.15)
# mast: lit sleeves between metal collars, thinner step by step, then the needle
z = C1-.5
for r, z1, k in ((2.6, 141.0, 3), (1.8, 149.6, 3), (1.15, TOP, 2)):
    h = (z1-z)/k; cone(B, 8, [(r, z), (r, z1)], "dark")
    for i in range(k):
        t = z+(i+1)*h; cone(B, 8, [(r-.05, t-.6), (r+.32, t-.35), (r-.05 if i < k-1 else 0, t)])
        for j in range(8): c = side(C, 8, j, r+.05, z+i*h+(.75 if i or r != 2.6 else 1.0), r+.05, t-.75)
        C.hub(c[0], c[0]+Z*.006)
    z = z1
for r, a, b in ((.42, TOP, 161.6), (.30, 161.6, 166.2), (.19, 166.2, TIP)):
    cone(B, 6, [(r, a), (r, b), (0, b)], "metal")
    for j in range(6): c = side(C, 6, j, r+.05, a+.5, r+.05, b-.5)
    C.hub(c[0], c[0]+Z*.006)
for F in (L, SH, A, C): F.chain()
check(B, L, SH, A, C, hx=BASE, hy=BASE, h=TOP)
finish_(Body=B, Windows=L, Shops=SH, Neon_A=A, Neon_B=C)
