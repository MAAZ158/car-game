# Nishi house after Maaz's picture: narrow, three floors, plaster and tiles, garage space, balcony. V1: the picture; V2: front mirrored, balcony on the top floor. Sides, back and roof are the same.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Nishi"))
from nishi import *
nishi_sheet((("House_Grey", {"plaster_cream": "plaster_grey", "tilewall": (.80, .86, .96)}), ("House_Brown", {"plaster_cream": "plaster_brown", "tilewall": (.80, .66, .55)}))); B, L = Plant("Body"), Plant("Lamps")
X0, X1, YF, YR, YB, YO = -2.68, 2.84, -4.02, -3.20, 4.10, -4.38        # sides, front, wall behind the balcony, back, front edge of the balcony
G0, FOOT, F2, F3, TOP = .08, .33, 3.07, 5.72, 8.77                      # ground slab, concrete foot, floors, roof edge
V2 = VARIANT == 2; H = House(B, X0, X1, YF, YB); IN = House(B, X0, X1, YR, YB); PL = "plaster_cream"; mid = X0+X1
def fx(a, b): return (mid-b, mid-a) if V2 else (a, b)                   # V2: the front is mirrored
def up(h, f, a, b, z0, z1, c=PL, o=0): h.wall(f, c, a, b, z0, z1, o)
B.block("concrete", (-3.08, -4.48, 0), (3.08, 4.48, G0))
# ================================================================ front: ground floor
GA, GB, GT, GY = -2.33, .57, 2.21, 1.30                                 # garage: left, right, height, back wall
EA, EB, ET, EY = .93, 2.56, 2.48, YF+.85                                # entrance
for a, b in (fx(X0, GA), fx(GB, EA)): up(H, "f", a, b, G0-.02, FOOT, "concrete"); up(H, "f", a, b, FOOT, GT)
up(H, "f", *fx(X0, EA), GT, ET); H.tiles("f", *fx(EB, X1), FOOT, ET); up(H, "f", *fx(EB, X1), G0-.02, FOOT, "concrete")
def niche(a, b, y1, z0, z1, tiled):                                     # walls, ceiling of an opening that starts at the front
    J = House(B, b, a, YF, y1)                                          # turned inside out: "r" is the left wall
    for f in "rl":
        if tiled: J.tiles(f, YF, y1, z0, z1)
        else: up(J, f, YF, y1, z0, FOOT, "concrete"); up(J, f, YF, y1, FOOT, z1)
    B.skin([B.slope(PL, [(a, y1, z1), (b, y1, z1), (b, YF, z1), (a, YF, z1)])]); return J
a, b = fx(GA, GB); niche(a, b, GY, G0-.02, GT, False); K = House(B, a, b, GY, GY); up(K, "f", a, b, G0-.02, FOOT, "concrete"); up(K, "f", a, b, FOOT, GT)
B.skin([B.slope("slab_in", [(a, YF, G0+.004), (b, YF, G0+.004), (b, GY, G0+.004), (a, GY, G0+.004)])])
d = fx(-.25, .42); K.box("f", "ac", *d, -.01, .03, G0, 2.02, "wb"); K.box("f", "iron", d[0]+.06, d[0]+.12, .02, .07, 1.0, 1.06, "w")
w = House(B, b, a, YF, GY); s = "r" if V2 else "l"; w.meter(s, YF+1.45, 1.10, .40, .56, .18, "ac"); w.pipe(s, [(YF+1.45, G0), (YF+1.45, 1.12)], .03, .08, "tank_cream", 3)      # box on the wall inside
H.box("f", "zinc", a, b, -.10, -.03, GT-.09, GT+.02, "k")               # rail of the garage door
a, b = fx(EA, EB); niche(a, b, EY, G0-.02, ET, True); E = House(B, a, b, EY, EY); E.tiles("f", a, b, G0-.02, ET); B.block("concrete", (a+.01, YF-.24, G0-.02), (b-.01, EY+.02, .22), "bk")
d = fx(1.26, 2.12); E.box("f", "steel_dk", d[0]-.06, d[1]+.06, -.01, .05, .2, 2.33, "wb"); B.skin([art(B, "door_home", [E.at("f", p, .055, z) for p, z in ((d[0], .22), (d[1], .22), (d[1], 2.27), (d[0], 2.27))], V2)]); m = fx(2.24, 2.42); E.box("f", "steel_dk", *m, -.01, .05, 1.20, 1.46, "w")
def light(h, f, a, z, part=None): h.box(f, "steel_dk", a-.09, a+.09, -.01, .15, z+.10, z+.17, "w"); h.box(f, "bulb", a-.07, a+.07, .01, .13, z-.09, z+.11, "tw", part)      # part L: Neon; else a glowing colour of the sheet
light(E, "f", sum(m)/2, 1.90, L)
# ================================================================ front: upper floors
CA, CB = fx(.64, X1); H.tiles("f", CA, CB, ET, TOP-.14)                 # the tiled part with the two narrow windows
n = fx(1.45, 2.04)
for z in (3.77, 6.53): H.window("f", *n, z, z+.58, ["pane_lit"]); H.window("f", *n, z+.62, z+1.17, ["pane_lit"])
RA, RB = fx(X0, .64); OA, OB = fx(X0, .70); inner = "r" if V2 else "l"; W = House(B, CA, CB, YF, YB); side = "r" if V2 else "l"
def slab(z0, z1, y0):                                                   # tiled balcony edge with a concrete top
    Q = House(B, OA, OB, y0, YB); Q.tiles("f", OA, OB, z0, z1-.06); Q.tiles(side, y0, YR, z0, z1-.06); Q.tiles("l" if V2 else "r", y0, YF, z0, z1-.06); B.block("concrete", (OA-.03, y0-.03, z1-.07), (OB+.03, YR+.02, z1), "k")
    B.skin([B.slope(PL, [(OA, YR, z0), (OB, YR, z0), (OB, y0, z0), (OA, y0, z0)])])
H.tiles("f", RA, RB, 8.10, TOP-.14); H.tiles(side, YF, YR, 8.10, TOP-.14); B.skin([B.slope(PL, [(RA, YR, 8.10), (RB, YR, 8.10), (RB, YF, 8.10), (RA, YF, 8.10)])])      # edge of the roof
def rail(z):
    e = OA+.05 if not V2 else OB-.05; q = OB-.05 if not V2 else OA+.05; y = YO+.05
    for h, t, s0, s1 in ((z+.86, .06, "", "fk"), (z+.10, .04, "bk", "fkb")): B.block("frame", (min(e, q)-.03, y-.03, h), (max(e, q)+.03, y+.03, h+t), s0); B.block("frame", (e-.03, y, h), (e+.03, YR+.02, h+t), s1)
    for p in (e, (e+q)/2, q): B.block("frame", (p-.025, y-.025, z-.03), (p+.025, y+.025, z+.88), "bt")
    def bar(p, t, o): t, o = Vector(t)*.018, Vector(o)*.02; p = Vector(p); g = Vector((0, 0, .77)); B.skin([flat(B, "zinc", [i, j, j+g, i+g]) for i, j in ((p-t-o, p+o), (p+o, p+t-o))])
    N = 16
    for i in range(1, N):
        if i != N//2: bar((min(e, q)+abs(q-e)*i/N, y, z+.12), (1, 0, 0), (0, -1, 0))
    k = -1 if not V2 else 1
    for i in range(1, 6): bar((e, y+(YR-y)*i/6, z+.12), (0, k, 0), (k, 0, 0))
W.tiles(inner, YF, YR, F2, 8.10)
if not V2:
    slab(ET, F2, YO); slab(5.28, F3, YO+.06); up(IN, "f", RA, RB, F2-.02, 5.30); up(IN, "f", RA, RB, F3-.02, 8.12); rail(F2)
    IN.window("f", -1.76, -.28, 3.12, 4.87, ["pane_curtain", "-pane_curtain"]); IN.window("f", -1.76, -.28, 6.57, 7.60, ["pane_curtain", "-pane_curtain"]); light(IN, "f", 0, 4.62); IN.ac("f", .14, F2-.01, .78, .56, .30, .10, False, 8)
else:
    slab(5.13, F3, YO); up(H, "f", RA, RB, ET-.02, 5.15); up(H, side, YF, YR, ET-.02, 5.15); up(IN, "f", RA, RB, F3-.02, 8.12); rail(F3)
    a, b = fx(-2.10, -.10); H.window("f", a, b, 3.45, 4.80, ["pane_curtain", "pane_lit", "-pane_curtain"]); H.box("f", "zinc", a-.15, b+.15, -.01, .30, 4.92, 4.98, "w")
    a, b = fx(-1.76, -.28); IN.window("f", a, b, F3+.05, 7.52, ["pane_curtain", "-pane_curtain"]); light(IN, "f", fx(0, 0)[0], 7.27); IN.ac("f", fx(.14, .14)[0], F3-.01, .78, .56, .30, .10, False, 8)
# ================================================================ sides and back: a concrete foot, one row of plaster a floor, tiled strips
def face(f, tiled, plain):
    up(H, f, min(a for a, b in tiled+plain), max(b for a, b in tiled+plain), G0-.02, FOOT, "concrete")
    for a, b in tiled: H.tiles(f, a, b, FOOT, TOP-.14)
    for a, b in plain:
        for z0, z1 in ((FOOT, 2.95), (2.95, F3), (F3, TOP-.14)): up(H, f, a, b, z0, z1)
T = ((2.69, YB),); 
if not V2: face("l", T, ((YR, 2.69),)); up(H, "l", YF, YR, G0-.02, FOOT, "concrete"); up(H, "l", YF, YR, FOOT, ET+.02); face("r", ((YF, -2.40), (2.60, YB)), ((-2.40, 2.60),))
else: face("l", ((YF, -2.40), (2.69, YB)), ((-2.40, 2.69),)); face("r", ((2.60, YB),), ((YR, 2.60),)); up(H, "r", YF, YR, G0-.02, FOOT, "concrete"); up(H, "r", YF, YR, FOOT, ET+.02)
face("k", ((.69, X1),), ((X0, .69),))
def cap(f, a, z): p = [H.at(f, a+u, -.01, z+v) for u, v in ((-.09, -.07), (.09, -.07), (0, .10))]; t = H.at(f, a, .14, z-.05); p = p if f in "fr" else [p[1], p[0], p[2]]; B.skin([flat(B, "zinc", [p[0], p[1], t]), flat(B, "zinc", [p[1], p[2], t]), flat(B, "zinc", [p[2], p[0], t])])      # vent
def down(f, a, z1=8.05): H.pipe(f, [(a, G0-.02), (a, z1)], .055, .09, "zinc", 4); H.box(f, "zinc", a-.10, a+.10, -.01, .19, z1-.02, z1+.22, "w")
CU, UC = "pane_curtain", "-pane_curtain"
H.window("l", 1.14, 1.64, 6.71, 7.62, ["pane_lit"], skip="wt"); H.window("l", -2.21, -.77, 6.65, 7.62, [CU, UC], skip="wt"); H.window("l", 2.05, 2.56, 4.07, 4.84, ["pane_lit"], skip="wt"); H.window("l", .79, 1.31, 4.07, 4.84, ["pane_lit"], skip="wt"); H.window("l", -2.21, -.77, 3.86, 4.84, [CU, UC], skip="wt"); H.window("l", .27, .81, 1.26, 2.10, ["pane_slats"])
AC = dict(w=.80, h=.56, d=.38, gap=-.01, foot=False, n=8)
H.ac("l", -1.81, 5.93, **AC); H.ac("l", 2.27, 3.32, **AC); H.meter("l", 2.29, 1.13, .48, .72, .22, "ac"); [H.pipe("l", [(a, G0-.02), (a, 1.15)], .03, .10, "tank_cream", 3) for a in (2.29,)]
H.meter("l", -2.44, 1.27, .24, .48, .14); H.meter("l", -1.92, 1.35, .20, .40, .12); H.pipe("l", [(-1.92, G0-.02), (-1.92, 1.36)], .03, .012, "tank_cream", 3); cap("l", 1.40, 7.92); cap("l", 1.10, 5.12); down("l", -2.93)
H.pipe("l", [(1.75, 4.95), (1.75, 2.72), (-2.66, 2.72), (-2.66, 1.28), (-2.50, 1.28)], .03, .012, "tank_cream", 3); H.pipe("l", [(-2.40, 7.72), (-2.40, 2.80), (1.66, 2.80)], .03, .012, "tank_cream", 3)
H.window("r", -2.02, -1.46, 6.74, 7.62, ["pane_slats"], skip="wt"); H.window("r", .97, 2.50, 6.68, 7.62, [CU, UC], skip="wt"); H.window("r", .27, .81, 3.96, 4.84, ["pane_dark"], skip="wt"); H.window("r", -2.02, -.56, 1.15, 2.13, ["pane_bars", "-pane_bars"], d=.12); H.window("r", 1.17, 1.74, 1.20, 2.09, ["pane_dark"])
H.meter("r", -2.85, 1.30, .24, .48, .14); [cap("r", a, z) for a, z in ((-1.78, 7.92), (.54, 5.12), (1.44, 2.38))]; H.pipe("r", [(-2.18, 7.75), (-2.18, 5.60), (-3.05, 5.60)], .03, .012, "tank_cream", 3); H.pipe("r", [(-2.18, 4.98), (-2.18, 2.70), (-3.15, 2.70), (-3.15, G0-.02)], .03, .012, "tank_cream", 3)
H.window("k", -.54, .56, 6.80, 7.58, ["pane_lit", "pane_dark"], skip="wt"); H.window("k", -.54, .56, 4.03, 4.83, ["pane_dark", "-pane_dark"], skip="wt"); H.window("k", -.54, .56, 1.16, 2.05, ["pane_bars", "-pane_bars"], d=.12); H.box("k", "zinc", .20, .48, -.01, .22, 2.24, 2.50, "w")
H.ac("k", -1.73, 5.93, **AC); H.meter("k", -1.66, 1.08, .46, .75, .22, "ac"); [H.pipe("k", [(a, G0-.02), (a, 1.10)], .03, .10, "tank_cream", 3) for a in (-1.66,)]; cap("k", -.26, 7.90); cap("k", -.26, 5.12); down("k", 2.58); down("k", -2.36)
H.pipe("k", [(-.80, 3.35), (-.80, 2.78), (-2.12, 2.78), (-2.12, .75), (-1.80, .75)], .03, .012, "tank_cream", 3); H.pipe("k", [(-1.33, 8.80), (-1.33, 7.85)], .04, .015, "tank_cream", 3)
# ================================================================ roof
RZ, w = 8.46, .22; o = .03
for lo, hi, s in (((X0-o, YF-o), (X1+o, YF+w), ""), ((X0-o, YB-w), (X1+o, YB+o), ""), ((X0-o, YF+w), (X0+w, YB-w), "fk"), ((X1-w, YF+w), (X1+o, YB-w), "fk")): B.block("zinc", (*lo, TOP-.15), (*hi, TOP), "b"+s)
R = House(B, X1-w, X0+w, YB-w, YF+w)                                    # inside of the edge
B.skin([B.sheet("slab_in", p, q, RZ-.01, TOP-.14) for p, q in (((X0+w, YB-w), (X1-w, YB-w)), ((X1-w, YF+w), (X0+w, YF+w)), ((X0+w, YF+w), (X0+w, YB-w)), ((X1-w, YB-w), (X1-w, YF+w)))])
ys = np.linspace(YF+w, YB-w, 4); B.skin([B.slope("slab_in", [(X0+w, a, RZ), (X1-w, a, RZ), (X1-w, b, RZ), (X0+w, b, RZ)]) for a, b in zip(ys, ys[1:])])
B.block("ac", (-2.15, 2.50, RZ-.02), (-1.50, 3.30, 9.24), "b"); B.block("zinc", (-2.10, 1.10, RZ-.02), (-1.40, 1.80, RZ+.10), "b"); B.block("ac", (.95, 3.05, RZ-.02), (1.75, 3.45, 8.98), "b"); tube(B, "zinc", [(.97, 3.25, 8.74), (.35, 3.25, 8.74), (.35, 3.25, RZ-.02)], .14, 6)
finish(B, L); print("BUILT parts", [sum(len(f)-2 for f in p.f) for p in (B, L)])
