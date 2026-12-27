# Nishi tuning garage after Maaz's picture: corrugated walls on a concrete base, gable roof, two open doors, a real workshop behind them. All four sides are finished.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Nishi"))
from nishi import *
nishi_sheet((("Teal", {"corr_red": "corr_teal"}), ("Ochre", {"corr_red": "corr_ochre"}))); inside(); B, R, L = Plant("Body"), Plant("Rooms"), Plant("Lamps")
X, YF, YB = 5.55, -4.00, 4.23; H = House(B, -X, X, YF, YB)
G0, BASE, SEAM, RIDGE, RX = .10, 1.36, 3.10, 6.64, 5.86; RF, RK = YF-.16, YB+.15     # floor, top of the concrete, joint of the sheets, roof ridge, half roof width, its front and back
roof = lambda x: RIDGE-abs(x)*.284                                      # top of the roof
DOORS, DW, HEAD = (-2.47, 2.47), 2.10, G0+3.64                          # middle and half width of the two doors: 4.20 x 3.64 free
TOPZ = HEAD+.28                                                         # top of the rolled-up door
# ================================================================ slab, front
B.block("concrete", (-6.30, -4.90, 0), (6.30, 4.90, G0))
eave = roof(X)-.08; cut = sorted([-X, X, 0]+[c+s*(DW+.05) for c in DOORS for s in (-1, 1)])
for a, b in ((-X, cut[1]), (cut[2], cut[4]), (cut[5], X)): H.wall("f", "corr_red", a, b, BASE-.02, SEAM); H.wall("f", "corr_red", a, b, SEAM, TOPZ+.05); H.box("f", "concrete", a, b, -.10, .06, 0, BASE, "b")
for a, b in ((-X, 0), (0, X)): H.wall("f", "corr_red", a, b, TOPZ+.05, RIDGE, top=(roof(a)-.06, roof(b)-.06))
for c in DOORS:
    for s in (-1, 1): H.box("f", "frame", *sorted((c+s*DW, c+s*(DW+.17))), -.28, .10, 0, TOPZ+.14, "b")
    H.box("f", "frame", c-DW, c+DW, -.28, .10, TOPZ, TOPZ+.14, "lr"); B.skin([B.sheet("roller", H.at("f", c-DW, -.12, 0)[:2], H.at("f", c+DW, -.12, 0)[:2], HEAD+.10, TOPZ, v=(.0, .5)), B.sheet("roller", H.at("f", c+DW, -.24, 0)[:2], H.at("f", c-DW, -.24, 0)[:2], HEAD+.10, TOPZ, v=(.0, .5))])
    H.box("f", "zinc", c-DW, c+DW, -.25, -.08, HEAD, HEAD+.12, "lr"); H.box("f", "iron", c-.20, c+.20, -.09, -.04, HEAD+.04, HEAD+.08, "w")
H.box("f", "wooddark", -2.17, 2.17, -.01, .10, 4.44, 5.44, "w"); B.skin([B.sheet("signface", H.at("f", -2.09, .104, 0)[:2], H.at("f", 2.09, .104, 0)[:2], 4.52, 5.36)]); H.lamp("f", 0, 5.72, .46)
# ================================================================ back and sides
for a, b in ((-X, 0), (0, X)): H.wall("k", "corr_red", a, b, BASE-.02, SEAM); H.wall("k", "corr_red", a, b, SEAM, 4.90); H.wall("k", "corr_red", a, b, 4.90, RIDGE, top=(roof(a)-.06, roof(b)-.06))
H.box("k", "concrete", -X, X, -.10, .06, 0, BASE, "b")
for f in "lr": m = (YF+YB)/2; [(H.wall(f, "corr_red", a, b, BASE-.02, SEAM), H.wall(f, "corr_red", a, b, SEAM, roof(X)-.04)) for a, b in ((YF, m), (m, YB))]; H.box(f, "concrete", YF-.06, YB+.06, -.10, .06, 0, BASE, "b")
H.louvre("k", 4.35, 4.03); H.meter("k", 4.25, 1.50, .56, .72); H.ac("k", -2.62, 3.62); H.ac("k", -4.10, 3.62)
for d in (0, .13): H.pipe("k", [(3.99, 1.72+d), (3.36-d, 1.72+d), (3.36-d, 4.00+d), (-2.15, 4.00+d)]); H.pipe("k", [(4.16+d*1.4, .05), (4.16+d*1.4, 1.52)])
H.pipe("k", [(-3.1, 3.85), (-3.62, 3.85)]); 
for a in (2.2, .4, -1.3): H.box("k", "steel_dk", a-.03, a+.03, -.01, .15, 3.93, 4.20, "w")
H.louvre("l", 3.00, 4.03, .72); H.ac("l", -2.64, 3.62); H.meter("l", -1.74, 1.58); H.meter("l", -2.54, 1.66, .28, .46)
for d in (0, .13): H.pipe("l", [(3.75, 3.20+d), (-1.12-d, 3.20+d), (-1.12-d, 3.86+d), (-2.15, 3.86+d)])
H.pipe("l", [(-1.66, .05), (-1.66, 1.60)]); H.pipe("l", [(-1.66, 2.18), (-1.66, 3.92)], .03); H.pipe("l", [(-2.54, .05), (-2.54, 1.68)], .035)
for a in (2.3, .8, -.6): H.box("l", "steel_dk", a-.03, a+.03, -.01, .15, 3.14, 3.40, "w")
H.box("r", "frame", -3.09, -1.75, -.01, .12, G0-.02, 2.62, "wb"); H.box("r", "doorgrey", -2.97, -1.87, .10, .135, G0, 2.50, "wb"); H.box("r", "iron", -2.10, -1.96, .13, .20, 1.22, 1.28, "w"); H.lamp("r", -2.42, 2.90, .36)
H.ac("r", 2.39, G0+.12, 1.12, .86, .42, .12, False); [H.box("r", "iron", 2.39+s*.38-.05, 2.39+s*.38+.05, .12, .54, G0-.01, G0+.14, "b") for s in (-1, 1)]
for d in (0, .12): H.pipe("r", [(2.90, .55+d), (3.20+d, .55+d), (3.20+d, 2.72), ], .04)
H.box("r", "steel_dk", 3.12, 3.40, -.01, .16, 2.68, 2.80, "w"); H.louvre("r", 3.00, 4.03, .72)
# ================================================================ roof
for s in (-1, 1):
    xs = (s*RX, s*RX*.5, 0)
    for a, b in zip(xs, xs[1:]): p = [(a, RK if s < 0 else RF, roof(a)), (a, RF if s < 0 else RK, roof(a)), (b, RF if s < 0 else RK, roof(b)), (b, RK if s < 0 else RF, roof(b))]; B.skin([B.slope("roofing", p)])
    p = [(s*RX, RF, roof(RX)-.12), (s*RX, RK, roof(RX)-.12), (0, RK, RIDGE-.12), (0, RF, RIDGE-.12)]; B.skin([B.slope("roofing", p if s < 0 else [p[1], p[0], p[3], p[2]])])      # seen from inside
    for y in (RF, RK): B.beam("frame", (s*(RX+.02), y, roof(RX)-.05), (-s*.036, y, RIDGE-.04), .10, .24)
    B.block("steel_dk", (min(s*RX, s*(RX+.16)), RF-.05, roof(RX)-.17), (max(s*RX, s*(RX+.16)), RK+.05, roof(RX)+.0), "")      # gutter
    tube(B, "zinc", [(s*(RX+.08), 3.86, roof(RX)-.15), (s*(RX+.08), 3.86, 4.55), (s*(X+.13), 3.86, 4.22), (s*(X+.13), 3.86, .46), (s*(X+.30), 3.86, .24)], .07, 6)
    for z in (1.7, 3.0): H.box("l" if s < 0 else "r", "steel_dk", 3.76, 3.96, -.01, .20, z, z+.06, "w")
B.beam("frame", (0, RF-.05, RIDGE), (0, RK+.05, RIDGE), .36, .16)
for x, y in ((-3.05, -2.05), (3.05, 2.05)): z = roof(x); B.block("zinc", (x-.25, y-.25, z-.12), (x+.25, y+.25, z+.13)); lathe(B, "zinc", [(.15, z), (.15, z+.44)], (x, y)); lathe(B, "zinc", [(.12, z+.38), (.25, z+.52), (.25, z+.70), (.10, z+.84)], (x, y), 8, "zinc")
for x, y in ((-3.05, 2.2), (3.05, -2.2)):                               # roof hatches
    p = [(x-.45, y-.45), (x+.45, y-.45), (x+.45, y+.45), (x-.45, y+.45)]; t = [(*c, roof(c[0])+.13) for c in p]; f = [(*c, roof(c[0])-.05) for c in p]; B.skin([flat(B, "zinc", t)]+[flat(B, "steel_dk", [f[i], f[(i+1) % 4], t[(i+1) % 4], t[i]]) for i in range(4)])

# ================================================================ inside: one workshop behind both doors
IX, I0, I1, CE = X-.25, YF+.27, YB-.25, roof(X-.25)-.13
low = lambda a, b, top=None: B.sheet("shop", a, b, G0-.02, CE, top=top)
B.skin([low((-IX, I1), (0, I1)), low((0, I1), (IX, I1)), low((-IX, I0), (-IX, I1)), low((IX, I1), (IX, I0))])
B.skin([B.sheet("shop", (b, I0), (a, I0), z0, CE, v=(z0/CE, 1)) for a, b, z0 in ((-IX, DOORS[0]-DW-.05, G0-.02), (DOORS[0]+DW+.05, DOORS[1]-DW-.05, G0-.02), (DOORS[1]+DW+.05, IX, G0-.02), (DOORS[0]-DW-.05, DOORS[0]+DW+.05, TOPZ+.05), (DOORS[1]-DW-.05, DOORS[1]+DW+.05, TOPZ+.05))])
B.block("shop", (-IX-.02, I1+.01, G0-.02), (IX+.02, I1+.12, CE), "b"); B.block("shop", (-IX-.12, I0, G0-.02), (-IX-.01, I1, CE), "b")      # the wall itself, things hang on it
for y, d in ((I1, 1), (I0, -1)):                                        # gables from inside
    for a, b in (((-IX, y), (0, y)), ((0, y), (IX, y))): p = (a, b) if d > 0 else (b, a); B.skin([B.sheet("roofing", *p, CE, RIDGE-.12, top=(roof(p[0][0])-.12, roof(p[1][0])-.12))])
ys = np.linspace(I0, I1, 5); B.skin([B.slope("slab_in", ((-IX, a, G0+.003), (IX, a, G0+.003), (IX, b, G0+.003), (-IX, b, G0+.003)) if i % 2 else ((IX, b, G0+.003), (-IX, b, G0+.003), (-IX, a, G0+.003), (IX, a, G0+.003))) for i, (a, b) in enumerate(zip(ys, ys[1:]))])
for y in (-1.45, 1.35, I1-.09):                                         # red steel frames
    B.beam("beam_red", (-IX-.02, y, CE-.10), (IX+.02, y, CE-.10), .16, .22)
    for s in (-1, 1): B.block("beam_red", (min(s*IX, s*(IX-.18)), y-.09, G0-.02), (max(s*(IX+.02), s*(IX-.18)), y+.09, CE), "bt"); B.beam("beam_red", (s*2.6, y, CE-.10), (s*2.6, y, roof(2.6)-.10), .12); B.beam("beam_red", (s*2.6, y, CE-.10), (0, y, RIDGE-.20), .12)
for x in (-2.6, 2.6): B.beam("beam_red", (x, I0, roof(x)-.20), (x, I1, roof(x)-.20), .12, .16)
for c in DOORS:                                                         # tube lamps on two chains
    for y, z, w in ((-1.45, 3.94, .75), (1.35, 3.94, .75), (I1-.16, 3.12, .70)):
        R.block("dark", (c-w-.05, y-.09, z+.06), (c+w+.05, y+.09, z+.14), ""); L.block(None, (c-w, y-.05, z), (c+w, y+.05, z+.08), "t")
        for s in (-1, 1): R.beam("black", (c+s*w*.8, y, z+.10), (c+s*w*.8, y, CE-.10), .022)
FL = G0+.006
def bx(c, x0, x1, y0, y1, z0, z1, skip="b"): R.block(c, (x0, y0, FL+z0-(.03 if z0 == 0 else 0)), (x1, y1, FL+z1), skip)
def fr(x0, x1, y, rows, c): R.skin([flat(R, c, [(x0, y, FL+z0), (x1, y, FL+z0), (x1, y, FL+z1), (x0, y, FL+z1)]) for z0, z1 in rows])
def chest(x0, x1, c, h=1.0, d=.55, n=4, y1=I1+.02):
    """tool chest with drawers"""
    y = y1-d; bx(c, x0, x1, y, y1, .10, h); bx("black", x0+.05, x1-.05, y+.05, y1-.05, 0, .12, "bt"); [fr(x0+.08, x1-.08, y-.006, ((z+.13, z+.17),), "silver") for z in np.linspace(.16, h-.24, n)]
def board(x0, x1, z0, z1, seed):
    """tool wall: wooden board with hanging tools"""
    B.block("woodlight", (x0, I1-.05, FL+z0), (x1, I1+.02, FL+z1), "k"); r = np.random.RandomState(seed); y = I1-.056; q = []; add = lambda c, a, b, c0, c1: q.append(flat(B, c, [(a, y, FL+c0), (b, y, FL+c0), (b, y, FL+c1), (a, y, FL+c1)]))
    for z in (z0+.12, z0+.12+(z1-z0)*.5):
        x = x0+.14
        while x < x1-.30:
            k = r.randint(4); h = r.uniform(.30, .46)
            if k == 0: add("steel_dk", x, x+.05, z, z+h); add("paint_black", x-.08, x+.13, z+h-.01, z+h+.07)
            elif k == 1: add("paint_silver", x, x+.055, z, z+h); add("paint_silver", x-.04, x+.095, z+h-.05, z+h+.04)
            elif k == 2: add("paint_black", x-.01, x+.17, z+.12, z+h)
            else: add("paint_silver", x+.01, x+.04, z, z+h*.6); add("paint_red", x-.01, x+.06, z+h*.55, z+h)
            x += r.uniform(.24, .34)
    B.skin(q)
def tyre(x, y, z, r=.34, w=.24, n=14):
    p = lambda q, y: [(x+q*cos(2*pi*(i+.5)/n), y, FL+z+q*sin(2*pi*(i+.5)/n)) for i in range(n)]; a, b, c = p(r, y), p(r, y+w), p(r*.58, y-.02); u = R.uvs("tyre", *F0(4))
    R.skin([([b[i], b[(i+1) % n], a[(i+1) % n], a[i]][::-1], u) for i in range(n)]+[([a[i], a[(i+1) % n], c[(i+1) % n], c[i]], u) for i in range(n)]+[flat(R, "black", c)])
def stack(x, y, k): lathe(R, "tyre", [(q, FL+.23*i+h) for i in range(k) for q, h in ((.28, .0 if i else -.03), (.36, .06), (.36, .17))]+[(.27, FL+.23*k)], (x, y), 12, "black")
def barrel(x, y, c): lathe(R, c, [(.28, FL-.02), (.28, FL+.86)], (x, y), 9, "dark")
def lift(c, y):
    """two-post car lift: blue posts, yellow arms folded along the car"""
    for s in (-1, 1):
        x = c+s*1.58; a, b = sorted((x, x+s*.30)); bx("blue", a, b, y-.17, y+.17, 0, 3.05, "b"); bx("blue", a-.10, b+.10, y-.34, y+.34, 0, .05); i, j = sorted((x-s*.10, x+s*.04)); bx("yellow", i, j, y-.21, y+.21, .16, .92, "")
        for d in (-1, 1): R.beam("yellow", (x-s*.03, y+d*.10, FL+.24), (x-s*.38, y+d*.95, FL+.24), .12, .10); lathe(R, "black", [(.09, FL+.20), (.09, FL+.36)], (x-s*.37, y+d*.92), 6, "black")
    bx("grey", c+1.56, c+1.58+.32, y-.36, y-.16, 1.35, 1.85, "")
def engine(x, y):
    """engine on a red stand"""
    for s in (-1, 1): R.beam("red", (x+s*.10, y+.42, FL+.10), (x+s*.42, y-.55, FL+.10), .09); bx("black", x+s*.42-.05, x+s*.42+.05, y-.60, y-.50, 0, .10); bx("black", x+s*.34-.05, x+s*.34+.05, y+.42, y+.52, 0, .10)
    R.beam("red", (x-.40, y+.46, FL+.12), (x+.40, y+.46, FL+.12), .09); R.beam("red", (x, y+.46, FL+.08), (x, y+.40, FL+1.02), .11); bx("red", x-.17, x+.17, y+.28, y+.38, .72, 1.04, "")
    bx("grey", x-.24, x+.24, y-.42, y+.30, .62, 1.00, ""); bx("dark", x-.17, x+.17, y-.36, y+.24, .50, .64, "t")
    for s in (-1, 1): R.beam("silver", (x+s*.20, y-.38, FL+1.02), (x+s*.20, y+.26, FL+1.02), .20, .18); [bx("black", x+s*.34-.06, x+s*.34+.06, y-.30+.2*i, y-.20+.2*i, .72, .96, "") for i in range(3)]
    bx("silver", x-.13, x+.13, y-.30, y+.18, .98, 1.20); lathe(R, "black", [(.13, FL+1.19), (.13, FL+1.29)], (x, y-.05), 8, "silver")
    for dx, z, r in ((0, .72, .15), (-.17, .94, .09), (.17, .94, .09)): q = [(x+dx+r*cos(2*pi*(i+.5)/8), y-.47, FL+z+r*sin(2*pi*(i+.5)/8)) for i in range(8)]; k = [(a, y-.40, c) for a, _, c in q]; R.skin([flat(R, "rim", q)]+[flat(R, "black", [k[i], k[(i+1) % 8], q[(i+1) % 8], q[i]]) for i in range(8)])
def bench(x0, x1, y1=I1+.02, d=.72):
    bx("wood", x0, x1, y1-d, y1, .86, .94, ""); [bx("dark", x-.04, x+.04, y1-d+.05, y1-.05, 0, .88, "bt") for x in (x0+.08, x1-.08)]
def can(x, y, z, c, r=.07, h=.2): lathe(R, c, [(r, FL+z-.01), (r, FL+z+h)], (x, y), 6, "silver")
l, r = DOORS
lift(l, .55)
# back wall behind the lift: red chests, tyres, cabinet, wall things
chest(l-1.55, l-.55, "red", 1.05); chest(l-.25, l+.95, "red", .80, .6, 3); bx("cognac", l-.05, l+.40, I1-.45, I1-.15, .79, 1.02); can(l+.70, I1-.3, .80, "blue"); bx("dark", l-1.35, l-.95, I1-.42, I1-.12, 1.04, 1.26); can(l-.72, I1-.3, 1.05, "yellow", .06, .16)
stack(-IX+.55, I1-.60, 4); stack(-IX+.50, -1.95, 4); barrel(l+1.62, I1-.40, "blue"); barrel(l+2.28, I1-.38, "blue")
bx("grey", l-1.30, l-.75, I1-.16, I1+.02, 1.75, 2.45, "k"); bx("grey", l-.55, l-.20, I1-.14, I1+.02, 1.80, 2.35, "k"); bx("wood", l+.10, l+1.30, I1-.28, I1+.02, 1.95, 2.0, ""); [bx(c, l+.18+.27*i, l+.38+.27*i, I1-.24, I1-.04, 1.99, 1.99+h) for i, (c, h) in enumerate((("red", .22), ("cognac", .16), ("blue", .26), ("green", .18)))]
# bench with the tool wall in the right bay
bench(.75, 3.55); board(.80, 3.45, 1.35, 2.62, 3); chest(2.60, 3.45, "teal", .84, .60, 4); bx("cognac", 1.55, 2.05, I1-.55, I1-.1, 0, .40); bx("wood", 1.05, 1.42, I1-.5, I1-.12, 0, .52); bx("red", 1.00, 1.35, I1-.50, I1-.25, .93, 1.12); can(1.62, I1-.35, .94, "blue"); can(1.82, I1-.28, .94, "silver", .05, .14); bx("grey", 2.65, 3.0, I1-.55, I1-.25, .93, 1.16); bx("black", 2.72, 2.93, I1-.62, I1-.54, 1.0, 1.10, "")
chest(-.12, .62, "red", 1.05, .55)
for a, b in (((-IX+.04, I0+.3, 3.25), (-IX+.04, I1-.1, 3.25)), ((IX-.04, I0+.3, 3.25), (IX-.04, I1-.1, 3.25)), ((-IX+.2, I1-.04, 3.45), (IX-.2, I1-.04, 3.45))): B.beam("steel_dk", a, b, .05)      # cable pipes
for x in (-4.6, -1.9, .4, 3.9): B.beam("steel_dk", (x, I1-.04, 3.45), (x, I1-.04, CE-.1), .04)
# coiled hose and cables, right wall: shelf with boxes, side bench, tyres, engine
def coil(x, z, r=.30): n = 10; y = I1-.03; a, b, c = ([(x+q*cos(2*pi*i/n), y-o, FL+z+q*sin(2*pi*i/n)) for i in range(n)] for q, o in ((r, 0), (r*.84, .08), (r*.66, 0))); u = R.uvs("dark", *F0(4)); R.skin([([p[i], p[(i+1) % n], q[(i+1) % n], q[i]], u) for p, q in ((a, b), (b, c)) for i in range(n)])
coil(4.25, 2.20); R.beam("dark", (4.25, I1-.03, FL+2.45), (4.25, I1-.03, CE-.05), .035); bx("dark", 4.18, 4.32, I1-.12, I1+.02, 2.44, 2.52, "k"); tyre(4.02, I1-.36, .31); tyre(4.78, I1-.40, .31); stack(IX-.45, 2.55, 3)
def rack(x0, x1, y0, y1, rows=(.10, .80, 1.50, 2.20)):
    for x in (x0+.03, x1-.03):
        for y in (y0+.03, y1-.03): bx("dark", x-.025, x+.025, y-.025, y+.025, 0, rows[-1]+.30, "bt")
    for i, z in enumerate(rows):
        bx("dark", x0, x1, y0, y1, z, z+.04, "")
        for j in range(3): c = ("cognac", "cream", "red", "blue", "wood")[(i*2+j) % 5]; h = (.34, .22, .42)[(i+j) % 3]; y = y0+(y1-y0)*(j+.5)/3; bx(c, x0+.06, x1-.06, y-.18, y+.18, z+.03, z+.04+h)
rack(IX-.48, IX+.02-.04, .05, 1.20); engine(4.38, -1.75)
bx("wood", -IX-.02, -IX+.55, -.90, 1.15, .84, .92, ""); [bx("dark", -IX+.02, -IX+.50, y-.04, y+.04, 0, .86, "bt") for y in (-.82, 1.07)]; bx("blue", -IX+.10, -IX+.42, -.55, -.15, .91, 1.18); bx("yellow", -IX+.12, -IX+.36, .15, .42, .91, 1.10); bx("grey", -IX-.02, -IX+.16, -.45, .15, 1.60, 2.40, "l")      # side bench, fuse box
for c in DOORS:                                                         # worn yellow lines
    for s in (-1, 1): R.skin([flat(R, "yellow", [(c+s*1.32-.05, I0+.15, G0+.009), (c+s*1.32+.05, I0+.15, G0+.009), (c+s*1.32+.05, 2.6, G0+.009), (c+s*1.32-.05, 2.6, G0+.009)])])
finish(B, R, L); print("BUILT parts", [sum(len(f)-2 for f in p.f) for p in (B, R, L)])
for p in (B, R, L):                                                     # both doors stay free, 4.20 x 3.64, and so does the floor for one car behind them
    for f in p.f:
        q = [p.v[i] for i in f]; lo, hi = [min(c[k] for c in q) for k in range(3)], [max(c[k] for c in q) for k in range(3)]
        for c in DOORS:
            for w, y1 in ((DW, YF+.30), (1.08, 2.60)): assert hi[0] <= c-w+.006 or lo[0] >= c+w-.006 or lo[1] >= y1 or hi[2] <= FL+.03 or lo[2] >= HEAD-.001, "%s stands in the way of a car: %s" % (p.name, [tuple(round(k, 2) for k in v) for v in q])
