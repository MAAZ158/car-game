# Shinbaya no. 5, the screen building, after Maaz's picture: curved front, giant curved screen, louvre band on top. Metres, front -Y.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_ShinTowers"))
from tower import *
from math import asin
HX, HY, TOP, SAG = 15.40, 11.20, 47.60, 4.0                            # half width, half depth, height; the front curve is SAG deep and stays inside the footprint
RAD = (HX*HX+SAG*SAG)/(2*SAG); CY = RAD-HY; AMAX = asin(HX/RAD); LEN = [2*AMAX*RAD, 2*HY-SAG, 2*HX, 2*HY-SAG]; YM = SAG/2      # wall lengths: front (along the curve), right, back, left
PANES = 24; BAND = SHOP+10*FLOOR                                       # panes across the front; the louvre band starts at 39.2
Hub.LEVELS, Hub.ROOF = (6, 20, 34, 46), TOP-.70
def P3(k, u, z, d=0):
    """point on wall k, u metres to the right of its middle seen from outside, d in front of it"""
    if k == 0: a = u/RAD; return Vector(((RAD+d)*sin(a), CY-(RAD+d)*cos(a), z))
    return Vector((HX+d, YM+u, z)) if k == 1 else Vector((-u, HY+d, z)) if k == 2 else Vector((-HX-d, YM-u, z))
def cuts(k, u0, u1, n=12):                                             # the curve is n straight pieces
    if k: return [u0, u1]
    s = LEN[0]/n; return [u0]+[-LEN[0]/2+i*s for i in range(n+1) if u0+.01 < -LEN[0]/2+i*s < u1-.01]+[u1]
def out(k, u): return P3(k, u, 0, 1)-P3(k, u, 0)
B, L, SH, A, C, SC = Faces(), Hub(), Hub(), Hub(), Hub(), Faces()
def quad(F, k, u0, u1, z0, z1, d, name=None, uv=(0, 0, 1, 1)):
    if k and uv[0] == 0 and uv[2] == 1 and len(spans(name, u0, u1)) > 1: return [quad(F, k, a, b, z0, z1, d, name, uv) for a, b in spans(name, u0, u1)][0]
    q0 = None; f = lambda u: uv[0]+(uv[2]-uv[0])*(u-u0)/(u1-u0); c = cuts(k, u0, u1)
    for a, b in zip(c, c[1:]):
        q = [P3(k, a, z0, d), P3(k, b, z0, d), P3(k, b, z1, d), P3(k, a, z1, d)]; q0 = q0 or q; t = [(f(a), uv[1]), (f(b), uv[1]), (f(b), uv[3]), (f(a), uv[3])]
        F.add(q, [cell(name, *x) for x in t] if name else t, out(k, (a+b)/2))
    return q0
def glow(F, *a): q = quad(F, *a); F.hub(q[0], q[0]+Z*.006)
def shelf(F, k, u0, u1, z, d0, d1, up, name="stone"):                  # level strip between two depths
    c = cuts(k, u0, u1)
    for a, b in zip(c, c[1:]): F.add([P3(k, a, z, d0), P3(k, b, z, d0), P3(k, b, z, d1), P3(k, a, z, d1)], [cell(name, x*.5, y*.1) for x, y in Q4], Z*up)
def box(F, k, u0, u1, z0, z1, d0, d1, name="dark", skip="", front=None):
    """box on wall k; skip: l r b t (left, right, bottom, top); no back"""
    quad(F, k, u0, u1, z0, z1, d1, front or name, (0, 0, 1, 1) if front else (0, 0, min(1, (u1-u0)/8), min(1, (z1-z0)/4)))
    if "b" not in skip: shelf(F, k, u0, u1, z0, d0, d1, -1, name)
    if "t" not in skip: shelf(F, k, u0, u1, z1, d0, d1, 1, name)
    for c, u, s in (("l", u0, -1), ("r", u1, 1)):
        if c not in skip: F.add([P3(k, u, z0, d0), P3(k, u, z0, d1), P3(k, u, z1, d1), P3(k, u, z1, d0)], [cell(name, x*.1, y) for x, y in Q4], (P3(k, u+.1, z0)-P3(k, u, z0))*s)
def tube(F, k, u0, u1, z0, z1, d0, d1): box(F, k, u0, u1, z0, z1, d0, d1); p = P3(k, u0, z0, d0); F.hub(p, p+Z*.006)

def picture():                                                         # screen picture, invented: slanting brush strokes from orange and pink to violet and blue
    g = np.random.RandomState(12); w, h = 640, 800; x, y = np.meshgrid((np.arange(w)+.5)/w, (np.arange(h)+.5)/w); a, b = (x+y*1.05)*.7, (y*1.05-x)*.7      # a along the strokes, b across
    def noise(na, nb, seed):
        t = np.random.RandomState(seed).rand(nb+3, na+3); p, q = a/1.8*na, (b+.8)/2*nb; i, j = q.astype(int), p.astype(int); fi, fj = q-i, p-j; fi, fj = fi*fi*(3-2*fi), fj*fj*(3-2*fj)
        return (t[i, j]*(1-fj)+t[i, j+1]*fj)*(1-fi)+(t[i+1, j]*(1-fj)+t[i+1, j+1]*fj)*fi
    n = .34*noise(2, 5, 1)+.30*noise(3, 11, 2)+.20*noise(4, 26, 3)+.10*noise(6, 60, 4); t = np.clip((n-.28)/.40, 0, 1)
    K = np.array(((1, .80, .58), (1, .55, .28), (1, .42, .38), (.93, .40, .62), (.55, .36, .78), (.22, .42, .86), (.25, .66, .88))); s = t*(len(K)-1); i = np.minimum(s.astype(int), len(K)-2); f = (s-i)[..., None]; texs("Shin_Screen_C.png", K[i]*(1-f)+K[i+1]*f)

sheet(); picture(); rnd = random.Random(9)
F0, F2 = LEN[0]/2, LEN[2]/2; IN = -.25                                 # half lengths; the shop front is set back a little
SU, S0, S1 = 11.5, 9.40, 38.90                                         # screen: half width along the curve, bottom, top
# walls: glass on the front and the sides, five floors a tile; plain back
for i in range(2):
    z0, z1 = SHOP+i*5*FLOOR, SHOP+(i+1)*5*FLOOR
    for u in (-F0, 0): quad(B, 0, u, u+F0, z0, z1, 0, "glass")
    for k in (1, 3): quad(B, k, -LEN[1]/2, LEN[1]/2, z0, z1, 0, "glass", (1, 0, 0, 1))
    for u in (-F2, 0): quad(B, 2, u, u+F2, z0, z1, 0, "stone")
quad(B, 2, -F2, 0, 0, SHOP, 0, "stone", (0, 0, 1, .25)); quad(B, 2, 0, F2, 0, SHOP, 0, "stone", (0, 0, 1, .25))
for k in (1, 3): quad(B, k, -LEN[1]/2, LEN[1]/2, 0, SHOP, 0, "stone", (0, 0, 1, .25))
# louvre band and roof edge, 8 cm in front of the walls
for k in range(4):
    h = LEN[k]/2; n = 4 if k in (0, 2) else 2; e, g = ((.047, .047), (.05, .08), (.08, .08), (.08, .05))[k]      # left and right end: the band's corners meet
    for i in range(n): a, b = -h+i*2*h/n, -h+(i+1)*2*h/n; quad(B, k, a-e*(i == 0), b+g*(i == n-1), BAND, TOP-.75, .08, "louvre")
    quad(B, k, -h-e, h+g, TOP-.75, TOP, .08, "stone", (0, 0, 1, .15)); shelf(B, k, -h-e, h+g, BAND, 0, .08, -1); tube(A, k, -h+.05*(k == 0), h-.05*(k == 0), TOP-.52, TOP-.24, .08, .20 if k == 0 else .12)
    shelf(B, k, -h-e, h+g, TOP, -.40, .08, 1)
RF = TOP-.70; edge = [P3(0, u, RF, -.40) for u in cuts(0, -F0, F0)]+[Vector((HX-.4, HY-.4, RF)), Vector((-HX+.4, HY-.4, RF))]      # roof floor inside the 0.4 m parapet
for p in edge: p.x = max(-HX+.4, min(HX-.4, p.x))
B.add(edge, [cell("roof", .5+p.x/31, .5+p.y/31) for p in edge], Z)
for p, q in zip(edge, edge[1:]+edge[:1]):
    if (p-q).length > .01: m = (p+q)/2; B.add([p, q, q+Z*.7, p+Z*.7], [cell("stone", a, b*.15) for a, b in Q4], Vector((-m.x, -m.y, 0)))
# screen: frame that follows the curve, picture just behind its rim
box(B, 0, -SU, SU, S0, S1, 0, .84); m = .45
for a in ((-SU, SU, S0, S0+m), (-SU, SU, S1-m, S1), (-SU, -SU+m, S0+m, S1-m), (SU-m, SU, S0+m, S1-m)): box(B, 0, *a, .84, .96)
quad(SC, 0, -SU+m-.02, SU-m+.02, S0+m-.02, S1-m+.02, .90, None)
# lit windows, joined into strips, with upright bars in front
def strips(k, half, n, floors, skip=lambda a, b, z: False):
    w = 2*half/n
    for f in floors:
        zf, i = SHOP+f*FLOOR, rnd.randint(0, 2)
        while i < n:
            j = min(n, i+rnd.choice((1, 2, 2, 3, 4, 6)))
            if not skip(-half+i*w, -half+j*w, zf): glow(L, k, -half+i*w+.05, -half+j*w-.05, zf+1.0, zf+3.44, .04)
            i = j+rnd.randint(1, 4)
side_in = SU+.1
for half0, half1 in ((-F0, -side_in), (side_in, F0)):                  # narrow glass left and right of the screen: 3 panes each
    w = F0*2/PANES
    for f in range(1, 10):
        s = 0 if half0 < 0 else PANES-3; n = [i for i in range(3) if rnd.random() < .62]
        for i in n: glow(L, 0, -F0+(s+i)*w+.05, -F0+(s+i+1)*w-.05, SHOP+f*FLOOR+1.0, SHOP+f*FLOOR+3.44, .04)
for k in (1, 3): strips(k, LEN[1]/2, 12, range(1, 10), (lambda a, b, z: a < -LEN[1]/2+4.7) if k == 1 else (lambda a, b, z: False))
for k in (1, 3):
    for j in range(1, 12):
        u = -LEN[1]/2+j*LEN[1]/12; box(B, k, u-.05, u+.05, SHOP+.1, BAND+.02, 0, .09, "metal", "bt")
for j in (1, 2, 22, 23): u = -F0+j*2*F0/PANES; box(B, 0, u-.05, u+.05, SHOP+3.6, BAND+.02, 0, .09, "metal", "bt")
# tall colour column on the right side near the front, six blocks in the two sign colours
u0 = -LEN[1]/2+2*LEN[1]/12+.08; box(B, 1, u0-.12, u0+1.52, 7.6, 7.6+6*4.4+.2, 0, .07)
for i in range(6): tube((A, C)[i % 2], 1, u0, u0+1.4, 7.72+i*4.4, 7.72+i*4.4+4.28, .07, .12)
# back: narrow windows (some lit), doors, vents, pipes
for f in range(1, 10):
    zf = SHOP+f*FLOOR
    for u in (-7.6, 7.4):
        w = 1.9 if (f+int(u)) % 3 else 2.4
        if rnd.random() < .5: glow(L, 2, u-w, u+w, zf+1.5, zf+2.5, .04)
        else: box(B, 2, u-w, u+w, zf+1.5, zf+2.5, -.01, .05, "dark", front="shop")
for u, z in ((-11.8, 19.0), (12.0, 26.0), (0, 33.0), (0, 12.0)): box(B, 2, u-.6, u+.6, z, z+2.4, -.01, .10, "metal", front="vent")
for u0_, u1_, z, n in ((-10.2, -7.8, 2.9, "door"), (-5.6, -.8, 3.4, "shutter"), (2.0, 4.4, 2.8, "vent"), (6.6, 11.4, 3.4, "shutter")): box(B, 2, u0_, u1_, .35 if n != "vent" else 1.2, z, -.01, .06, "dark", front=n)
B.beam((13.6, HY+.14, .1), (13.6, HY+.14, BAND), (.22, .22), strip="metal", caps="0")
# ground floor of the sides: a shop window near the front, then shutter, door, vents
for k, s in ((1, 1), (3, -1)):
    def pan(a, b, z0, z1, n): a, b = sorted((s*a, s*b)); box(B, k, a, b, z0, z1, -.01, .06, "dark", front=n)
    a, b = sorted((s*-8.6, s*-2.2)); glow(SH, k, a, b, .5, 3.5, .05)
    for i in range(1, 4): u = a+(b-a)*i/4; box(B, k, u-.05, u+.05, .41, 3.59, 0, .10, "dark", "bt")
    for z in (.36, 3.5): box(B, k, a-.1, b+.1, z, z+.14, -.01, .11, "dark")
    pan(-.6, .8, .35, 2.9, "door"); pan(2.2, 5.4, .35, 3.4, "shutter"); pan(6.2, 7.8, 1.3, 2.9, "vent")
# shop front: plinth, set-back lit windows, pillars, fascia with a neon line, roof over the door above 5 m (0.30 m is the limit below that)
quad(B, 0, -F0, F0, 0, .40, 0, "stone", (0, 0, 1, .1)); shelf(B, 0, -F0, F0, .40, IN, 0, 1)
quad(B, 0, -F0, F0, .40, 3.70, IN, "stone"); shelf(B, 0, -F0, F0, 3.70, IN, 0, -1); quad(B, 0, -F0, F0, 3.70, SHOP, 0, "stone", (0, 0, 1, .12))
for u, s in ((-F0, 1), (F0, -1)): B.add([P3(0, u, .4, IN), P3(0, u, .4, 0), P3(0, u, 3.7, 0), P3(0, u, 3.7, IN)], [cell("stone", a*.1, b) for a, b in Q4], (P3(0, u-s, 0)-P3(0, u, 0)))
box(B, 0, -F0+.02, F0-.02, 3.70, 5.0, -.01, .10, "stone"); w = 2*F0/12
PIL = (0, 1, 3, 5, 7, 9, 11, 12)                                       # pillars; the door is in the middle bay
for i in PIL: u = -F0+i*w; a, b = max(u-.45, -F0), min(u+.45, F0); box(B, 0, a, b, .38, 3.72, IN, -.02, "stone", "bt"+"l"*(i == 0)+"r"*(i == 12))
for i, j in zip(PIL, PIL[1:]):
    n = 2*(j-i); a, b = -F0+i*w+.5, -F0+j*w-.5; mid = i == 5; glow(SH, 0, a, b, .5, 3.6, IN+.05); glow(SH, 0, a-.38, b+.38, 5.45 if i in (3, 5, 7) else 5.15, 7.45, .05)
    for h in range(1, n): u = a+(b-a)*h/n; box(B, 0, u-.05, u+.05, .38, 3.72, IN, IN+.12, "dark", "bt")
    for h in range(n+1): u = a-.38+(b-a+.76)*h/n; box(B, 0, u-.05, u+.05, 4.95, 7.62, 0, .12, "dark", "bt")
box(B, 0, -F0+.02, F0-.02, 7.5, 7.72, -.01, .14, "metal")
tube(A, 0, -F0+.1, F0-.1, 4.30, 4.44, .10, .20)
box(B, 0, -5.4, 5.4, 5.03, 5.28, 0, 1.14, "metal"); tube(C, 0, -5.4, 5.4, 5.10, 5.21, 1.14, 1.19)
box(B, 0, -w+.45, w-.45, 2.70, 2.82, IN, IN+.13, "dark"); box(B, 0, -.26, .26, 1.0, 1.45, IN+.10, IN+.20, "metal")      # beam over the double door, door handles
# roof: stair house, cooling units, ducts
def unit(x0, x1, y0, y1, h, top="metal"):
    c = [Vector(p) for p in ((x0, y0, RF), (x1, y0, RF), (x1, y1, RF), (x0, y1, RF))]; m = sum(c, Vector())/4
    for p, q in zip(c, c[1:]+c[:1]): B.add([p, q, q+Z*h, p+Z*h], [cell("metal", a*.5, b*.6) for a, b in Q4], (p+q)/2-m)
    B.add([p+Z*h for p in c], [cell(top, *a) for a in Q4], Z)
unit(3.2, 11.6, 3.0, 8.6, 3.6); unit(8.4, 10.6, 1.2, 3.0, 1.8); unit(-11.5, -7.9, 4.6, 8.2, 2.0, "fan"); unit(-6.9, -3.3, 4.6, 8.2, 2.0, "fan"); unit(-10.6, -8.8, -3.2, -1.4, 1.3, "fan"); B.beam((-3.4, 6.4, RF+.9), (3.3, 6.4, RF+.9), (.7, .7), strip="metal", caps="")
for F in (L, SH, A, C): F.chain()
n = sum(((Vector(B.v[a])-Vector(B.v[f[0]])).cross(Vector(B.v[b])-Vector(B.v[f[0]])) for f in B.f if all(abs(B.v[i][2]-RF) < 1e-4 for i in f) for a, b in zip(f[1:], f[2:])), Vector()); assert n.z/2 > 500, "roof floor must face up"
check(B, L, SH, A, C, SC, hx=HX, hy=HY, h=TOP)
finish_(Body=B, Windows=L, Shops=SH, Neon_A=A, Neon_B=C, Screen=SC)
