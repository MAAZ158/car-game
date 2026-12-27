# Kita tiny bar after the owner's picture: old two-storey wooden house, open sliding door, red lantern, real bar room downstairs. V2: other front.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Kita"))
from kita import *
s = kita_sheet(); inside(); B, R, L = Wood("Body"), Wood("Rooms"), Wood("Lamps"); m = -1 if VARIANT == 2 else 1      # V2: the front mirrored
px = s.px.copy()                                                        # honey wood version, the same file as Kita_House makes
for k in ("oak", "siding", "wains", "rafter"): _, x, y, w, h, _ = REG[k]; px[y:y+h, x:x+w] = np.clip(px[y:y+h, x:x+w]*np.array((1.45, 1.42, 1.30)), 0, 1)
write_png(os.path.join(TEX, "Kita_Sheet_Honey.png"), px)
X, YF, YB = 2.0, -2.25, 2.45
G1, FL, XR, YE, ZE, ZR, T = .22, 3.10, 2.36, 2.94, 5.0, 6.0, .14
roof = lambda y: ZR-(ZR-ZE)/YE*abs(y); WT, WF = roof(YB)-.09, roof(YF)-.09
F, K, LS, RS = Side(B, "f", X, -YF), Side(B, "k", X, YB), Side(B, "l", X, 0), Side(B, "r", X, 0)      # left: a = -y, right: a = y
D0, D1 = sorted((m*-1.0, m*.45)); W0, W1 = sorted((m*.75, m*1.75))     # doorway (1.45 wide, 2.58 high), lattice window
B.block("ashlar", (-X-.06, YF-.06, 0), (X+.06, YB+.06, G1), "b"); B.block("ashlar", (-2.22, -2.88, 0), (2.22, YF-.05, .05), "b")      # stone foot, paving in front
# ---------------------------------------------------------------- walls
w = []; q = lambda S, k, a0, a1, z0, z1, v=(0, 1): w.append(S.quad(k, a0, a1, z0, z1, v=v))
q(F, "siding", -X, D0, G1-.02, FL); q(F, "siding", D1, X, G1-.02, FL); q(F, "siding", D0, D1, 2.80, FL, (.85, 1)); q(F, "siding", -X, X, FL, 4.55, (0, .5)); q(F, "stucco", -X, X, 4.55, WF, (.2, .35))
for S, a0, a1, top in ((LS, -YB, -YF, None), (RS, YF, YB, None), (K, -X, X, WT)):
    q(S, "siding", a0, a1, G1-.02, 1.0 if S is not K else FL, (0, .3 if S is not K else 1))
    if S is not K: q(S, "stucco", a0, a1, 1.0, FL, (0, .45))
    q(S, "stucco", a0, a1, FL, WT, (.4, .85))
for S, a0, a1 in ((LS, -YB, -YF), (RS, YF, YB)): w.append(B.st("stucco", [S.at(a0, 0, WT), S.at(a1, 0, WT), S.at(0, 0, ZR-.10)], (0, a1-a0, -a0), (.1, .1, .45)))
B.skin(w)
def bar(S, a0, a1, z, h=.12): S.box("oak", a0, a1, -.01, .05, z-h/2, z+h/2, "we")
def post(S, a, z0, z1, wd=.12, o0=-.01): S.box("oak", a-wd/2, a+wd/2, o0, .055, z0, z1)
for sx in (-1, 1):
    for y, t in ((YF, WF), (YB, WT)): B.block("oak", (sx*X-.08, y-.08, G1-.02), (sx*X+.08, y+.08, t), "bt")
for S, a0, a1 in ((F, -X, X), (LS, -YB, -YF), (RS, YF, YB), (K, -X, X)):
    bar(S, a0, a1, FL, .16); bar(S, a0, a1, (WF if S is F else WT)-.04, .14)
    if S is not F: bar(S, a0, a1, 1.0, .08); bar(S, a0, a1, 4.15, .08); [post(S, a, G1, WT-.08) for a in (-.9, .9)]
for S in (LS, RS): post(S, .1, WT, ZR-.18, .14)
for a in (D0-.06, D1+.06): post(F, a, G1, 2.86, .12, -.12)              # door posts reach the inner wall
F.box("oak", D0-.12, D1+.12, -.12, .06, 2.80, 2.92, "e")
# ---------------------------------------------------------------- roofs
r = []
for sy in (-1, 1):
    x0, x1 = (-XR, XR) if sy < 0 else (XR, -XR); Q = lambda k, x: (x, sy*YE*(1-k), ZE+(ZR-ZE)*k)
    for k0, k1 in ((0, .5), (.5, 1)): r.append(B.st("tile", [Q(k0, x0), Q(k0, x1), Q(k1, x1), Q(k1, x0)], 2*XR, (0, .72)))
    r.append(B.st("eavetile", [(x0, sy*YE, ZE-T), (x1, sy*YE, ZE-T), (x1, sy*YE, ZE), (x0, sy*YE, ZE)], 2*XR)); r.append(B.st("rafter", [(x0, 0, ZR-T), (x1, 0, ZR-T), (x1, sy*YE, ZE-T), (x0, sy*YE, ZE-T)], 2*XR, (1, 1, 0, 0)))
    for x in (-XR+.05, XR-.05): B.beam("oak", (x, sy*YE, ZE-.05), (x, 0, ZR-.05), .12, .22)
    B.block("copper", tuple(map(min, (-XR+.08, sy*(YE-.03), ZE-.22), (XR-.08, sy*YE, ZE-.10))), tuple(map(max, (-XR+.08, sy*(YE-.03), ZE-.22), (XR-.08, sy*YE, ZE-.10))), "")
B.skin(r); B.block("ridge", (-XR-.02, -.15, ZR-.06), (XR+.02, .15, 6.12), "b")
for sx in (-1, 1): B.block("tilecap", (sx*XR-.10, -.20, ZR-.02), (sx*XR+.10, .20, 6.16), "b")
XP, YP, ZPE, ZPT = 2.22, -2.90, 2.78, 3.18                              # small tiled roof over the ground floor
B.skin([B.st("tile", [(-XP, YP, ZPE), (XP, YP, ZPE), (XP, YF+.02, ZPT+.01), (-XP, YF+.02, ZPT+.01)], 2*XP, (0, .35)), B.st("eavetile", [(-XP, YP, ZPE-T), (XP, YP, ZPE-T), (XP, YP, ZPE), (-XP, YP, ZPE)], 2*XP),
        B.st("rafter", [(-XP, YF, ZPT-T), (XP, YF, ZPT-T), (XP, YP, ZPE-T), (-XP, YP, ZPE-T)], 2*XP, (1, 1, 0, 0)), B.st("oak", [(XP, YP, ZPE-T), (XP, YF, ZPT-T), (XP, YF, ZPT), (XP, YP, ZPE)], .7),
        B.st("oak", [(-XP, YF, ZPT-T), (-XP, YP, ZPE-T), (-XP, YP, ZPE), (-XP, YF, ZPT)], .7)])
B.block("copper", (-XP, YP-.08, ZPE-.24), (XP, YP+.03, ZPE-.11), ""); B.block("ridge", (-XP, YF-.12, ZPT-.04), (XP, YF+.01, ZPT+.08), "bk")
F.box("signboard", -.70, .70, -.01, .10, 3.24, 3.62, "w")             # blank board on the small roof
# ---------------------------------------------------------------- windows, front details
def window(S, a0, a1, z0, z1, key, n=2, d=.06):
    S.box("oak", a0-.06, a1+.06, -.01, d, z0-.06, z1+.06, "w")
    if key.startswith("sash"): cw = (a1-a0)/n; B.skin([B.art(key, [S.at(a, d+.004, z) for a, z in ((a0+i*cw, z0), (a0+(i+1)*cw, z0), (a0+(i+1)*cw, z1), (a0+i*cw, z1))], i % 2 == 1) for i in range(n)])
    elif key.startswith("shoji"): B.skin([S.leaves(key, a0, a1, z0, z1, n, o=d+.004)])
    else: B.skin([S.quad(key, a0, a1, z0, z1, o=d+.004)])
def rail(S, a0, a1, z, h=.34, o=.24, n=5):
    S.box("oak", a0, a1, -.01, o, z-.05, z, ""); S.box("oak", a0, a1, o-.04, o, z+h-.04, z+h, "e")
    for i in range(n+1): a = a0+.03+(a1-a0-.06)*i/n; S.box("oak", a-.02, a+.02, o-.04, o-.005, z-.01, z+h-.01, "bt")
window(F, W0, W1, 1.05, 2.45, "bars"); window(F, -.80, .80, 3.62, 4.40, "shoji", 3); rail(F, -.92, .92, 3.55)
L0, L1 = sorted((m*-1.90, m*-1.12)); F.box("oak", L0, L1, .02, .07, G1, 2.70, ""); B.skin([F.quad("bars", L0+.06, L1-.06, .40, 2.62, .074)])      # sliding door, open
x = m*-1.52; B.beam("iron", (x, YF+.01, 2.55), (x, -2.60, 2.55), .04); B.block("iron", (x-.09, -2.69, 2.36), (x+.09, -2.51, 2.42), ""); B.beam("iron", (x, -2.60, 2.40), (x, -2.60, 2.57), .025); B.lantern(x, -2.60, 2.40, .24, .52, 8, "lantern_red")
c0, c1 = sorted((m*.75, m*1.85)); B.block("oak", (c0, YF-.42, .42), (c1, YF-.10, .48), ""); [B.block("oak", (a-.04, YF-.40, .03), (a+.04, YF-.12, .43), "bt") for a in (c0+.12, c1-.12)]      # bench
window(LS, -.6, .6, 1.40, 2.30, "sash_bars_lit"); window(LS, -1.25, .05, 3.55, 4.35, "sash_lit"); rail(LS, -1.35, .15, 3.48, .30, .20, 4)
window(RS, -.9, .3, 1.40, 2.30, "sash_bars"); window(RS, -.5, .9, 3.55, 4.35, "sash_dark")
window(K, .35, 1.15, G1+.02, 2.30, "wains", 1); window(K, -1.0, .6, 3.60, 4.30, "sash_bars")
RS.box("unit", .85, 1.65, .10, .40, G1+.05, G1+.60, ""); B.skin([B.art("fan", [RS.at(a, .405, z) for a, z in ((.87, G1+.07), (1.63, G1+.07), (1.63, G1+.58), (.87, G1+.58))])]); [RS.box("iron", a-.03, a+.03, -.01, .38, G1-.02, G1+.06, "") for a in (.95, 1.55)]
for a in (-1.55, -1.15): RS.box("meterbox", a-.14, a+.14, -.01, .15, 1.45, 1.90, "w")
K.box("meterbox", -1.55, -1.20, -.01, .14, 1.40, 1.85, "w"); K.box("meterbox", -.55, -.25, -.01, .14, 2.45, 2.80, "w")
B.tube("copper", [(m*(XP-.10), YP-.025, ZPE-.18), (m*(XP-.10), YP-.025, .03)], .04, 4)
for sx in (-1, 1): B.tube("copper", [(sx*(XR-.30), YE-.015, ZE-.16), (sx*(XR-.30), YE-.015, 4.65), (sx*(X+.07), YB+.07, 4.40), (sx*(X+.07), YB+.07, G1-.02)], .04, 4)
# ---------------------------------------------------------------- the bar room
IX, Y0, Y1, FZ, CE = 1.90, YF+.02, 1.00, .26, 2.95
R.block("boards", (-IX, YF, G1-.02), (IX, Y1+.05, FZ), "b"); R.block("ceiling", (-IX, YF+.02, CE), (IX, Y1+.10, CE+.05), "t")
R.block("plaster", (-IX, Y1, FZ-.01), (IX, Y1+.10, CE+.01), "bt"); [R.block("plaster", tuple(map(min, (s_*IX, Y0, FZ-.01), (s_*(IX+.06), Y1+.10, CE+.01))), tuple(map(max, (s_*IX, Y0, FZ-.01), (s_*(IX+.06), Y1+.10, CE+.01))), "bt") for s_ in (-1, 1)]
for a, b, z0, z1 in ((-IX, D0-.10, FZ-.01, CE), (D1+.10, IX, FZ-.01, CE), (D0-.12, D1+.12, 2.90, CE)): R.block("plaster", (a, Y0, z0), (b, Y0+.06, z1), "bt")      # inside of the front wall
R.block("slats", (-IX+.02, Y1-.02, FZ-.01), (IX-.02, Y1, 1.0), "bk")
R.block("wood", (-1.55, -.35, FZ-.01), (1.55, .08, 1.0), "b"); R.block("cognac", (-1.62, -.46, 1.0), (1.62, .12, 1.06), "")      # counter
for x in (-1.24, -.62, 0, .62, 1.24): R.cyl("dark", (x, -.80, FZ-.01), (x, -.80, .70), .035, 6); R.cyl("wood", (x, -.80, .68), (x, -.80, .76), .16, 8)
R.block("dark", (-1.6, .66, FZ-.01), (1.6, Y1+.01, .92), "bk")
def bottles(z, n, seed):
    qq = np.random.RandomState(seed)
    for i in range(n): x = -1.45+2.9*i/(n-1); h = qq.uniform(.16, .28); R.block(("teal", "green", "cognac", "glass", "cream", "white")[qq.randint(6)], (x-.04, .86, z-.005), (x+.04, .94, z+h), "b")
for z, sd in ((1.40, 1), (1.82, 2)): R.block("wood", (-1.62, .80, z-.04), (1.62, Y1+.01, z), "k"); bottles(z, 9, sd)
bottles(1.06, 4, 3) if 0 else [R.block("white", (x-.05, -.20, 1.059), (x+.05, -.10, 1.12), "b") for x in (-.9, .3)]      # two cups on the counter
R.cyl("lampshade", (0, -.12, 2.42), (0, -.12, 2.60), .24, 8, .07); R.block("black", (-.012, -.132, 2.58), (.012, -.108, CE+.01), "bt"); L.block(None, (-.06, -.18, 2.36), (.06, -.06, 2.46), "")
R.block("wood", (D0-.12, YF-.09, 2.76), (D1+.12, YF-.03, 2.81), "")      # short cloth curtain over the door, three panels on a rod
for i in range(3): a = D0+.02+(D1-D0-.04)*i/3; R.block("navy", (a+.015, YF-.075, 2.25), (a+(D1-D0-.04)/3-.015, YF-.055, 2.77), "")
print("PARTS", {p.name: sum(len(f)-2 for f in p.f) for p in (B, R, L)}); finish(B, R, L, box=[((D0+.02, -2.9, .30), (D1-.02, -1.0, 2.22))])
