# Tekko Yard car workshop after Maaz's picture: three gables, three open doors, a real garage behind them. All four sides are finished.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Tekko"))
from tekko import *
tekko_tones(tekko_sheet()); inside(); B, R, L = Plant("Body"), Plant("Rooms"), Plant("Lamps")
X, YF, YB = 19., -6.60, 6.90                                            # walls
BAY = 2*X/3; MIDS = (-BAY, 0., BAY); DOOR = 3.10                         # one bay per gable; half the door width
BASE, LINE, HEAD, BEAM, EAVE, PEAK, TOP = 1.30, 4.30, 5.60, 6.05, 7.50, 9.55, 10.64
GROUND = .10

class Face:
    """one side of the hall: u to the right seen from outside, out = metres in front of the wall"""
    MAP = {"front": dict(f="f", k="k", l="l", r="r"), "back": dict(f="k", k="f", l="r", r="l"), "right": dict(f="r", k="l", l="f", r="k"), "left": dict(f="l", k="r", l="k", r="f")}
    def __init__(self, n): self.n = n
    def at(self, u, o, z): return {"front": (u, YF-o, z), "back": (-u, YB+o, z), "right": (X+o, u, z), "left": (-X-o, -u, z)}[self.n]
    def wall(self, c, u0, u1, z0, z1, o=0, **k): B.skin([B.sheet(c, self.at(u0, o, 0)[:2], self.at(u1, o, 0)[:2], z0, z1, **k)])
    def box(self, c, u0, u1, o0, o1, z0, z1, skip="", part=None):
        p, q = self.at(u0, o0, z0), self.at(u1, o1, z1); (part or B).block(c, tuple(map(min, p, q)), tuple(map(max, p, q)), "".join(self.MAP[self.n].get(s, s) for s in skip))
    def window(self, u, w, on=True, z0=6.32, z1=7.18): self.box("girder", u-w/2-.10, u+w/2+.10, -.01, .09, z0-.10, z1+.10, "k"); self.wall("win" if on else "win_off", u-w/2, u+w/2, z0, z1, o=.095)
    def lamp(self, u, z, to=5.96): self.box("iron", u-.045, u+.045, -.01, .10, *sorted((z-.05, to)), "kbt"); self.box(None, u-.11, u+.11, .03, .24, z-.16, z+.17, "k", L)      # with its cable pipe
    def door(self, u, w=1.15, h=2.25): self.box("girder", u-w/2-.10, u+w/2+.10, -.01, .17, GROUND-.02, h+.10, "bk"); self.box("steelbare", u-w/2, u+w/2, .1, .19, GROUND, h, "bk")
    def pipe(self, pts, r=.11): n = len(B.uv); B.pipe("sheet", [self.at(u, .26, z) for u, z in pts], r, 6); B.uv[n:] = [B.uvs("steelbare", [0]*4, [0]*4) for _ in B.uv[n:]]
    def low(self, u0, u1, lamp=None):
        """wall between concrete foot and the level bar, with or without a lamp"""
        if lamp is None: self.wall("rust", u0, u1, BASE-.02, LINE)
        else: self.wall("rust_lamp", u0, u1, BASE-.02, LINE, mid=lamp-u0); self.lamp(lamp, 3.62)
F, K, Q, P = Face("front"), Face("back"), Face("right"), Face("left")
def tri(face, l, m, r, lamp=False):
    for a, b, t in ((l, m, (EAVE, PEAK)), (m, r, (PEAK, EAVE))): face.wall("rust_lamp" if lamp else "rust", a, b, EAVE-.02, PEAK, top=t, **({"mid": m-a} if lamp else {}))

# ================================================================ slab, front
B.block("concrete", (-21, -7.28, 0), (21, 7.28, GROUND), "b")
for i, c in enumerate(MIDS):
    a, b = c-BAY/2, c+BAY/2
    for s, u0, u1 in ((-1, a, c-DOOR), (1, c+DOOR, b)): F.low(u0, u1, c+s*(DOOR+1.15)); F.wall("rust", u0, u1, LINE, BEAM); F.box("girder", u0, u1, -.01, .08, LINE-.07, LINE+.07, "klr"); F.box("concrete", u0, u1, -.02, .13, 0, BASE, "bk")
    F.wall("rust", a, b, BEAM, EAVE); tri(F, a, c, b); F.box("girder", c-.62, c+.62, -.01, .10, 7.95, 8.85, "k"); F.wall("roofing", c-.52, c+.52, 8.03, 8.77, o=.105)      # louvre
    for s in (-1, 1):                                                   # door frame and yellow-black guards
        F.box("girder", *sorted((c+s*DOOR, c+s*(DOOR+.30))), -.32, .16, 0, HEAD+.02, "bt"); F.box("hazard", *sorted((c+s*(DOOR+.02), c+s*(DOOR+.36))), .10, .34, GROUND-.02, 1.15, "bk")
    F.box("sheet", c-DOOR-.3, c+DOOR+.3, -.32, .20, HEAD, BEAM-.05, "")    # rolled-up door
    if i != 1: [F.window(c+s*2.72, 4.5) for s in (-1, 1)]
F.box("girder", -4.35, 4.35, -.01, .20, 6.12, 7.42, "k")               # blank lit sign with three lamps over it
for u in (-2.8, 0, 2.8): F.wall("sheet_lamp", u-1.41, u+1.41, 6.21, 7.33, o=.205, mid=1.41, v=(.12, .97))
for u in (-2.8, 0, 2.8): B.beam("iron", F.at(u, -.02, 7.62), F.at(u, .56, 7.62), .10); F.box("iron", u-.22, u+.22, .40, .67, 7.50, 7.68, ""); F.box(None, u-.17, u+.17, .44, .63, 7.40, 7.52, "t", L)
# ================================================================ back
for i, c in enumerate(MIDS):
    a, b = c-BAY/2, c+BAY/2
    K.low(a, c, (None, a+3.1, None)[i]); K.low(c, b, (b-3.1, None, c+3.1)[i]); tri(K, a, c, b, True); K.lamp(c, 8.85, 7.5)
    for u0, u1 in ((a, c), (c, b)): K.wall("rust", u0, u1, LINE, BEAM); K.wall("rust", u0, u1, BEAM, EAVE)
    K.box("girder", c-.17, c+.17, -.01, .16, BASE, EAVE, "bkt")
    for s in (-1, 1): K.window(c+s*3.1, 4.5, (i, s) not in ((0, -1), (2, 1)))
K.box("concrete", -X, X, -.02, .13, 0, BASE, "bk"); K.door(-16.2); K.door(9.3)
K.pipe([(-10.9, 6.9), (-10.9, 5.35), (-7.0, 5.35), (-7.0, .05)]); K.pipe([(-17.6, 4.75), (-9.8, 4.75), (-9.8, .05)]); K.pipe([(5.6, 7.3), (5.6, .05)]); K.pipe([(1.2, 3.35), (4.9, 3.35), (4.9, .05)])
K.box("sheet", 14.9, 16.0, -.01, .36, 4.55, 5.35, "k"); B.skin([([K.at(u, .365, z) for u, z in ((15.0, 4.63), (15.62, 4.63), (15.62, 5.27), (15.0, 5.27))], B.uvs("hollow", [0]*4, [0]*4))]); K.box("iron", 17.1, 17.6, -.01, .20, 1.35, 2.25, "k")
# ================================================================ the two ends
W = YB-YF
for f, s in ((Q, 1), (P, -1)):
    a, b = (YF, YB) if s > 0 else (-YB, -YF); T = [a+W*i/3 for i in range(4)]; back = lambda y: s*y      # u of a place y metres to the back
    for i in range(3):
        m = (T[i]+T[i+1])/2; f.low(T[i], T[i+1], m if i != 1 else None); f.wall("rust", T[i], T[i+1], LINE, BEAM); f.wall("rust", T[i], T[i+1], BEAM, EAVE); f.window(m, 3.6)
        if i: f.box("girder", T[i]-.17, T[i]+.17, -.01, .16, BASE, EAVE, "bkt")
    f.box("concrete", a, b, -.02, .13, 0, BASE, "bk"); f.door(back(4.75)); f.door(back(-4.9)); f.box("girder", a-.1, b+.1, -.01, .20, EAVE-.18, EAVE+.10, "k")
    # platform half way up, ladder with a cage to the roof
    y0, y1, z = 1.6, 6.3, 4.75; u0, u1 = sorted((back(y0), back(y1))); f.box("girder", u0, u1, -.01, 1.72, z-.16, z, "k")
    e = lambda y, o: f.at(back(y), o, z); B.rail([e(y0, .1), e(y0, 1.68), e(y1, 1.68), e(y1, .1)], 1.05, 2.4)
    for y in (y0+.2, y1-.2): B.beam("girder", f.at(back(y), 1.6, z-.12), f.at(back(y), .02, z-1.5), .12)
    y = .95
    for d in (-.28, .28): B.beam("ochre", f.at(back(y+d), .30, GROUND-.02), f.at(back(y+d), .30, 8.65), .07)
    for i in range(18): f.box("ochre", *sorted((back(y-.28), back(y+.28))), .27, .33, .5+.45*i, .55+.45*i, "lrkb")
    for h in (5.7, 7.15, 8.6):
        c = [f.at(back(y+d), o, h) for d, o in ((-.28, .30), (-.34, .95), (.34, .95), (.28, .30))]; [B.beam("ochre", p, q, .05, .07, "") for p, q in zip(c, c[1:])]
    for d, o in ((-.34, .95), (0, .95), (.34, .95)): B.beam("ochre", f.at(back(y+d), o, 5.65), f.at(back(y+d), o, 8.65), .05)
    for h in (GROUND+1.5, 7.2): f.box("ochre", *sorted((back(y-.28), back(y+.28))), -.01, .3, h, h+.06, "k")
    B.rail([f.at(a+.1, -.10, EAVE+.05), f.at(b-.1, -.10, EAVE+.05)], .95, 2.3)      # railing along the edge of the roof
# ================================================================ steel frame, level beams, roof
for f in (F, K):
    for u in (-X, -BAY/2, BAY/2, X):
        o = .26; f.box("girder", max(u-.26, -X-.14), min(u+.26, X+.14), -.06, o, 0, EAVE+.12, "bk"); f.box("concrete", max(u-.42, -X-.2), min(u+.42, X+.2), -.06, o+.10, 0, BASE+.12, "bk")
    f.box("girder", -X, X, -.01, .20, EAVE-.12, EAVE+.10, "klr"); f.box("girder", -X, X, -.01, .17, BEAM-.12, BEAM+.12, "klr")
K.box("girder", -X, X, -.01, .08, LINE-.07, LINE+.07, "klr"); [f.box("girder", f.at(0, 0, 0)[0]*0+a, b, -.01, .08, LINE-.07, LINE+.07, "klr") or f.box("girder", a, b, -.01, .17, BEAM-.12, BEAM+.12, "klr") for f, a, b in ((Q, YF, YB), (P, -YB, -YF))]
Y0, Y1 = YF-.28, YB+.28; roof = lambda x: PEAK-(PEAK-EAVE)*min(abs(x-c) for c in MIDS)/(BAY/2)+.12
for i, c in enumerate(MIDS):
    l, r = c-BAY/2-(.25 if i == 0 else 0), c+BAY/2+(.25 if i == 2 else 0); zl, zr = roof(l) if i else roof(-X)-.08, roof(r) if i < 2 else roof(X)-.08
    B.skin([B.slope("roofing", ((l, Y1, zl), (l, Y0, zl), (c, Y0, PEAK+.12), (c, Y1, PEAK+.12))), B.slope("roofing", ((r, Y0, zr), (r, Y1, zr), (c, Y1, PEAK+.12), (c, Y0, PEAK+.12)))])
    for y in (Y0+.09, Y1-.09): B.beam("girder", (l, y, zl-.06), (c, y, PEAK+.06), .22, .30); B.beam("girder", (c, y, PEAK+.06), (r, y, zr-.06), .22, .30); B.block("beacon", (c-.11, y-.11, PEAK+.12), (c+.11, y+.11, PEAK+.40), "b")
    B.beam("girder", (c, Y0, PEAK+.14), (c, Y1, PEAK+.14), .34, .14)
for x in (-BAY/2, BAY/2):                                               # railings over the two valleys
    for y in (Y0+.16, Y1-.16): B.rail([(x-1.5, y, EAVE+.30), (x+1.5, y, EAVE+.30)], .85, 3.)
for x, y in ((-10.5, 3.2), (-14.4, 3.2), (10.2, 3.2), (14.4, 3.2), (-10.5, -3.1), (2.2, -3.1), (14.4, -3.1)):      # skylights
    a, b, h = x-.90, x+.90, .10; p = [(a, y-.9), (b, y-.9), (b, y+.9), (a, y+.9)]; B.skin([([(*c, roof(c[0])+h) for c in p], B.slope("win", [(*c, 0) for c in p])[1])]+[([(*c, roof(c[0])-.03), (*d, roof(d[0])-.03), (*d, roof(d[0])+h), (*c, roof(c[0])+h)], B.uvs("girder", [0, 1, 1, 0], [0, 0, .1, .1])) for c, d in zip(p, p[1:]+p[:1])])
def lid(r, z): B.skin([([(x+r*cos(pi*(j-.5)/4-pi/2), y+r*sin(pi*(j-.5)/4-pi/2), z) for j in range(8)], B.uvs("sheet", [0, 1, 1, 0, 0, 1, 1, 0], [0]*8))])
for x, y in ((-15.7, -3.4), (-9.0, 0.), (-3., -3.4), (9.4, 2.9)): B.block("sheet", (x-.38, y-.38, roof(x)-.3), (x+.38, y+.38, 10.0), "bt"); B.turned("sheet", [(.62, 9.92), (.62, 10.18), (.34, TOP)], (x, y, 0), 8)      # roof vents
for x, y in ((2.7, 1.6), (15.5, -2.6), (-15.9, 2.6)): B.drum([(.22, roof(x)-.2), (.22, 10.32, "sheet"), (.34, 10.33, "sheet"), (.34, 10.52, "sheet")], 8, (x, y)); lid(.34, 10.515)
for x in (-X+.05, X-.05):
    for y in (YF+.1, YB-.1): B.post("girder", x, y, EAVE-.05, 9.35, .12); B.block("iron", (x-.17, y-.17, 9.3), (x+.17, y+.17, 9.42), ""); B.block("beacon", (x-.13, y-.13, 9.42), (x+.13, y+.13, 9.86), "b")
for x in (-X-.32, X+.32): B.beam("iron", (x, YF+.35, GROUND-.02), (x, YF+.35, EAVE), .16)

# ================================================================ inside: one garage behind the three doors
IX, I0, I1, CE = X-.30, YF+.32, 3.60, 7.20
w = []                                                                  # worn walls, lit from above
for a, b in [((-IX+2*IX*i/6, I1), (-IX+2*IX*(i+1)/6, I1)) for i in range(6)]+[((-IX, I0), (-IX, I1)), ((IX, I1), (IX, I0))]:
    m = (Vector(b)-Vector(a)).length/2; w += [B.sheet("sheet_lamp", a, b, 0, 4.15, mid=m), B.sheet("sheet_lamp", a, b, 4.15, CE+.02, mid=m)]
B.skin(w); R.skin([([(-IX, I0, GROUND+.012), (IX, I0, GROUND+.012), (IX, I1, GROUND+.012), (-IX, I1, GROUND+.012)], R.uvs("grey", [0]*4, [0]*4))])
B.skin([B.slope("roofing", ((-IX, I1, CE), (IX, I1, CE), (IX, I0, CE), (-IX, I0, CE)))]+[B.sheet("sheet", (b, I0), (a, I0), z0, z1) for a, b, z0, z1 in [(c-BAY/2-(0 if i == 0 else 0), c-DOOR-.25, GROUND, HEAD) for i, c in enumerate(MIDS)]+[(c+DOOR+.25, c+BAY/2, GROUND, HEAD) for c in MIDS]+[(-X, X, HEAD, CE)]])
for s in (-1, 1): B.block("girder", *sorted(((s*(IX-.12), I0, 4.05), (s*(X+.0), I1, 4.25))) if s < 0 else ((IX-.12, I0, 4.05), (X, I1, 4.25)), "fk"+("l" if s < 0 else "r"))
for x in (-IX+.1, -BAY/2, BAY/2, IX-.1): B.block("girder", (x-.17, I1-.22, 0), (x+.17, I1+.06, CE+.01), "btk")
B.block("girder", (-IX, I1-.12, 4.05), (IX, I1+.06, 4.25), "klr")
for y in (-3.4, 1.4):                                                   # roof trusses
    for z in (6.0, 7.0): B.beam("girder", (-X-.006, y, z), (X+.006, y, z), .16, .20, "t" if z > 6.5 else "")
    n = 12; xs = np.linspace(-IX, IX, n+1); [B.beam("girder", (xs[i], y, 6.0 if i % 2 else 7.0), (xs[i+1], y, 7.0 if i % 2 else 6.0), .10, None, "t") for i in range(n)]
for c in MIDS:
    for y in (-3.4, 1.4): B.block("iron", (c-1.2, y-.15, 5.82), (c+1.2, y+.15, 5.94), "t"); L.block(None, (c-1.1, y-.09, 5.74), (c+1.1, y+.09, 5.84), "t")
G0 = GROUND
def bx(c, x0, x1, y0, y1, z0, z1, skip="b"): R.block(c, (x0, y0, G0+z0), (x1, y1, G0+z1), skip)
def flat(c, x0, x1, z0, z1, y): return ([(x0, y, G0+z0), (x1, y, G0+z0), (x1, y, G0+z1), (x0, y, G0+z1)], R.uvs(c, [0]*4, [0]*4))
def tools(x0, x1, z0, z1, seed):
    """board with tools on the back wall"""
    bx("grey", x0, x1, I1-.06, I1+.02, z0, z1, "k"); r = np.random.RandomState(seed); y = I1-.066; q = []; add = lambda *a: q.append(flat(*a, y))
    for z in np.arange(z0+.42, z1-.5, .72):
        x = x0+.28
        while x < x1-.35:
            k = r.randint(5); h = r.uniform(.38, .56); c = ("dark", "black", "red", "dark", "blue")[r.randint(5)]
            if k == 0: add(c, x, x+.07, z, z+h); add("black", x-.12, x+.19, z+h, z+h+.11)            # hammer
            elif k == 1: add("black", x, x+.08, z, z+h); add("black", x-.06, x+.14, z+h-.03, z+h+.10)    # spanner
            elif k == 2: add(c, x-.05, x+.27, z+.10, z+h)
            elif k == 3: add("dark", x-.02, x+.40, z+.22, z+.30); add(c, x-.02, x+.10, z+.10, z+.42)      # saw
            else: add("silver", x, x+.05, z, z+h*.6); add(c, x-.03, x+.08, z+h*.55, z+h+.05)             # screwdriver
            x += r.uniform(.40, .56)
    R.skin(q)
def bench(x0, x1, y=I1-.75):
    bx("wood", x0, x1, y, I1-.02, .86, .95, ""); [bx("dark", x-.05, x+.05, y+.05, I1-.1, 0, .88, "bt") for x in (x0+.1, x1-.1)]; bx("dark", x0+.1, x1-.1, y+.12, I1-.1, .25, .30, "")
    w = min(1.1, (x1-x0)*.35); bx("red", x0+.35, x0+.35+w, y+.04, I1-.08, 0, .87, "bt"); R.skin([flat("silver", x0+.42, x0+.28+w, z, z+.05, y+.034) for z in (.25, .48, .70)])
def cabinet(x, y, c="red", w=.75, h=1.05, s=.5): bx(c, x-w/2, x+w/2, y, y+s, 0, h); R.skin([flat("silver", x-w/2+.07, x+w/2-.07, z, z+.04, y-.006) for z in np.arange(.28, h-.05, .24)])
def tyre(x, y, z, r=.36, w=.26, n=8):
    """standing tyre, looks to the front"""
    p = lambda q, y: [(x+q*cos(2*pi*(i+.5)/n), y, G0+z+q*sin(2*pi*(i+.5)/n)) for i in range(n)]; a, b, c = p(r, y), p(r, y+w), p(r*.55, y-.02); u = R.uvs("tyre", [0]*4, [0]*4)
    R.skin([([b[i], b[(i+1) % n], a[(i+1) % n], a[i]][::-1], u) for i in range(n//2)]+[([a[i], a[(i+1) % n], c[(i+1) % n], c[i]], u) for i in range(n)]+[(c, R.uvs("rim", [0]*n, [0]*n))])
def rack(x0, x1, rows=(.42, 1.32, 2.22), y=I1-.62):
    for x in (x0, x1): bx("black", x-.04, x+.04, y, I1-.05, 0, rows[-1]+.35, "bt")
    for z in rows:
        bx("black", x0, x1, y+.04, I1-.10, z-.40, z-.32, "k" if z > .5 else "kb"); k = int((x1-x0-.1)/.76); [tyre(x0+(x1-x0)*(i+.5)/k, y+.12, z) for i in range(k)]
def lathe(c, top, x, y, rows, n=8):
    """round thing in one flat colour with a flat top"""
    g = [R.circle(q, G0+z, n, (x, y)) for q, z in rows]; R.grid(g, lambda i, j: R.uvs(c, [0]*4, [0]*4)); R.skin([(g[-1], R.uvs(top, [0]*n, [0]*n))])
def stack(x, y, k): lathe("tyre", "black", x, y, [(q, .24*i+h) for i in range(k) for q, h in ((.29, 0), (.39, .12))]+[(.29, .24*k)])
def barrel(x, y, c): lathe(c, "dark", x, y, [(.30, 0), (.30, .90)])
def shelf(x0, x1, h=2.3):
    y = I1-.5; bx("dark", x0-.06, x1+.06, y, I1+.01, 0, h+.08, "bk"); n = max(1, round((x1-x0)/1.5)); [R.picture("goods", [(x0+(x1-x0)*(i+q)/n, y-.006, G0+z) for q, z in ((0, .1), (1, .1), (1, h), (0, h))]) for i in range(n)]
def lift(c, y):
    """car lift with two blue posts"""
    for s in (-1, 1):
        x = c+s*1.95; a, b = sorted((x, x+s*.34)); bx("blue", a, b, y-.20, y+.20, 0, 3.9); bx("blue", a-.16, b+.16, y-.42, y+.42, 0, .07); i, j = sorted((x-s*.12, x+s*.05)); bx("dark", i, j, y-.26, y+.26, .22, .78, "")
        for d in (-1, 1): R.beam("blue", (x-s*.05, y+d*.12, G0+.32), (x-s*1.0, y+d*1.15, G0+.32), .15, .12); bx("black", x-s*.95-.11, x-s*.95+.11, y+d*1.10-.11, y+d*1.10+.11, .24, .47)
        bx("yellow", a-.006, b+.006, y-.206, y+.206, 1.45, 1.62, "bt")
    bx("grey", c+1.98, c+2.26, y-.46, y-.18, 1.7, 2.3, "")
def high(x0, x1, k):
    """shelf high on the wall with boxes and cans"""
    bx("wood", x0, x1, I1-.50, I1+.01, 3.10, 3.18, ""); n = int((x1-x0)/.62)
    for i in range(n): x = x0+(x1-x0)*(i+.5)/n; h = (.42, .30, .52, .36)[(i+k) % 4]; bx(("cognac", "red", "grey", "blue", "green")[(i*2+k) % 5], x-.22, x+.22, I1-.42, I1-.08, 3.16, 3.16+h, "bk")
l, m, r = MIDS
rack(l-3.0, l-.6); tools(l-.1, l+2.9, .92, 3.12, 1); bench(l-.1, l+2.9); high(l-.1, l+2.9, 0); lift(l, -1.3); cabinet(l+3.5, I1-.62, "red", .8, 1.35); cabinet(l-3.6, I1-.62, "blue", .8, 1.3); barrel(l+4.4, I1-.5, "blue"); barrel(l+5.1, I1-.6, "red"); stack(l-4.6, I1-.7, 4)
shelf(m-4.6, m-2.9, 2.7); tools(m-2.5, m+2.5, .92, 3.12, 2); bench(m-2.5, m+.1); bench(m+.2, m+2.5); high(m-2.5, m+2.5, 1); cabinet(m+3.05, I1-.62, "red", .85, 1.45); stack(m+4.0, I1-.6, 5); barrel(m-5.2, I1-.5, "green"); barrel(m+4.9, I1-.6, "blue")
tools(r-2.9, r+.2, .92, 3.12, 3); bench(r-2.9, r+.2); high(r-2.9, r+.2, 2); lift(r, -1.3); rack(r+.7, r+3.1); cabinet(r-3.5, I1-.62, "red", .8, 1.35); barrel(r+3.7, I1-.5, "red"); stack(r+4.7, I1-.7, 3); shelf(r-5.6, r-4.1, 2.7)
for c in MIDS:                                                          # yellow lines on the floor
    for s in (-1, 1): bx("yellow", c+s*2.75-.07, c+s*2.75+.07, I0+.1, 1.6, 0, .022)
finish(B, R, L); print("BUILT parts", [sum(len(f)-2 for f in p.f) for p in (B, R, L)])
for p in (B, R, L):                                                     # the three doors stay free: 6.20 x 5.60, from the street to behind the frame
    for f in p.f:
        q = [p.v[i] for i in f]
        for c in MIDS: assert max(v.y for v in q) > I0+.12 or max(v.z for v in q) <= GROUND+.03 or min(v.z for v in q) >= HEAD-.001 or max(v.x for v in q) <= c-DOOR+.006 or min(v.x for v in q) >= c+DOOR-.006, "%s stands in a door: %s" % (p.name, q)
