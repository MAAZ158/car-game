# Nishi automatic parking tower after Maaz's picture: slim corrugated tower, cars on platforms behind a tall window strip, roller door at the foot. All four sides are finished.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Nishi"))
from nishi import *
BLUE = (.76, .87, .94); nishi_sheet((("Tower_Blue", {"corr_grey": BLUE, "frame": BLUE}),)); B, L = Plant("Body"), Plant("Lamps")
X = 3.50; YF, YB = -X, X; H = House(B, -X, X, YF, YB)
G0, BASE, TOP = .15, 1.0, 27.50; Z = [BASE+i*5.3 for i in range(6)]    # slab, top of the concrete, joints of the wall sheets
WX, W0, FLOOR, N = 1.22, 7.05, 2.40, 8; W1 = W0+N*FLOOR; DW, DH = 1.50, 3.05      # window strip: half width, foot, height of a floor, floors; door
def W(f, a0, a1, z0, z1, c="corr_grey"):
    """wall of sheets that are 5.30 m high, cut where the wall ends"""
    for lo, hi in zip(Z, Z[1:]):
        a, b = max(lo, z0), min(hi, z1)
        if b > a+.01: p, q = H.at(f, a0, 0, 0)[:2], H.at(f, a1, 0, 0)[:2]; B.skin([B.sheet(c, *((p, q) if f in "fr" else (q, p)), a, b, v=((a-lo)/5.3, (b-lo)/5.3))])
# ================================================================ slab, walls
B.block("concrete", (-4.76, -4.76, 0), (4.76, 4.76, G0)); B.block("concrete", (-1.95, -4.74, G0-.02), (1.95, YF, G0+.02))
for f in "lrk": W(f, -X, X, BASE, TOP); H.box(f, "concrete", -X-.05, X+.05, -.10, .05, 0, BASE, "b")
for s in (-1, 1):
    a, b = sorted((s*(DW+.06), s*X)); W("f", a, b, BASE, DH+.05); H.box("f", "concrete", *sorted((s*(DW+.06), s*(X+.05))), -.10, .05, 0, BASE, "b"); a, b = sorted((s*(WX+.05), s*X)); W("f", a, b, W0-.10, W1+.10)
    H.box("f", "frame", *sorted((s*DW, s*(DW+.14))), -.26, .08, 0, DH+.10, "b"); H.box("f", "frame", *sorted((s*WX, s*(WX+.12))), -.12, .10, W0-.12, W1+.12)
    for g in "fk": H.box(g, "frame", *sorted((s*(X-.12), s*(X+.05))), -.12, .05, BASE-.02, TOP, "bt")
W("f", -X, X, DH+.05, W0-.10); W("f", -X, X, W1+.10, TOP)
for z in (W0-.12, W1): H.box("f", "frame", -WX, WX, -.12, .10, z, z+.12, "lr")
# ================================================================ cars on platforms
D = 2.75                                                                # depth of the shaft
B.skin([B.sheet("shop", a, b, W0+i*FLOOR, W0+(i+1)*FLOOR) for i in range(N) for a, b in (((-WX-.05, YF+D), (WX+.05, YF+D)), ((-WX-.05, YF), (-WX-.05, YF+D)), ((WX+.05, YF+D), (WX+.05, YF)))])
def car(z, key, y=YF+.32):
    """front of an invented car: face, bonnet, windscreen, roof, sides"""
    _, u, v, w, _, _ = REG[key]; P = lambda a, b: ((u+.5+31*a)/G, (v+.5+31*b)/G); c = [P(.55, .17)]*5; F = []
    for s in (-1, 1):
        r = lambda p, q: F.append((p, q) if s > 0 else (p[::-1], q[::-1])); f = lambda x, dy, h: (s*x, y+dy, z+h)
        r([f(0, 0, .05), f(.86, .06, .05), f(.86, .06, .76), f(0, 0, .78)], [P(0, 0), P(1, 0), P(1, .56), P(0, .56)]); r([f(0, 0, .78), f(.86, .06, .76), f(.80, .85, .92), f(0, .82, .95)], c[:4])
        r([f(0, .82, .95), f(.80, .85, .92), f(.62, 1.42, 1.40), f(0, 1.40, 1.43)], [P(0, .57), P(1, .57), P(1, 1), P(0, 1)]); r([f(0, 1.40, 1.43), f(.62, 1.42, 1.40), f(.62, 2.3, 1.38), f(0, 2.3, 1.41)], c[:4])
        r([f(.86, .06, .05), f(.86, 2.3, .05), f(.86, 2.3, .86), f(.80, .85, .92), f(.86, .06, .76)], c); r([f(.80, .85, .92), f(.86, 2.3, .86), f(.62, 2.3, 1.38), f(.62, 1.42, 1.40)], c[:4])
    B.skin(F)
def under(z): v = B.at("shop", .93); B.skin([([(-WX-.08, YF+D, z), (WX+.08, YF+D, z), (WX+.08, YF+.02, z), (-WX-.08, YF+.02, z)], [(0, v), (.25, v), (.25, v), (0, v)])])      # lit underside of a platform, seen from the street
for i in range(N):
    z = W0+i*FLOOR; B.block("steel_dk", (-WX-.08, YF+.02, z-.14), (WX+.08, YF+D+.03, z+.04), "lrk"); under(z-.146)
    if i < N-1: car(z-.025, ("car_white", "car_blue", "car_white", "car_red", "car_white", "car_blue", "car_white")[i])
    L.block(None, (-.62, YF+.55, z+FLOOR-.22), (.62, YF+.67, z+FLOOR-.13), "t")
B.block("steel_dk", (-WX-.08, YF+.02, W1-.14), (WX+.08, YF+D+.03, W1+.04), "lrk"); under(W1-.146); H.box("f", "frame", -.035, .035, -.05, .06, W0-.02, W1+.02, "bt")
for i in range(1, N): z = W0+i*FLOOR; H.box("f", "frame", -WX, WX, -.05, .06, z-.05, z+.04, "lr")
# ================================================================ foot of the front: roller door, canopy, blank sign, boxes, posts
B.skin([B.sheet("roller", H.at("f", -DW, -.14, 0)[:2], H.at("f", DW, -.14, 0)[:2], a, b) for a, b in ((G0-.02, DH/2), (DH/2, DH+.05))]+[flat(B, "hollow", [H.at("f", x, -.132, z) for x, z in ((c-.26, 1.62), (c+.26, 1.62), (c+.26, 1.86), (c-.26, 1.86))]) for c in (-.90, 0, .90)])
H.box("f", "frame", -DW, DW, -.26, .08, DH, DH+.12, "lr"); H.box("f", "steel_dk", -1.95, 1.95, -.01, .80, 3.32, 3.48, "w"); [H.box("f", "frame", *sorted((s*1.78, s*1.86)), -.01, .55, 3.18, 3.34, "wt") for s in (-1, 1)]
H.box("f", "steel_dk", -1.55, 1.55, -.01, .14, 4.18, 5.18, "w"); c, u = B.sheet("signface", H.at("f", -1.47, .144, 0)[:2], H.at("f", 1.47, .144, 0)[:2], 4.26, 5.10); sign = [(c, [(a-u[0][0]+.1641, b) for a, b in u])]
# "parking" in katakana (Maaz's wish): brush lines of each letter in a box 1 x 1, u to the right, v up. For a blank sign: WORD = ()
PA = [[(.30, .82), (.20, .42), (.02, .06)], [(.62, .84), (.78, .50), (.98, .06)], [(.98+.13*cos(2*pi*i/5), .98+.13*sin(2*pi*i/5)) for i in range(6)]]; BAR = [[(.05, .48), (.95, .48)]]; KI = [[(.10, .70), (.90, .80)], [(.03, .34), (.97, .46)], [(.40, 1.), (.60, .0)]]
NN = [[(.06, .90), (.38, .68)], [(.08, .05), (.60, .26), (.97, .78)]]; GU = [[(.38, 1.), (.26, .70), (.04, .44)], [(.33, .80), (.82, .80), (.66, .34), (.22, .0)], [(.86, 1.08), (.94, .93)], [(1.02, 1.13), (1.10, .98)]]
WORD = (PA, BAR, KI, NN, GU)
for k, letter in enumerate(WORD):
    for line in letter: sign += [flat(B, "paint_blue", [H.at("f", -1.29+.53*k+.45*c.x, .151, 4.40+.55*c.y) for c in q]) for q in stroke(line, .045 if len(line) == 6 or line[0][1] > 1.05 else .080)]
B.skin(sign)
for s in (-1, 1): B.block("paint_yellow", (s*1.80-.07, YF-.42, G0-.02), (s*1.80+.07, YF-.28, G0+.95)); B.block("paint_black", (s*1.80-.075, YF-.425, G0+.55), (s*1.80+.075, YF-.275, G0+.70), "bt")
def bend(f, pts, r=.05): H.pipe(f, pts, r, .035, n=4)
H.meter("f", -2.72, 1.62, .34, .46); bend("f", [(-2.72, 2.04), (-2.72, 4.66), (-1.50, 4.66)]); H.meter("f", -2.10, 1.70, .18, .34); H.box("f", "bulb", -2.21, -1.99, -.01, .22, 2.14, 2.36, "w")
H.meter("f", 2.72, 8.60, .40, .66); bend("f", [(2.72, 8.64), (2.72, 3.90), (1.90, 3.90)]); H.meter("f", 2.10, 1.40, .24, .40); H.louvre("f", 2.40, 24.9, .90, .90)
# ================================================================ sides and back
for f, y in (("l", -2.62), ("l", 2.94), ("r", 2.62), ("r", -3.10)):
    tube(B, "zinc", [H.at(f, y, o, z) for o, z in ((.12, TOP-.45), (.12, .48), (.34, .22))], .08, 5); [H.box(f, "steel_dk", y-.12, y+.12, -.01, .22, z-.10, z, "w") for z in Z[1:5]]
def ac(f, a, z): H.ac(f, a, z, 1.10, .80, .46, -.01, True, 10)
H.louvre("l", -1.55, 24.9, 1.10, .90); H.louvre("l", -1.55, 4.60, 1.0, .80); [ac("l", a, 7.4) for a in (-1.55, .75, 2.05)]; bend("l", [(-1.55, 7.34), (-1.55, 6.88), (2.75, 6.88)]); bend("l", [(.75, 7.36), (.75, 6.90)]); bend("l", [(2.05, 7.36), (2.05, 6.90)])
bend("r", [(-2.42, 23.6), (-2.42, 6.60), (2.45, 6.60)]); H.meter("r", 1.80, 19.6, .44, .50); H.louvre("r", 1.80, 10.2, .80, .80); ac("r", 1.70, 7.3); H.meter("r", 1.80, 5.10, .44, .48); bend("r", [(1.80, 5.54), (1.80, 6.60)], .035)
H.box("r", "zinc", -2.62, -1.42, -.01, .10, G0-.02, 2.42, "wb"); H.box("r", "doorgrey", -2.52, -1.52, .08, .125, G0, 2.33, "wb"); H.box("r", "iron", -1.74, -1.62, .11, .18, 1.18, 1.24, "w"); H.box("r", "zinc", -2.76, -1.28, -.01, .55, 2.56, 2.65, "w"); H.box("r", "bulb", -2.14, -1.90, -.01, .20, 2.72, 2.86, "w"); H.meter("r", -.95, 1.50, .34, .50)
# back: frame with braces, ladder, boxes, pipes
for a in (-X+.17, 0, X-.17): H.box("k", "frame", a-.13, a+.13, -.01, .16, BASE-.02, TOP, "wbt")
for z in Z[1:5]+[TOP-.10]: H.box("k", "steel_dk", -X+.1, X-.1, -.01, .13, z-.10, z+.10, "wlr")
for lo, hi in zip(Z, Z[1:]):
    for a, b in ((-X+.2, -.1), (.1, X-.2)):
        for p, q in (((a, lo+.1), (b, hi-.1)), ((a, hi-.1), (b, lo+.1))): B.beam("steel_dk", H.at("k", p[0], .035, p[1]), H.at("k", q[0], .035, q[1]), .09, .09)
for x in (-2.72, -2.18): B.beam("zinc", H.at("k", x, .24, G0-.02), H.at("k", x, .24, 16.4), .06)
B.skin([(q, u) for i in range(26) for z in [.65+.6*i] for q, u in [flat(B, "zinc", [H.at("k", x, .24, h) for x, h in ((-2.18, z), (-2.72, z), (-2.72, z+.06), (-2.18, z+.06))])]])
for z in (3.2, 9.4, 15.6): H.box("k", "zinc", -2.76, -2.14, -.01, .23, z, z+.06, "w")
H.louvre("k", 2.30, 24.6, .90, .80); H.louvre("k", 2.30, 19.6, .90, .80); H.meter("k", -2.45, 19.6, .50, .56, .30); H.meter("k", 2.25, 14.5, .50, .56, .30)
tube(B, "zinc", [H.at("k", -1.70, .10, z) for z in (24.2, 4.6)], .09, 5); tube(B, "zinc", [H.at("k", 1.20, .10, z) for z in (11.8, 3.2)], .09, 5)
H.box("k", "ac", -2.05, -.70, -.01, .42, G0-.02, 2.50, "wb"); H.meter("k", .80, 1.70, .56, .90, .30); H.meter("k", 2.10, 1.90, .50, .70); H.meter("k", 2.80, 2.50, .36, .50); bend("k", [(2.10, 2.56), (2.10, 5.0), (1.20, 5.0)], .04); bend("k", [(.80, .10), (.80, 1.74)], .05); bend("k", [(2.10, .10), (2.10, 1.94)], .04)
# ================================================================ roof: parapet, railing, roof house
RD = TOP-.36
for f in "fklr": H.box(f, "frame", -X-.05, X+.05, -.20, .06, TOP-.42, TOP+.06, "")
B.skin([B.slope("concrete", [(-X, YF, RD), (X, YF, RD), (X, 0, RD), (-X, 0, RD)]), B.slope("concrete", [(X, YB, RD), (-X, YB, RD), (-X, 0, RD), (X, 0, RD)])])
E = X-.42
for a, b in (((-E, -E), (E, -E)), ((E, -E), (E, E)), ((E, E), (-E, E)), ((-E, E), (-E, -E))):
    for h in (.66, 1.18): B.beam("zinc", (*a, RD+h), (*b, RD+h), .055)
    for k in (0, 1/3, 2/3): x, y = (a[i]+(b[i]-a[i])*k for i in (0, 1)); B.beam("zinc", (x, y, RD-.03), (x, y, RD+1.20), .06)
P0, P1, PT = (-1.95, .25), (1.20, 2.75), 30.38; K = House(B, P0[0], P1[0], P0[1], P1[1])
for f, a, b in (("f", P0[0], P1[0]), ("k", P0[0], P1[0]), ("l", P0[1], P1[1]), ("r", P0[1], P1[1])): K.wall(f, "corr_grey", a, b, RD-.02, PT)
B.block("frame", (P0[0]-.10, P0[1]-.10, PT-.10), (P1[0]+.10, P1[1]+.10, PT+.16), ""); B.skin([flat(B, "doorgrey", [(P0[0]+.08, P0[1]+.08, PT+.167), (P1[0]-.08, P0[1]+.08, PT+.167), (P1[0]-.08, P1[1]-.08, PT+.167), (P0[0]+.08, P1[1]-.08, PT+.167)])])
K.box("f", "doorgrey", .05, .95, -.01, .06, RD-.02, RD+2.10, "wb"); K.box("f", "zinc", -.08, 1.08, -.01, .42, RD+2.24, RD+2.33, "w"); K.louvre("l", 1.5, 29.2, .80, .60)
for x in (-1.45, -.95): B.beam("zinc", (x, P1[1]+.16, RD-.03), (x, P1[1]+.16, 30.80), .06)
B.skin([flat(B, "zinc", [(x, P1[1]+.16, z+h) for x, h in ((-.95, 0), (-1.45, 0), (-1.45, .06), (-.95, .06))]) for z in np.arange(27.6, 30.7, .5)]); B.block("zinc", (-1.48, P1[1]-.02, 30.0), (-.92, P1[1]+.17, 30.06), "")
lathe(B, "zinc", [(.36, RD-.03), (.36, RD+.62), (.46, RD+.66), (.46, RD+.86)], (2.30, 1.55), 9, "zinc"); B.block("zinc", (1.45, -2.25, RD-.03), (2.25, -1.45, RD+.20))
print("BUILT parts", [sum(len(f)-2 for f in p.f) for p in (B, L)]); finish(B, L)
