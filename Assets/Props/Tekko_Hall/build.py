# Tekko Yard steelworks hall after Maaz's picture. Both ends have three gables to the street, the long middle has six saw teeth across; the lane runs along Y, nothing stands in it.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Tekko"))
from tekko import *
tekko_sheet(); B, H, L = Plant("Body"), Plant("Hot"), Plant("Lamps")
WX, WY, IX, IY = 15.35, 35.95, 11.6, 35.3                               # outer walls, inner walls
Z = [2.4, 6.2, 10.6, 14.9, 17.1, 19.2]; EAVE, PEAK, TOP = 19.2, 22.6, 23.8      # level beams, foot and ridge of the roof, top of the red lamps
GAB = ((-11.4, -6.95, -3.2), (-3.2, .60, 4.4), (4.4, 8.15, WX))          # gables at the ends: left foot, ridge, right foot
POSTS = [-WY, -29.2, -22.5, -13.5, -4.5, 4.5, 13.5, 22.5, 29.2, WY]; V0, TOOTH = -27., 9.; RIDGE = [V0+TOOTH*(i+.5) for i in range(6)]
IN, LANE = 6.47, 9.52

def beacon(x, y, z, cage=True):
    B.block("beacon", (x-.17, y-.17, z+.10), (x+.17, y+.17, TOP-(.22 if cage else 0) if z > 22 else z+.62)); t = TOP if z > 22 else z+.85
    B.block("iron", (x-.30, y-.30, z-.25), (x+.30, y+.30, z+.14)); 
    if cage: [B.post("girder", x+s*.28, y, z, t-.02, .07) for s in (-1, 1)]; B.block("girder", (x-.32, y-.05, t-.08), (x+.32, y+.05, t), "")
def lamp(x, y, z, nx, ny, w=.62):
    """wall lamp under a level beam; n: the way it looks"""
    a, b = (w/2, .0) if ny else (.0, w/2); L.block(None, (x-a+min(0, nx*.34), y-b+min(0, ny*.34), z-.27), (x+a+max(0, nx*.34), y+b+max(0, ny*.34), z-.10), "t")

# ================================================================ one end, then the same turned round
f = -WY; w = []
def P(c, x0, x1, z0, z1, **k): w.append(B.sheet(c, (x0, f), (x1, f), z0, z1, **k))
P("sheet_lamp", -WX, -11.3, Z[0], Z[1], mid=2.1); P("sheet", -11.3, -7.2, Z[0], Z[1]); P("sheet", 7.2, 11.4, Z[0], Z[1]); P("sheet_lamp", 11.4, WX, Z[0], Z[1], mid=1.7)
P("rust", -WX, -11.3, Z[1], Z[2]); P("rust_lamp", -11.3, -7.2, Z[1], Z[2], mid=2.2); P("rust_lamp", 7.2, 11.4, Z[1], Z[2], mid=2.3); P("rust", 11.4, WX, Z[1], Z[2])
for a, b in ((-WX, -6.95), (-6.95, .6), (.6, 8.15), (8.15, WX)):
    P("rust", a, b, Z[2]-.3, Z[3]); P("rust", a, b, Z[4], Z[5], v=(.35, 1)); a2, b2 = max(a, -14.8), min(b, 14.8); P("win", a2, b2, Z[3], Z[4])
    if a2 > a: P("rust", a, a2, Z[3], Z[4])
    if b2 < b: P("rust", b2, b, Z[3], Z[4])
for l, r, e in GAB: P("rust", l, r, EAVE, PEAK, top=(EAVE, PEAK)); P("win", r, e, EAVE, PEAK, top=(PEAK, EAVE))
B.skin(w)
for x, z1 in ((-11.3, EAVE), (-6.95, PEAK), (.6, PEAK), (8.15, PEAK), (11.4, Z[2])): z0 = 0 if abs(x) > 7.9 else 10.2; B.block("girder", (x-.24, f-.34, z0), (x+.24, f+.08, z1+.1), "btk")
for x in (-11.3, 11.4): B.block("concrete", (x-.42, f-.40, 0), (x+.42, f, 2.1), "bk")
for a, b in ((-WX, -7.2), (7.2, WX)): B.block("concrete", (a, f-.22, 0), (b, f+.02, Z[0]), "bklr")
for z in Z:
    for a, b in ((-WX, -7.1), (7.1, WX)) if z < 10 else ((-WX, WX),): B.block("girder", (a, f-.20, z-.15), (b, f+.05, z+.15), "klr")
for l, r, e in GAB: B.beam("girder", (l-.1, f-.08, EAVE), (r, f-.08, PEAK+.08), .42, .34); B.beam("girder", (r, f-.08, PEAK+.08), (e+.1, f-.08, EAVE), .42, .34)
for x in (-13.25, 13.1): lamp(x, f, Z[1]-.02, 0, -1)
for x in (-9.1, 9.5): lamp(x, f, Z[2]-.02, 0, -1)
for x in (-14.72, 14.72): B.beam("girder", (x, f-.16, 2.3), (x, f-.16, EAVE), .16)                                                      # down pipes
# door frame, yellow-black guards
for s in (-1, 1):
    a, b = sorted((s*IN, s*7.3)); B.block("girder", (a, -36.40, 0), (b, -35.2, LANE+.03), "bt"); a, b = sorted((s*7.32, s*7.95)); B.block("hazard", (a, -36.40, 0), (b, -36.0, 1.9), "bk")
B.block("girder", (-7.3, -36.40, LANE), (7.3, -35.2, 10.5), "")
# roof over the end: ridges run along Y; a flat strip on the left
B.skin([B.slope("roofing", ((a, y0, z0), (a, y1, z0), (b, y1, z1), (b, y0, z1))) for l, r, e in GAB for a, y0, y1, z0, b, z1 in ((l, V0, f-.1, EAVE, r, PEAK), (e, f-.1, V0, EAVE, r, PEAK))]
       +[B.slope("roofing", ((-WX-.1, f-.1, EAVE), (GAB[0][0], f-.1, EAVE), (GAB[0][0], V0, EAVE), (-WX-.1, V0, EAVE)))]
       +[B.sheet("rust", (a, V0), (b, V0), EAVE, PEAK, top=t) for l, r, e in GAB for a, b, t in ((e, r, (EAVE, PEAK)), (r, l, (PEAK, EAVE)))])
for l, r, e in GAB: B.beam("girder", (r, f-.25, PEAK+.10), (r, V0+.1, PEAK+.10), .34, .24); beacon(r, f+.25, PEAK+.12)
B.rail([(-11.6, f, EAVE), (-WX-.05, f, EAVE), (-WX-.05, V0, EAVE)], .95, 2.8, mid=False, colour="girder")
B.cyl("girder", (-13.3, -33.6, EAVE-.1), (-13.3, -33.6, 21.3), .42, 10); B.cyl("beacon", (-13.3, -33.6, 21.25), (-13.3, -33.6, 21.75), .36, 8)
for l, r, e in GAB[1:]: n = Vector((e-r, 0, EAVE-PEAK)); B.rail([(r+.5, f+.1, PEAK-.5*(PEAK-EAVE)/(e-r)+.1), (e-.4, f+.1, EAVE+.4*(PEAK-EAVE)/(e-r)+.1)], .8, 2.2, mid=False, colour="girder")
# inside of the end wall and its ceiling
g = -IY; q = [B.sheet("sheet", (x0, g), (x1, g), z0, z1) for x0, x1, z0, z1 in ((IX, IN+.3, 0, 4.8), (IX, IN+.3, 4.8, LANE+.1), (-IN-.3, -IX, 0, 4.8), (-IN-.3, -IX, 4.8, LANE+.1), (IX, -IX, LANE, 14.4), (IX, -IX, 14.4, 19.05))]; B.skin(q)
B.skin([B.slope("roofing", ((-IX, V0, 19.0), (IX, V0, 19.0), (IX, g, 19.0), (-IX, g, 19.0)))])
for z in (9.9, 14.4): B.block("girder", (-IX-.02, g-.05, z), (IX+.02, g+.30, z+.5), "lrf")
B.block("girder", (-IX-.02, -31.4, 18.5), (IX+.02, -31.1, 19.02), "lrt")
# yellow stair and ladder tower at the side, 1.1 m wide
X0, X1 = -16.80, -15.60
for y in (-34.75, -32.5): B.post("ochre", X0+.05, y, 0, 9.75, .10)
for z, y0, y1 in ((4.6, -34.8, -32.3), (9.8, -34.8, -31.2)): B.block("girder", (X0+.01, y0, z-.12), (-WX+.05, y1, z), ""); B.rail([(X1+.2, y0+.04, z), (X0+.045, y0+.04, z), (X0+.045, y1-.04, z)], 1.05, 1.3)
B.rail([(X0+.045, -31.24, 9.8), (X1+.2, -31.24, 9.8)], 1.05, 1.3); B.beam("ochre", (X0+.05, -32.5, 7.0), (X0+.05, -31.3, 9.72), .08)
for x in (X0+.05, X1+.02): B.beam("ochre", (x, -27.58, .20), (x, -32.4, 4.55), .07, .26)
for i in range(13): y, z = -27.75-.355*i, .33*(i+1); B.block("girder", (X0+.03, y-.36, z-.05), (X1+.05, y, z), "lr")
B.rail([(X0+.045, -27.6, .15), (X0+.045, -32.3, 4.58)], 1.0, 1.7)
for y in (-33.05, -33.55): B.post("ochre", X1-.02, y, 4.5, 10.8, .06)
for i in range(9): B.beam("ochre", (X1-.02, -33.05, 5.0+.55*i), (X1-.02, -33.55, 5.0+.55*i), .045)
B.block("iron", (-WX-.08, -32.9, 9.75), (-WX+.02, -31.7, 12.0), "br")
[p.turn() for p in (B, L)]

# ================================================================ long sides
LIT = {0: (0,), 2: (1,), 3: (2,), 5: (0,), 6: (2,), 8: (1,)}             # lamps: bay -> third of the bay
for s in (-1, 1):
    w = []; at = lambda y0, y1: ((s*WX, y0), (s*WX, y1)) if s > 0 else ((s*WX, y1), (s*WX, y0))
    def S(c, y0, y1, z0, z1, **k): w.append(B.sheet(c, *at(y0, y1), z0, z1, **k))
    for i, (a, b) in enumerate(zip(POSTS, POSTS[1:])):
        j = i if s > 0 else 8-i; n = 3; d = (b-a)/n
        for k in range(n):
            y0, y1 = a+k*d, a+(k+1)*d; on = k in LIT.get(j, ()); S("sheet_lamp" if on else "sheet", y0, y1, Z[0], Z[1], **({"mid": d/2} if on else {}))
            if on: lamp(s*WX, (y0+y1)/2, Z[1]-.02, s, 0)
        S("rust", a, b, Z[1], Z[2]); S("rust", a, b, Z[2], Z[3]); a2, b2 = max(a, -35.4), min(b, 35.4); S("win", a2, b2, Z[3], Z[4]); S("rust", a, b, Z[4], Z[5], v=(.35, 1))
        for p, q in ((a, a2), (b2, b)):
            if q > p: S("rust", p, q, Z[3], Z[4])
    for r in RIDGE:
        for c, y0, y1, up in (("win", r-4.5, r, 1), ("rust", r, r+4.5, 0)): t = (EAVE, PEAK) if up == (s > 0) else (PEAK, EAVE); S(c, y0, y1, EAVE, PEAK, top=t)
    B.skin(w); lo = lambda x: min(s*x, s*(WX-.06)); hi = lambda x: max(s*x, s*(WX-.06)); k = "l" if s > 0 else "r"
    for y in POSTS[1:-1]: top = PEAK if y in RIDGE else EAVE; B.block("girder", (lo(15.69), y-.24, 0), (hi(15.69), y+.24, top+.1), "bt"+k); B.block("concrete", (lo(15.75), y-.42, 0), (hi(15.75), y+.42, 2.1), "b"+k)
    B.block("concrete", (lo(15.57), -WY, 0), (hi(15.57), WY, Z[0]), "bfk"+k)
    for z in Z: B.block("girder", (lo(15.55), -WY, z-.15), (hi(15.55), WY, z+.15), "fk"+k)
    for y in (-WY, WY): B.block("girder", (min(s*15.05, s*15.72), y-.33, 0), (max(s*15.05, s*15.72), y+.33, EAVE+.16), "b"); B.block("concrete", (min(s*14.9, s*15.78), y-.39, 0), (max(s*14.9, s*15.78), y+.39, 2.1), "b")
    for r in RIDGE: x = s*(WX+.08); B.beam("girder", (x, r-4.6, EAVE), (x, r, PEAK+.08), .42, .34); B.beam("girder", (x, r, PEAK+.08), (x, r+4.6, EAVE), .42, .34); beacon(s*(WX-.25), r, PEAK+.12, False)

# ================================================================ saw-tooth roof of the middle: outside, and the same seen from inside
def tooth(r, X, dz, out):                                               # glass to the front; the first tooth has it behind, or it would shine between the gables
    lerp = lambda t: (r-4.5+4.5*t, EAVE+(PEAK-EAVE)*t+dz); q = []
    def F(c, x0, x1, t0, t1, back=False):
        (a, za), (b, zb) = lerp(t0), lerp(t1)
        if back != (r < -22): a, b = 2*r-a, 2*r-b; x0, x1 = x1, x0
        p, uv = B.slope(c, ((x0, a, za), (x1, a, za), (x1, b, zb), (x0, b, zb))); q.append((p, uv) if out else (p[::-1], uv[::-1]))
    F("roofing", -X, X, 0, .20); F("roofing", -X, X, .82, 1); F("roofing", -X, X, 0, 1, True); e = min(X-.02, 14.3)
    for a, b in ((-e, -.9), (.9, e)): F("win", a, b, .20, .82)
    for a, b in ((-X, -e), (-.9, .9), (e, X)): F("roofing", a, b, .20, .82)
    B.skin(q)
for r in RIDGE:
    tooth(r, WX+.1, 0, True); tooth(r, IX+.05, -.22, False); B.beam("girder", (-WX-.2, r, PEAK+.10), (WX+.2, r, PEAK+.10), .34, .24)
    for t in (.20, .82): y, z = r-4.5+4.5*t, EAVE+(PEAK-EAVE)*t; B.beam("girder", (-14.5, y, z+.03), (14.5, y, z+.03), .20, .16)

# ================================================================ inside, right half and left half
T0, T1 = 7.6, 10.35                                                     # channel of glowing metal: outer edges of its walls
CR = (-20., 1., 22.); rnd = np.random.RandomState(4)
for s in (-1, 1):
    w = []; at = lambda y0, y1: ((s*IX, y1), (s*IX, y0)) if s > 0 else ((s*IX, y0), (s*IX, y1)); O = lambda a, b: (min(s*a, s*b), max(s*a, s*b))
    def S(c, y0, y1, z0, z1, **k): w.append(B.sheet(c, *at(y0, y1), z0, z1, **k))
    def BL(c, xa, xb, y0, y1, z0, z1, skip=""): a, b = O(xa, xb); B.block(c, (a, y0, z0), (b, y1, z1), skip if s > 0 else skip.translate(str.maketrans("lr", "rl")))
    IP = [-IY]+POSTS[1:-1]+[IY]
    for i, (a, b) in enumerate(zip(IP, IP[1:])):
        S("firewall", a, b, .5, 6.7); S("sheet_lamp", a, b, 6.7, 11.5, mid=(b-a)/2); S("sheet", a, b, 11.5, 19.2); m = (a+b)/2
        c, d = O(11.42, 11.10); L.block(None, (c, m-.32, 11.22), (d, m+.32, 11.40), "t")
    for r in RIDGE: up = s < 0; [S("sheet", y0, y1, EAVE, PEAK-.1, top=(EAVE, PEAK-.1) if (y0 < r) == up else (PEAK-.1, EAVE)) for y0, y1 in ((r-4.5, r), (r, r+4.5))]
    B.skin(w); BL("girder", 11.38, 11.62, -IY, IY, 11.36, 11.64, "rfk")
    for y in POSTS[1:-1]: BL("girder", 11.0, 11.65, y-.25, y+.25, 0, 19.25 if y not in RIDGE else 20.0, "btr")
    BL("girder", 11.28, 11.64, -IY, IY, 16.70, 17.12, "rfk")
    BL("girder", 10.55, 11.12, -IY-.03, IY+.03, 9.88, 10.5, "fk")          # rail for the cranes
    BL("roofing", 9.75, 11.64, -IY, IY, 6.56, 6.70, "rfkl"); BL("girder", 9.64, 9.86, -IY-.02, IY+.02, 6.20, 6.78, "fk"); B.rail([(s*9.75, -IY+.1, 6.75), (s*9.75, IY-.1, 6.75)], 1.05, 3.0)      # walkway
    BL("hazard", 6.50, 7.05, -IY, IY, 0, .50, "bfk")                                                                                                                       # kerb
    BL("sheet", T0, T0+.32, -33.6, 33.6, 0, .92, "b"); BL("sheet", T1-.32, T1, -33.6, 33.6, 0, 1.02, "b"); [BL("sheet", T0+.1, T1-.1, y-.16, y+.16, 0, .97, "blr") for y in (-33.44, 33.44)]
    n, ys = 34, np.linspace(-33.4, 33.4, 35); xs = (T0+.28, 8.55, 9.35, T1-.28); h = [[.80+(rnd.uniform(.02, .34) if 0 < i < 3 and 0 < k < n else 0) for i in range(4)] for k in range(n+1)]; q = []      # restless surface
    for k in range(n):
        for i in range(3):
            c = [(s*xs[a], ys[b], h[b][a]) for a, b in ((i, k), (i+1, k), (i+1, k+1), (i, k+1))]; c = c if s > 0 else c[::-1]; q += [([c[0], c[1], c[2]], [(.5, .5)]*3), ([c[0], c[2], c[3]], [(.5, .5)]*3)]
    H.skin(q); B.rail([(s*7.3, -35.15, 0), (s*7.3, -33.59, 0), (s*10.2, -33.59, 0)], 1.0, 1.4); B.rail([(s*7.3, 35.15, 0), (s*7.3, 33.59, 0), (s*10.2, 33.59, 0)], 1.0, 1.4)
    for y in CR:
        for d in (-.75, .75): BL("ochre", 10.30, 10.62, y+d-.16, y+d+.16, 0, 9.95, "bt")                                   # yellow lattice column under each crane
        for z0, z1, k in ((1.6, 4.0, 1), (7.2, 9.4, -1)): B.beam("ochre", (s*10.46, y-.7*k, z0), (s*10.46, y+.7*k, z1), .12); B.beam("ochre", (s*10.46, y-.7, z0), (s*10.46, y+.7, z0), .12)
        BL("ochre", 10.50, 11.16, y-1.75, y+1.75, 10.46, 11.05, "b")                                                      # crane carriage
        B.turned("iron", [(.60, 2.2), (1.04, 3.2), (1.17, 3.2), (1.17, 3.42), (1.08, 3.42), (1.14, 4.55), (1.26, 4.55), (1.26, 4.78)], (s*8.98, y, 0), 10)      # ladle
        H.skin([([(s*8.98+1.2*cos(pi*(i+.5)/5), y+1.2*sin(pi*(i+.5)/5), 4.82) for i in range(10)], [(.5, .5)]*10)])
        for d in (-1, 1): B.block("iron", (s*8.98-.16, y+d*1.22-.07, 4.0), (s*8.98+.16, y+d*1.22+.07, 6.05), "b"); B.post("wire", s*8.98, y+d*.95, 5.95, 10.6, .07)
        B.block("girder", (s*8.98-.14, y-1.34, 5.80), (s*8.98+.14, y+1.34, 6.12), "")
# cranes across the lane, roof girders
for k, y in enumerate(CR):
    for d in (-1, 1): B.block("ochre", (-10.9, y+d-.24, 10.56), (10.9, y+d+.24, 11.75), "lr"); B.block("ochre", (-10.85, y+d-.40, 10.50), (10.85, y+d+.40, 10.62), "lr"); B.rail([(-10.7, y+d*1.2, 11.72), (10.7, y+d*1.2, 11.72)], .95, 3.1, mid=False)
    x = (3.6, -2.8, 2.2)[k]; B.block("iron", (x-.75, y-1.1, 10.9), (x+.75, y+1.1, 12.3), ""); B.block("ochre", (x-.34, y-.34, 9.95), (x+.34, y+.34, 10.95), ""); B.block("iron", (x-.10, y-.10, 9.6), (x+.10, y+.10, 10.0), "")
for y in [V0+TOOTH*i for i in range(7)]:
    for z in (16.9, 18.95): B.beam("girder", (-IX-.02, y, z), (IX+.02, y, z), .30, .32, "t")
    n = 6; xs = np.linspace(-11.2, 11.2, n+1)
    for i in range(n): B.beam("girder", (xs[i], y, 16.9 if i % 2 else 18.95), (xs[i+1], y, 18.95 if i % 2 else 16.9), .16, None, "t")
    for x in (-4.2, 4.2): L.block(None, (x-.34, y-.26, 16.62), (x+.34, y+.26, 16.78), "t")
free((B, H, L), 6.45, 9.5); finish(B, H, L); free((B, H, L), 6.45, 9.5); v = [len(p.f) for p in (B, H, L)]; print("BUILT lane free, hidden links too", v)
