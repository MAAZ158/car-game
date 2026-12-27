# Nishi tyre shop after Maaz's picture: grey steel sheet and panels on a concrete base, gable roof, big yellow awning, two open bays, racks full of tyres. All four sides are finished.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Nishi"))
from nishi import *
nishi_sheet(); inside(); B, R, L = Plant("Body"), Plant("Rooms"), Plant("Lamps")
X, YF, YB = 6.42, -3.03, 4.02; H = House(B, -X, X, YF, YB)
G0, BASE, MID, TOP = .10, 1.02, 2.76, 4.46                              # slab, top of the concrete, joint of the panels, foot of the gable
RIDGE, RX, RF, RK = 6.08, 6.78, YF-.22, YB+.18; roof = lambda x: RIDGE-abs(x)*.228
BAYS, DW, HEAD = (-2.40, 2.40), 2.02, G0+3.30                           # middle and half width of the two bays, free height
IX, I0, I1 = X-.24, YF+.27, YB-.24; CE = roof(IX)-.12; FL = G0+.006
def roll(p, d, r, k, w=.29, n=8, real=True, caps="ab"):
    """k tyres side by side from point p along d. real: every tyre is round in itself; else one cylinder with four tyres in the picture"""
    p, d = Vector(p), Vector(d).normalized(); s = Vector((0, 0, 1)); s = s if abs(d.z) < .5 else Vector((1, 0, 0)); t = d.cross(s); m = 2*k if real else 1
    ring = lambda i: [p+d*(w*k*i/m)+(r if not real or i % 2 else r*.84)*(cos(2*pi*(j+.5)/n)*s+sin(2*pi*(j+.5)/n)*t) for j in range(n)]; g = [ring(i) for i in range(m+1)]; _, u, v, c, _, _ = REG["tread" if real else "tread4"]
    def uv(i, j): a, b = (((0, .5), (.5, 1))[i % 2]) if real else (0, 1); a, b = (v+.5+31*a)/G, (v+.5+31*b)/G; u0, u1 = (u+.5)/G, (u+c-.5)/G; return [(u0, a), (u1, a), (u1, b), (u0, b)]
    B.grid(g, uv); _, u, v, c, _, _ = REG["tyreface"]; q = [((u+16+15*cos(2*pi*(j+.5)/n))/G, (v+16+15*sin(2*pi*(j+.5)/n))/G) for j in range(n)]
    B.skin([f for k, f in (("a", (g[0][::-1], q[::-1])), ("b", (g[-1], q))) if k in caps])
# ================================================================ slab, walls
B.block("concrete", (-7.70, -4.90, 0), (7.70, 4.90, G0)); t = lambda x: roof(x)-.04
for a, b in ((-X, BAYS[0]-DW-.05), (BAYS[0]+DW+.05, BAYS[1]-DW-.05), (BAYS[1]+DW+.05, X)): H.wall("f", "corr_grey", a, b, BASE-.02, HEAD+.10); H.box("f", "concrete", a, b, -.10, .06, 0, BASE, "b")
for f in "fk":
    for a, b in ((-X, 0), (0, X)): z = HEAD+.10 if f == "f" else TOP; H.wall(f, "corr_grey", a, b, z, RIDGE, top=(t(a), t(b)))
def panels(f, a0, a1, z0=BASE-.02, z1=TOP):
    for lo, hi in ((z0, MID), (MID, z1)):
        if hi > lo: H.wall(f, "plaster_grey", a0, a1, lo, hi)
panels("k", -X, 0); panels("k", 0, X); H.box("k", "concrete", -X, X, -.10, .06, 0, BASE, "b"); H.box("k", "frame", -X, X, -.01, .05, TOP-.04, TOP+.05, "wlr")
ez = roof(X)-.03
panels("l", 2.30, YB, z1=ez); H.wall("l", "corr_grey", -.80, 2.30, BASE-.02, ez); panels("l", YF, -.80, z1=ez)
panels("r", YF, .35, z1=ez); H.wall("r", "corr_grey", .35, 3.15, BASE-.02, MID); H.wall("r", "plaster_grey", .35, 3.15, MID, ez); panels("r", 3.15, YB, z1=ez)
for f in "lr": H.box(f, "concrete", YF-.06, YB+.06, -.10, .06, 0, BASE, "b")
for a in (-3.2, 3.2): H.box("k", "frame", a-.04, a+.04, -.01, .03, BASE, TOP, "wbt")
for a in (-.80, 2.30): H.box("l", "frame", a-.04, a+.04, -.01, .03, BASE, ez, "wbt")
# ---- frames of the bays, rolled-up doors
for c in BAYS:
    for s in (-1, 1): H.box("f", "frame", *sorted((c+s*DW, c+s*(DW+.15))), -.28, .09, 0, HEAD+.12, "b")
    H.box("f", "frame", c-DW, c+DW, -.28, .09, HEAD, HEAD+.14, "lr"); H.box("f", "roller", c-DW-.05, c+DW+.05, -.62, -.26, HEAD+.02, HEAD+.40, "")
# ---- awning: five cloths, short front edge, closed at its sides
AX, A0, A1, V0 = 6.22, (YF-.02, 4.36), (-4.86, 3.76), 3.40; N = 6; xs = np.linspace(-AX, AX, N+1); q = []
for i, (a, b) in enumerate(zip(xs, xs[1:])):
    q.append(art(B, "cloth_yellow", [(a, A1[0], A1[1]), (b, A1[0], A1[1]), (b, *A0), (a, *A0)], i % 2)); u = art(B, "cloth_yellow", [(a, A1[0], V0), (b, A1[0], V0), (b, A1[0], A1[1]), (a, A1[0], A1[1])], i % 2); q.append(u)
q.append(art(B, "cloth_yellow", [(-AX, A0[0], A0[1]-.03), (AX, A0[0], A0[1]-.03), (AX, A1[0]+.02, A1[1]-.02), (-AX, A1[0]+.02, A1[1]-.02)])); q.append(art(B, "cloth_yellow", [(AX, A1[0]+.02, V0), (-AX, A1[0]+.02, V0), (-AX, A1[0]+.02, A1[1]), (AX, A1[0]+.02, A1[1])]))      # from below and behind
for s in (-1, 1):
    for o, d in ((0, s), (.02, -s)): e = [(s*(AX-o), A1[0], A1[1]), (s*(AX-o), A1[0], V0), (s*(AX-o), YF+.01, V0), (s*(AX-o), YF+.01, A0[1])]; q.append(art(B, "cloth_yellow", e if d > 0 else [e[1], e[0], e[3], e[2]]))
B.skin(q)
for x in (-AX+.10, 0, AX-.10): B.beam("zinc", (x, YF+.05, 3.62), (x, A1[0]+.03, 3.60), .05)
# ---- sign, louvres
H.box("f", "rustflat", -2.06, 2.06, -.01, .10, 4.58, 5.42, "w"); c, u = B.sheet("signface", H.at("f", -1.98, .104, 0)[:2], H.at("f", 1.98, .104, 0)[:2], 4.66, 5.34); sign = [(c, [(a-u[0][0]+.1641, b) for a, b in u])]      # clean piece of the strip
# "wheel shop" in katakana (Maaz's wish): brush lines of each letter in a box 1 x 1, u to the right, v up. For a blank sign: WORD = ()
HO = [[(.04, .74), (.96, .74)], [(.50, 1.), (.50, .0)], [(.30, .52), (.06, .14)], [(.70, .52), (.94, .14)]]; I_ = [[(.90, .98), (.56, .66), (.06, .42)], [(.58, .69), (.58, .0)]]; BAR = [[(.05, .50), (.95, .50)]]
RU = [[(.28, .92), (.28, .42), (.05, .04)], [(.60, .96), (.60, .10), (.98, .46)]]; SHI = [[(.12, .94), (.40, .78)], [(.03, .62), (.31, .46)], [(.10, .04), (.62, .26), (.96, .80)]]; YO = [[(.08, .94), (.88, .94), (.88, .0)], [(.16, .52), (.88, .52)], [(.06, .06), (.88, .06)]]
TSU = [[(.06, .90), (.18, .58)], [(.42, .98), (.54, .66)], [(.96, .92), (.80, .36), (.34, .0)]]; PU = [[(.02, .82), (.80, .82), (.62, .32), (.16, .0)], [(1.02+.13*cos(2*pi*i/5), 1.0+.13*sin(2*pi*i/5)) for i in range(6)]]
WORD = ((HO, 1), (I_, 1), (BAR, 1), (RU, 1), (SHI, 1), (YO, .72), (TSU, .72), (PU, 1))
def stroke(pts, w):
    """line of even width with mitred corners -> four-cornered pieces"""
    q = [Vector(p) for p in pts]; d = [(b-a).normalized() for a, b in zip(q, q[1:])]; l, r = [], []
    for i, p in enumerate(q): e, g = d[max(i-1, 0)], d[min(i, len(d)-1)]; n = Vector((-e.y-g.y, e.x+g.x)).normalized(); n *= w/max(.5, n.dot(Vector((-e.y, e.x)))); l.append(p+n); r.append(p-n)
    return [(r[i], r[i+1], l[i+1], l[i]) for i in range(len(d))]
LETTER, STEP = .40, .475; x = -(STEP*sum(k for _, k in WORD)-(STEP-LETTER))/2
for letter, k in WORD:
    for line in letter: sign += [flat(B, "awn_red", [H.at("f", x+LETTER*k*c.x, .111, 4.77+.46*k*c.y) for c in q]) for q in stroke(line, (.045 if len(line) == 6 else .075)/(k**.5))]
    x += STEP*k
B.skin(sign)
H.louvre("k", 0, 5.16, .74, .70); H.louvre("f", 5.42, 2.98, .72, .40)
# ================================================================ roof
for s in (-1, 1):
    def pl(x0, x1, o, up=True): p = [(s*x0, RK if s < 0 else RF, roof(x0)+o), (s*x0, RF if s < 0 else RK, roof(x0)+o), (s*x1, RF if s < 0 else RK, roof(x1)+o), (s*x1, RK if s < 0 else RF, roof(x1)+o)]; return p if up else [p[1], p[0], p[3], p[2]]
    B.skin([B.slope("roofing", pl(RX, RX/2, 0)), B.slope("roofing", pl(RX/2, 0, 0))]); B.skin([B.slope("roofing", pl(RX, 0, -.12, False))])
    for y in (RF, RK): B.beam("frame", (s*(RX+.02), y, roof(RX)-.07), (-s*.03, y, RIDGE-.06), .10, .24)
    B.block("steel_dk", (min(s*RX, s*(RX+.15)), RF-.04, roof(RX)-.17), (max(s*RX, s*(RX+.15)), RK+.04, roof(RX)), "")
    for y in (YF+.16, YB-.16):
        z = roof(RX)-.15; tube(B, "zinc", [(s*(RX+.075), y, z), (s*(RX+.075), y, z-.16), (s*(X+.11), y, z-.46), (s*(X+.11), y, .46), (s*(X+.30), y, .22)], .06, 4); H.box("l" if s < 0 else "r", "steel_dk", y-.10, y+.10, -.01, .18, 2.1, 2.16, "w")
B.beam("frame", (0, RF-.05, RIDGE), (0, RK+.05, RIDGE), .36, .16)
for x, y in ((-3.98, 2.45), (3.98, -.85)): z = roof(x); B.block("zinc", (x-.20, y-.20, z-.12), (x+.20, y+.20, z+.36)); B.block("zinc", (x-.30, y-.30, z+.32), (x+.30, y+.30, z+.52), "")
# ================================================================ outside: windows, wall units, meters, pipes
def bend(f, pts, r=.06): H.pipe(f, pts, r, .03, n=4)
def ac(f, a, z): H.ac(f, a, z, 1.08, .78, .42, -.01, False, 10)
for a in (2.72, -2.62): H.window("k", a-.80, a+.80, 3.44, 4.04, ["pane_dark", "-pane_dark"])
H.window("k", 3.98, 5.22, 1.90, 2.36, ["pane_dark", "-pane_dark"]); H.window("r", -1.08, .48, 3.42, 4.02, ["pane_dark", "-pane_dark"])
ac("k", .55, 1.86); ac("k", -4.55, 1.86); ac("r", 2.10, G0+.12)
H.meter("k", 5.45, 3.58, .46, .42); H.meter("k", -5.55, 3.66, .30, .30); bend("k", [(-5.55, 3.70), (-5.55, 2.98), (2.9, 2.98), (2.9, 3.40)]); bend("k", [(1.32, 2.98), (1.32, 3.96)], .055)
bend("k", [(5.62, 2.50), (5.62, .56), (.55, .56), (.55, 1.90)])
H.meter("l", 3.02, 1.46, .50, .72); H.meter("l", 2.26, 1.46, .50, .72); H.meter("l", 3.10, 3.66, .30, .30); bend("l", [(3.10, 3.70), (3.10, 2.14)]); bend("l", [(2.36, 2.14), (2.36, 3.78), (-1.15, 3.78)], .06); H.meter("l", -1.30, 3.60, .38, .36)
for a in (2.94, 2.26): bend("l", [(a, .05), (a, 1.52)], .035)
H.meter("l", -1.18, 1.62, .32, .52); H.meter("l", -1.80, 1.62, .32, .52); bend("l", [(-1.30, 3.62), (-1.30, 2.10)], .035); bend("l", [(-1.18, 1.66), (-1.18, 1.36), (-1.80, 1.36), (-1.80, 1.66)], .035)
H.box("r", "zinc", -1.78, -.60, -.01, .11, G0-.02, 2.36, "wb"); H.box("r", "doorgrey", -1.68, -.70, .09, .13, G0, 2.27, "wb"); H.box("r", "iron", -.90, -.78, .12, .19, 1.14, 1.20, "w"); H.window("r", -1.42, -.96, 1.36, 2.02, ["pane_dark"], .11, .03)
H.box("r", "zinc", -1.94, -.44, -.01, .52, 2.48, 2.57, "w"); H.lamp("r", -1.19, 2.64, .36); H.meter("r", -2.30, 1.48, .24, .34)
H.meter("r", 3.42, 1.50, .32, .54); bend("r", [(3.42, 2.00), (3.42, 3.30)], .035); H.box("r", "zinc", 3.36, 3.86, -.01, .32, 3.44, 3.90, "w"); bend("r", [(2.62, .60), (3.42, .60), (3.42, 1.54)], .04)
H.meter("f", 0, 1.90, .34, .62); bend("f", [(0, 2.48), (0, 3.50)], .035)
# ================================================================ tyres outside: two racks under the awning, a stack at the middle post
def rack(p, d, w, depth, rows, k, real, n, r=.33):
    """steel rack: p = middle of its foot, d = direction of its length; one roll of tyres on each shelf"""
    p, d = Vector(p), Vector(d); e = Vector((-d.y, d.x, 0)); top = rows[-1]+.42
    for a in (-1, 1):
        for b in (-1, 1): q = p+d*a*(w/2+.03)+e*b*depth/2; B.beam("frame", q-Vector((0, 0, .02)), q+Vector((0, 0, top)), .055)
        B.beam("frame", p+d*a*(w/2+.03)-e*depth/2+Vector((0, 0, top-.04)), p+d*a*(w/2+.03)+e*depth/2+Vector((0, 0, top-.04)), .05)
    for z in rows:
        for b in (-1, 1): B.beam("frame", p-d*(w/2+.04)+e*b*depth/2+Vector((0, 0, z)), p+d*(w/2+.04)+e*b*depth/2+Vector((0, 0, z)), .05)
        roll(p-d*w/2+Vector((0, 0, z+(r*r-depth*depth/4)**.5+.015)), d, r, k, w/k, n, real)
for s in (-1, 1): rack((s*5.42, YF-.52, G0), (1, 0, 0), 1.60, .56, (.16, .86, 1.56), 5, True, 8)
roll((0, YF-.62, G0-.01), (0, 0, 1), .37, 5, .235, 10, True, "b")
for s in (-1, 1):                                                       # red axle stands beside it
    x, y = s*.66, YF+.62; lathe(B, "paint_red", [(.20, G0-.02), (.05, G0+.34)], (x, y), 4); B.block("paint_red", (x-.035, y-.035, G0+.30), (x+.035, y+.035, G0+.58))
# ================================================================ inside: one workshop behind both bays
sh = lambda a, b, z0=G0-.02, z1=CE, **k: B.sheet("shop", a, b, z0, z1, **k)
B.skin([sh((-IX, I1), (0, I1)), sh((0, I1), (IX, I1)), sh((-IX, I0), (-IX, I1)), sh((IX, I1), (IX, I0))])
B.skin([sh((b, I0), (a, I0), z0, v=(z0/CE, 1)) for a, b, z0 in ((-IX, BAYS[0]-DW-.05, G0-.02), (BAYS[0]+DW+.05, BAYS[1]-DW-.05, G0-.02), (BAYS[1]+DW+.05, IX, G0-.02), (BAYS[0]-DW-.05, BAYS[0]+DW+.05, HEAD+.05), (BAYS[1]-DW-.05, BAYS[1]+DW+.05, HEAD+.05))])
B.block("shop", (-IX-.02, I1+.01, G0-.02), (IX+.02, I1+.12, CE), "b")       # the wall itself, things hang on it
for y, d in ((I1, 1), (I0, -1)):
    for a, b in (((-IX, y), (0, y)), ((0, y), (IX, y))): p = (a, b) if d > 0 else (b, a); B.skin([B.sheet("roofing", *p, CE, RIDGE-.12, top=(roof(p[0][0])-.12, roof(p[1][0])-.12))])
ys = np.linspace(I0, I1, 4); B.skin([B.slope("slab_in", ((-IX, a, G0+.003), (IX, a, G0+.003), (IX, b, G0+.003), (-IX, b, G0+.003)) if i % 2 else ((IX, b, G0+.003), (-IX, b, G0+.003), (-IX, a, G0+.003), (IX, a, G0+.003))) for i, (a, b) in enumerate(zip(ys, ys[1:]))]
       +[flat(B, "steel_dk", [(c-.75, -1.2, G0+.007), (c+.75, -1.2, G0+.007), (c+.75, -.75, G0+.007), (c-.75, -.75, G0+.007)]) for c in BAYS])      # floor grates
for y in (-1.30, 1.40):
    B.beam("frame", (-IX-.02, y, CE-.10), (IX+.02, y, CE-.10), .14, .18)
    for s in (-1, 1): B.block("frame", (min(s*(IX+.03), s*(IX-.14)), y-.08, G0-.02), (max(s*(IX+.03), s*(IX-.14)), y+.08, CE), "bt"); B.beam("frame", (s*3.0, y, CE-.10), (s*3.0, y, roof(3.0)-.10), .09); B.beam("frame", (s*3.0, y, CE-.10), (0, y, RIDGE-.20), .09)
B.beam("frame", (0, I0-.02, CE-.08), (0, I1+.02, CE-.08), .10)
for c in BAYS:                                                          # hanging lamps
    for y in (-1.30, 1.40): B.beam("iron", (c, y, 3.62), (c, y, CE-.06), .04); lathe(B, "railgreen", [(.30, 3.58), (.07, 3.76)], (c, y), 8, "railgreen"); B.skin([flat(B, "bulb", B.circle(.29, 3.585, 8, (c, y))[::-1])]); L.block(None, (c-.08, y-.08, 3.52), (c+.08, y+.08, 3.70), "")
for s in (-1, 1):                                                       # racks along the side walls, stacks
    for y in (-1.72, .52): rack((s*(IX-.42), y, G0), (0, 1, 0), 1.90, .60, (.16, .90, 1.64), 1, False, 8, .34)
    roll((s*5.55, 2.30, G0-.01), (0, 0, 1), .36, 3, .235, 9, True, "b")
def bx(c, x0, x1, y0, y1, z0, z1, skip="b"): R.block(c, (x0, y0, FL+z0-(.03 if z0 == 0 else 0)), (x1, y1, FL+z1), skip)
def chest(x0, x1, c, h=1.0, d=.55, n=3, y1=I1+.02): y = y1-d; bx(c, x0, x1, y, y1, 0, h); R.skin([flat(R, "silver", [(x0+.08, y-.006, FL+z), (x1-.08, y-.006, FL+z), (x1-.08, y-.006, FL+z+.04), (x0+.08, y-.006, FL+z+.04)]) for z in np.linspace(.22, h-.18, n)])
def bench(x0, x1, y1=I1+.02, d=.70): bx("wood", x0, x1, y1-d, y1, .86, .94, ""); [bx("dark", x-.04, x+.04, y1-d+.05, y1-.05, 0, .88, "bt") for x in (x0+.08, x1-.08)]
def board(x0, x1, z0, z1, seed):
    """wooden board with hanging tools"""
    B.block("woodlight", (x0, I1-.05, FL+z0), (x1, I1+.02, FL+z1), "k"); r = np.random.RandomState(seed); y = I1-.056; q = []; add = lambda c, a, b, c0, c1: q.append(flat(B, c, [(a, y, FL+c0), (b, y, FL+c0), (b, y, FL+c1), (a, y, FL+c1)]))
    for z in (z0+.10, z0+.10+(z1-z0)*.5):
        x = x0+.12
        while x < x1-.28:
            k = r.randint(4); h = r.uniform(.26, .40)
            if k == 0: add("steel_dk", x, x+.05, z, z+h); add("paint_black", x-.08, x+.13, z+h-.01, z+h+.07)
            elif k == 1: add("paint_silver", x, x+.055, z, z+h); add("paint_silver", x-.04, x+.095, z+h-.05, z+h+.04)
            elif k == 2: add("paint_black", x-.01, x+.17, z+.10, z+h)
            else: add("paint_silver", x+.01, x+.04, z, z+h*.6); add("paint_red", x-.01, x+.06, z+h*.55, z+h)
            x += r.uniform(.26, .36)
    B.skin(q)
l, r = BAYS
bench(l-1.35, l+1.05); board(l-1.30, l+1.0, 1.42, 2.55, 3); chest(l-.60, l+.30, "teal", .84, .60); bx("red", l+.50, l+.90, I1-.50, I1-.2, .93, 1.15); bx("cognac", l-1.25, l-.80, I1-.55, I1-.15, .93, 1.20); chest(l+1.25, l+2.05, "red", 1.05)
bench(r-.85, r+.95); board(r-1.35, r+.55, 1.55, 2.45, 8); chest(r-1.75, r-1.0, "red", .95); chest(r-.10, r+.80, "teal", .84, .60); bx("grey", r+.10, r+.55, I1-.5, I1-.15, .93, 1.22); bx("yellow", r-.65, r-.35, I1-.45, I1-.2, .93, 1.12)
for x, a in ((r+1.55, I1-.26), (r+2.28, I1-.26)): roll((x, a, G0+.35), (0, 1, 0), .36, 1, .24, 10, True, "a")
bx("grey", r+1.15, r+1.65, I1-.16, I1+.02, 1.75, 2.40, "k")
def coil(x, z, r=.26): n = 8; y = I1+.03; a, b, c = ([(x+q*cos(2*pi*i/n), y-o, FL+z+q*sin(2*pi*i/n)) for i in range(n)] for q, o in ((r, 0), (r*.84, .08), (r*.66, 0))); u = R.uvs("dark", *F0(4)); R.skin([([p[i], p[(i+1) % n], q[(i+1) % n], q[i]], u) for p, q in ((a, b), (b, c)) for i in range(n)])
coil(l-1.75, 2.15); coil(r+2.05, 2.1)
def jack(x, y):
    """low red trolley jack with its long handle"""
    bx("red", x-.15, x+.15, y-.40, y+.40, 0, .17); R.beam("silver", (x, y+.30, FL+.14), (x, y+.95, FL+.85), .05)
jack(-.05, .2)
finish(B, R, L); print("BUILT parts", [sum(len(f)-2 for f in p.f) for p in (B, R, L)])
for p in (B, R, L):                                                     # both bays stay free, and so does the floor for one car in each
    for f in p.f:
        q = [p.v[i] for i in f]; lo, hi = [min(c[k] for c in q) for k in range(3)], [max(c[k] for c in q) for k in range(3)]
        for c in BAYS:
            for w, y1 in ((DW, YF+.30), (1.35, 2.60)): assert hi[0] <= c-w+.006 or lo[0] >= c+w-.006 or lo[1] >= y1 or hi[2] <= FL+.03 or lo[2] >= HEAD-.03, "%s stands in the way of a car: %s" % (p.name, [tuple(round(k, 2) for k in v) for v in q])
