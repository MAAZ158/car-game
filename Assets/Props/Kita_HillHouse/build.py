# Kita slope house after the owner's picture: stone ground floor with garage, outside stair, two wooden floors with balconies, tiled gable roof.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Kita"))
from kita import *
s = kita_sheet(); B, L = Wood("Body"), Wood("Lamps")
px = s.px.copy()                                                        # honey wood version, the same file as Kita_House makes
for k in ("oak", "siding", "wains", "rafter"): _, x, y, w, h, _ = REG[k]; px[y:y+h, x:x+w] = np.clip(px[y:y+h, x:x+w]*np.array((1.45, 1.42, 1.30)), 0, 1)
write_png(os.path.join(TEX, "Kita_Sheet_Honey.png"), px)
X, YF, YB = 3.0, -3.0, 3.0                                              # walls: half width, front, back
P, FL, XR, YE, ZE, ZR, T = 2.80, 5.55, 4.10, 4.20, 7.65, 9.35, .14      # top of the stone floor, upper floor, gable end, eave, ridge, roof thickness
roof = lambda y: ZR-(ZR-ZE)/YE*abs(y); WT = roof(YB)-.09
F, K, LS, RS = Side(B, "f", X, -YF), Side(B, "k", X, YB), Side(B, "l", X, 0), Side(B, "r", X, 0)      # left: a = -y, right: a = y
B.block("ashlar", (-X+.01, YF+.01, 0), (X-.01, YB-.01, P+.02), "b")      # stone ground floor: core, faced with stone in three bands
B.skin([S.quad("ashlar", a0, a1, z0, z1, u=a0+i*1.7, v=(0, (z1-z0)/1.05)) for S, a0, a1 in ((Side(B, "f", X, -YF), -X, X), (Side(B, "k", X, YB), -X, X), (Side(B, "l", X, 0), YF, YB), (Side(B, "r", X, 0), YF, YB)) for i, (z0, z1) in enumerate(((0, .95), (.95, 1.90), (1.90, P+.02)))])
# ---------------------------------------------------------------- walls
w = []; q = lambda S, k, a0, a1, z0, z1, v=(0, 1): w.append(S.quad(k, a0, a1, z0, z1, v=v))
for S, a0, a1 in ((F, -X, X), (LS, YF, YB), (RS, YF, YB), (K, -X, X)): q(S, "siding", a0, a1, P, P+.95, (0, .32)); q(S, "stucco", a0, a1, P+.95, FL, (0, .5)); q(S, "stucco", a0, a1, FL, WT, (.4, .9))
for S in (LS, RS): w.append(B.st("stucco", [S.at(-X, 0, WT), S.at(X, 0, WT), S.at(0, 0, ZR-.10)], (0, 2*X, X), (.1, .1, .45)))
B.skin(w)
def bar(S, a0, a1, z, h=.12): S.box("oak", a0, a1, -.01, .05, z-h/2, z+h/2, "we")
def post(S, a, z0, z1, wd=.12): S.box("oak", a-wd/2, a+wd/2, -.01, .055, z0, z1)
for sx in (-1, 1):
    for y in (YF, YB): B.block("oak", (sx*X-.08, y-.08, P-.02), (sx*X+.08, y+.08, WT), "bt")
for S in (F, LS, RS, K):
    bar(S, -X, X, P+.05, .10); bar(S, -X, X, P+.95, .08); bar(S, -X, X, FL, .16); bar(S, -X, X, WT-.04, .14); bar(S, -X, X, 6.85, .08)
    [post(S, a, P, WT-.08) for a in ((-1.47, .37) if S is F else (-1.5, 1.5))]
for S in (LS, RS): post(S, 0, WT, ZR-.18, .14); S.box("oak", -2.1, 2.1, -.01, .05, 8.65, 8.75, "we")
# ---------------------------------------------------------------- roofs
r = []
for sy in (-1, 1):
    x0, x1 = (-XR, XR) if sy < 0 else (XR, -XR); Q = lambda k, x: (x, sy*YE*(1-k), ZE+(ZR-ZE)*k)
    for k0, k1 in ((0, 1/3), (1/3, 2/3), (2/3, 1)): r.append(B.st("tile", [Q(k0, x0), Q(k0, x1), Q(k1, x1), Q(k1, x0)], 2*XR, (0, .70)))
    r.append(B.st("eavetile", [(x0, sy*YE, ZE-T), (x1, sy*YE, ZE-T), (x1, sy*YE, ZE), (x0, sy*YE, ZE)], 2*XR)); r.append(B.st("rafter", [(x0, 0, ZR-T), (x1, 0, ZR-T), (x1, sy*YE, ZE-T), (x0, sy*YE, ZE-T)], 2*XR, (1, 1, 0, 0)))
    for x in (-XR+.05, XR-.05): B.beam("oak", (x, sy*YE, ZE-.05), (x, 0, ZR-.05), .14, .24)
    B.block("copper", tuple(map(min, (-XR+.1, sy*(YE-.03), ZE-.22), (XR-.1, sy*(YE+.0), ZE-.10))), tuple(map(max, (-XR+.1, sy*(YE-.03), ZE-.22), (XR-.1, sy*(YE+.0), ZE-.10))), "")
B.skin(r); B.block("ridge", (-XR-.02, -.17, ZR-.06), (XR+.02, .17, 9.52), "b")
for sx in (-1, 1): B.block("tilecap", (sx*XR-.12, -.24, ZR-.02), (sx*XR+.12, .24, 9.52), "b")      # ridge end tiles
XP, YP, ZPE, ZPT = 3.30, -4.02, 5.18, 5.62                              # small tiled roof over the lower balcony
B.skin([B.st("tile", [(-XP, YP, ZPE), (XP, YP, ZPE), (XP, YF+.02, ZPT+.01), (-XP, YF+.02, ZPT+.01)], 2*XP, (0, .48)), B.st("eavetile", [(-XP, YP, ZPE-T), (XP, YP, ZPE-T), (XP, YP, ZPE), (-XP, YP, ZPE)], 2*XP),
        B.st("rafter", [(-XP, YF, ZPT-T), (XP, YF, ZPT-T), (XP, YP, ZPE-T), (-XP, YP, ZPE-T)], 2*XP, (1, 1, 0, 0)), B.st("oak", [(XP, YP, ZPE-T), (XP, YF, ZPT-T), (XP, YF, ZPT), (XP, YP, ZPE)], 1.),
        B.st("oak", [(-XP, YF, ZPT-T), (-XP, YP, ZPE-T), (-XP, YP, ZPE), (-XP, YF, ZPT)], 1.)])
B.block("copper", (-XP, YP-.08, ZPE-.24), (XP, YP+.03, ZPE-.11), ""); B.block("ridge", (-XP, YF-.12, ZPT-.04), (XP, YF+.01, ZPT+.08), "bk")
# ---------------------------------------------------------------- balconies and the outside stair
YD, XS = -3.85, -4.15                                                   # front of the lower balcony, outer side of the stair
B.block("decking", (XS, YD, P-.08), (X, YF+.02, P+.04), "")
for x in (-1.5, 1.5, 2.9): B.beam("oak", (x, YF+.02, P-.70), (x, YD+.12, P-.06), .10, .12)      # brackets under the balcony
def rail(a, b, h=1.0, n=8):
    a, b = Vector(a), Vector(b); B.beam("oak", a+Vector((0, 0, h)), b+Vector((0, 0, h)), .08, .07); B.beam("oak", a+Vector((0, 0, .12)), b+Vector((0, 0, .12)), .05, .05)
    for i in range(n+1): p = a+(b-a)*i/n; B.block("oak", (p.x-.03, p.y-.03, p.z-.01), (p.x+.03, p.y+.03, p.z+h-.02), "b" if i in (0, n) else "bt") if i in (0, n) or 1 else 0
rail((XS+.04, YD+.04, P+.04), (X-.04, YD+.04, P+.04), n=14); rail((X-.04, YD+.04, P+.04), (X-.04, YF-.02, P+.04), n=2); rail((XS+.04, YD+.04, P+.04), (XS+.04, -1.80, P+.04), n=4)
N, Y0, Y1 = 16, 3.0, -1.80                                              # stair: bottom at the back, top at the front landing
w = []; ys = [Y0+(Y1-Y0)*i/N for i in range(N+1)]
for i in range(N):
    z = P*(i+1)/N; B.block("ashlar", (XS, min(ys[i], ys[i+1])-.02, z-.30), (-X+.01, max(ys[i], ys[i+1]), z), "bk" if i else "b")
w.append(B.st("ashlar", [(XS, Y0, 0), (XS, Y1, 0), (XS, Y1, P-.30)], (0, 4.8, 4.8), (0, 0, .9))); B.skin(w); B.block("ashlar", (XS, Y1-.01, 0), (-X+.01, YF-.85, P-.08), "b")
rail((XS+.04, Y0-.15, P/N), (XS+.04, Y1, P), n=6)
F.box("oak", -1.40, 1.40, -.01, .32, 5.78, 5.84, ""); F.box("oak", -1.40, 1.40, .27, .32, 6.36, 6.42, "e")      # upper balcony
for i in range(7): a = -1.37+2.74*i/6; F.box("oak", a-.025, a+.025, .275, .315, 5.83, 6.37, "bt")
# ---------------------------------------------------------------- windows, doors, garage
def window(S, a0, a1, z0, z1, key, n=2, d=.06):
    S.box("oak", a0-.06, a1+.06, -.01, d, z0-.06, z1+.06, "w")
    if key.startswith("sash"): cw = (a1-a0)/n; B.skin([B.art(key, [S.at(a, d+.004, z) for a, z in ((a0+i*cw, z0), (a0+(i+1)*cw, z0), (a0+(i+1)*cw, z1), (a0+i*cw, z1))], i % 2 == 1) for i in range(n)])
    elif key.startswith("shoji"): B.skin([S.leaves(key, a0, a1, z0, z1, n, o=d+.004)])
    else: B.skin([S.quad(key, a0, a1, z0, z1, o=d+.004)])
window(F, -2.55, -1.65, P+.06, 4.90, "wains", 1); window(F, -1.25, .20, 3.60, 4.85, "bars"); window(F, .58, 2.70, P+.12, 4.85, "shoji", 4)
window(F, -1.25, 1.25, 6.10, 7.30, "shoji", 4); window(F, -2.62, -1.88, 6.30, 7.20, "sash_bars_lit"); window(F, 1.88, 2.62, 6.30, 7.20, "sash_lit")
window(LS, -.5, 1.0, 3.65, 4.80, "bars"); window(LS, -1.3, .2, 6.25, 7.25, "sash_lit"); window(RS, -1.0, .5, 3.65, 4.70, "sash_bars"); window(RS, .6, 2.1, 6.25, 7.20, "sash_dark"); window(RS, -2.2, -1.2, 6.30, 7.20, "sash_lit")
window(K, -1.7, -.4, 3.65, 4.70, "sash_bars"); window(K, .4, 1.9, 6.25, 7.20, "sash_dark"); window(K, -2.4, -1.6, 6.35, 7.10, "sash_bars_lit")
F.box("iron", .40, 2.60, -.01, .06, 0, 2.38, "wb"); B.skin([B.fl("meterbox", [F.at(a, .064, z) for a, z in ((.48, .01), (2.52, .01), (2.52, 2.28), (.48, 2.28))])]); [F.box("iron", .48, 2.52, .06, .085, z-.02, z+.02, "we") for z in (.55, 1.10, 1.65)]      # garage door
F.box("unit", -1.30, -.50, .10, .40, 1.05, 1.65, ""); B.skin([B.art("fan", [F.at(a, .405, z) for a, z in ((-1.28, 1.07), (-.52, 1.07), (-.52, 1.63), (-1.28, 1.63))])]); [F.box("iron", a-.03, a+.03, -.01, .38, .98, 1.06, "") for a in (-1.2, -.6)]
K.box("meterbox", -.30, .30, -.01, .10, 1.40, 1.80, "w"); RS.box("meterbox", 1.6, 1.95, -.01, .15, 3.4, 3.9, "w")
for sy, y in ((-1, -YE+.015), (1, YE-.015)):                            # rain pipes on the right
    B.tube("copper", [(3.85, y, ZE-.16), (3.85, y, 7.25), (X+.07, sy*(X+.07), 6.95), (X+.07, sy*(X+.07), .02)], .045, 4)
B.beam("iron", (-2.05, YF+.01, 4.95), (-2.05, -3.30, 4.95), .04); B.block("iron", (-2.15, -3.40, 4.66), (-1.95, -3.20, 4.72), ""); B.beam("iron", (-2.05, -3.30, 4.70), (-2.05, -3.30, 4.97), .025); L.lantern(-2.05, -3.30, 4.70, .15, .34, 6)
B.tube("iron", [(1.8, 1.9, roof(1.9)-.10), (1.8, 1.9, roof(1.9)+.60)], .07, 6)
print("PARTS", {p.name: sum(len(f)-2 for f in p.f) for p in (B, L)}); finish(B, L)
