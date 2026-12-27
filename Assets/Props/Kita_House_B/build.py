# Kita town house, second design, after the owner's picture: lattice and paper front, tiled hood over the upper window, blank board, tiled roofs front and back, gable roof.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Kita"))
from kita import *
s = kita_sheet(); B, L = Wood("Body"), Wood("Lamps")
for name, wood, plaster in (("Honey", (1.45, 1.42, 1.30), None), ("Cream", None, (1.03, .99, .86))):      # versions of the shared sheet, only this house uses them
    px = s.px.copy()
    for k in (("oak", "siding", "wains", "rafter") if wood else ()): _, x, y, w, h, _ = REG[k]; px[y:y+h, x:x+w] = np.clip(px[y:y+h, x:x+w]*np.array(wood), 0, 1)
    if plaster:                                                         # boards become cream plaster, plaster a little warmer
        _, x, y, w, h, _ = REG["stucco"]; px[y:y+h, x:x+w] = np.clip(px[y:y+h, x:x+w]*np.array(plaster), 0, 1); st = px[y:y+h, x:x+w]
        _, x2, y2, w2, h2, _ = REG["siding"]; px[y2:y2+h2, x2:x2+w2] = st[(np.arange(h2)*h//h2)][:, :w2]*.97
    write_png(os.path.join(TEX, "Kita_Sheet_%s.png" % name), px)
X, YF, YB = 3.10, -3.60, 3.95                                           # walls: half width, front, back
G1, FL, XE, ZE, ZR, T = .30, 3.22, 3.52, 5.40, 7.05, .14                # top of the stone foot, upper floor, eave of the main roof, ridge, roof thickness
roof = lambda x: ZR-(ZR-ZE)/XE*abs(x); WT = roof(X)-.09                 # wall top, inside the roof
F, K, LS, RS = Side(B, "f", X, -YF), Side(B, "k", X, YB), Side(B, "l", X, 0), Side(B, "r", X, 0)      # left: a = -y, right: a = y
B.block("ashlar", (-X-.06, YF-.06, 0), (X+.06, YB+.06, G1), "b")
# ---------------------------------------------------------------- walls
w = []; q = lambda S, k, a0, a1, z0, z1, v=(0, 1): w.append(S.quad(k, a0, a1, z0, z1, v=v))
q(F, "siding", -X, X, G1-.02, FL); q(F, "wains", -X, X, FL, 3.66, (0, .9)); q(F, "stucco", -X, X, 3.66, WT, (.2, .6))
for S, a0, a1 in ((LS, -YB, -YF), (RS, YF, YB), (K, -X, X)): q(S, "wains", a0, a1, G1-.02, 1.10, (0, .9)); q(S, "stucco", a0, a1, 1.10, FL, (0, .45)); q(S, "wains", a0, a1, FL, 3.66, (0, .5)); q(S, "stucco", a0, a1, 3.66, WT, (.45, .85))
for S in (F, K): w.append(B.st("stucco", [S.at(-X, 0, WT), S.at(X, 0, WT), S.at(0, 0, ZR-.10)], (0, 2*X, X), (.1, .1, .45)))
B.skin(w)
def bar(S, a0, a1, z, h=.12): S.box("oak", a0, a1, -.01, .05, z-h/2, z+h/2, "we")
def post(S, a, z0, z1, wd=.12): S.box("oak", a-wd/2, a+wd/2, -.01, .055, z0, z1)
for sx in (-1, 1):
    for y in (YF, YB): B.block("oak", (sx*X-.08, y-.08, G1-.02), (sx*X+.08, y+.08, WT), "bt")      # corner posts
for S, a0, a1 in ((LS, -YB, -YF), (RS, YF, YB), (K, -X, X), (F, -X, X)):
    bar(S, a0, a1, FL, .16); bar(S, a0, a1, WT-.04, .14)
    if S is not F: bar(S, a0, a1, 1.10, .08); [post(S, a, G1, WT-.08) for a in ((-1.25, 1.25) if S is K else (-1.4, 1.2))]; bar(S, a0, a1, 4.35, .08)
for S in (F, K): post(S, 0, WT, ZR-.18, .14); S.box("oak", -1.9, 1.9, -.01, .05, 6.05, 6.15, "we")
# ---------------------------------------------------------------- roofs
r = []; ya, yb = YF-.45, YB+.45
for sx in (-1, 1):
    y0, y1 = (ya, yb) if sx > 0 else (yb, ya); P = lambda k, y: (sx*XE*(1-k), y, ZE+(ZR-ZE)*k)
    for k0, k1 in ((0, .5), (.5, 1)): r.append(B.st("tile", [P(k0, y0), P(k0, y1), P(k1, y1), P(k1, y0)], yb-ya, (0, .93)))
    r.append(B.st("eavetile", [(sx*XE, y0, ZE-T), (sx*XE, y1, ZE-T), (sx*XE, y1, ZE), (sx*XE, y0, ZE)], yb-ya)); r.append(B.st("rafter", [(0, y0, ZR-T), (0, y1, ZR-T), (sx*XE, y1, ZE-T), (sx*XE, y0, ZE-T)], yb-ya, (1, 1, 0, 0)))
    for y in (ya+.05, yb-.05): B.beam("oak", (sx*XE, y, ZE-.05), (0, y, ZR-.05), .14, .24)      # verge boards
    B.block("copper", tuple(map(min, (sx*(XE-.03), ya+.1, ZE-.22), (sx*(XE+.10), yb-.1, ZE-.10))), tuple(map(max, (sx*(XE-.03), ya+.1, ZE-.22), (sx*(XE+.10), yb-.1, ZE-.10))), "")
B.skin(r); B.block("ridge", (-.17, ya-.02, ZR-.06), (.17, yb+.02, 7.24), "b")
XP, YE, ZPE, ZPT = 3.36, -4.40, 2.98, 3.36                              # small roof over the ground floor in front
B.skin([B.st("tile", [(-XP, YE, ZPE), (XP, YE, ZPE), (XP, YF+.02, ZPT+.01), (-XP, YF+.02, ZPT+.01)], 2*XP, (0, .41)), B.st("eavetile", [(-XP, YE, ZPE-T), (XP, YE, ZPE-T), (XP, YE, ZPE), (-XP, YE, ZPE)], 2*XP),
        B.st("rafter", [(-XP, YF, ZPT-T), (XP, YF, ZPT-T), (XP, YE, ZPE-T), (-XP, YE, ZPE-T)], 2*XP, (1, 1, 0, 0)), B.st("oak", [(XP, YE, ZPE-T), (XP, YF, ZPT-T), (XP, YF, ZPT), (XP, YE, ZPE)], .9),
        B.st("oak", [(-XP, YF, ZPT-T), (-XP, YE, ZPE-T), (-XP, YE, ZPE), (-XP, YF, ZPT)], .9)])
B.block("copper", (-XP, YE-.08, ZPE-.24), (XP, YE+.03, ZPE-.11), ""); B.block("ridge", (-XP, YF-.12, ZPT-.04), (XP, YF+.01, ZPT+.08), "bk")
for x in (-2.95, 2.95): B.beam("oak", (x, YF+.02, 2.70), (x, YE+.2, ZPE-.10), .09, .11)
# ---------------------------------------------------------------- windows, doors
def window(S, a0, a1, z0, z1, key, n=2, d=.06):
    S.box("oak", a0-.06, a1+.06, -.01, d, z0-.06, z1+.06, "w")
    if key.startswith("sash"): cw = (a1-a0)/n; B.skin([B.art(key, [S.at(a, d+.004, z) for a, z in ((a0+i*cw, z0), (a0+(i+1)*cw, z0), (a0+(i+1)*cw, z1), (a0+i*cw, z1))], i % 2 == 1) for i in range(n)])
    elif key.startswith("shoji"): B.skin([S.leaves(key, a0, a1, z0, z1, n, o=d+.004)])
    else: B.skin([S.quad(key, a0, a1, z0, z1, o=d+.004)])
def balcony(S, a0, a1, z, h=.42, o=.30, n=5):
    S.box("oak", a0, a1, -.01, o, z-.06, z, ""); S.box("oak", a0, a1, o-.05, o, z+h-.05, z+h, "e")
    for i in range(n+1): a = a0+.03+(a1-a0-.06)*i/n; S.box("oak", a-.025, a+.025, o-.045, o-.005, z-.01, z+h-.01, "bt")
    for a in (a0+.03, a1-.03): S.box("oak", a-.02, a+.02, -.01, o-.04, z+h-.05, z+h, "we")
def bench(x0, x1): B.block("oak", (x0, YF-.42, .42), (x1, YF-.10, .48), ""); [B.block("oak", (x-.04, YF-.40, .03), (x+.04, YF-.12, .43), "bt") for x in (x0+.12, x1-.12)]
def lantern(x, y, top, wall):
    B.beam("iron", (x, wall, FL), (x, y, FL), .04); B.beam("iron", (x, y, top), (x, y, FL+.02), .025); B.block("iron", (x-.10, y-.10, top-.04), (x+.10, y+.10, top+.02), ""); L.lantern(x, y, top, .15, .34, 6)
window(F, -2.70, -1.95, 1.30, 2.30, "sash_bars_lit"); window(F, -1.70, .05, G1, 2.42, "shoji", 2); window(F, .40, 2.70, .95, 2.42, "bars"); bench(.62, 2.40); lantern(-2.35, -3.86, 2.88, YF)
window(F, -1.55, .95, 3.78, 4.48, "shoji", 4); balcony(F, -1.70, 1.10, 3.70, .38, .32, 6); F.box("siding", 1.40, 2.55, -.01, .08, 3.70, 4.62, "wb")      # upper window, rail, shutter box
F.box("signboard", -.70, .70, -.01, .10, 3.42, 3.70, "w")             # blank board on the small roof
HX0, HX1, HY, HZ0, HZ1 = -1.80, 1.30, YF-.45, 4.62, 4.84               # small tiled hood over the upper window
B.skin([B.st("tile", [(HX0, HY, HZ0), (HX1, HY, HZ0), (HX1, YF+.02, HZ1), (HX0, YF+.02, HZ1)], HX1-HX0, (0, .23)), B.st("eavetile", [(HX0, HY, HZ0-.10), (HX1, HY, HZ0-.10), (HX1, HY, HZ0), (HX0, HY, HZ0)], HX1-HX0),
        B.st("rafter", [(HX0, YF, HZ1-.10), (HX1, YF, HZ1-.10), (HX1, HY, HZ0-.10), (HX0, HY, HZ0-.10)], HX1-HX0, (1, 1, 0, 0)), B.st("oak", [(HX1, HY, HZ0-.10), (HX1, YF, HZ1-.10), (HX1, YF, HZ1), (HX1, HY, HZ0)], .5),
        B.st("oak", [(HX0, YF, HZ1-.10), (HX0, HY, HZ0-.10), (HX0, HY, HZ0), (HX0, YF, HZ1)], .5)])
XB, YBE, ZBE, ZBT = 3.20, YB+.48, 2.98, 3.24                            # small tiled roof along the back
B.skin([B.st("tile", [(XB, YBE, ZBE), (-XB, YBE, ZBE), (-XB, YB-.02, ZBT), (XB, YB-.02, ZBT)], 2*XB, (0, .25)), B.st("eavetile", [(XB, YBE, ZBE-T), (-XB, YBE, ZBE-T), (-XB, YBE, ZBE), (XB, YBE, ZBE)], 2*XB),
        B.st("rafter", [(XB, YB, ZBT-T), (-XB, YB, ZBT-T), (-XB, YBE, ZBE-T), (XB, YBE, ZBE-T)], 2*XB, (1, 1, 0, 0)), B.st("oak", [(-XB, YBE, ZBE-T), (-XB, YB, ZBT-T), (-XB, YB, ZBT), (-XB, YBE, ZBE)], .5),
        B.st("oak", [(XB, YB, ZBT-T), (XB, YBE, ZBE-T), (XB, YBE, ZBE), (XB, YB, ZBT)], .5)])
for S, sg in ((LS, -1), (RS, 1)):
    window(S, -.35 if sg > 0 else -.95, .95 if sg > 0 else .35, 1.45, 2.25, "sash_bars" if sg > 0 else "sash_bars_lit"); window(S, -2.7, -1.75, 3.65, 4.25, "sash_lit" if sg < 0 else "sash_dark")
window(K, 1.10, 1.95, G1, 2.30, "wains", 1); window(K, -2.35, -.95, 1.45, 2.20, "sash_bars"); window(K, -1.05, .45, 3.65, 4.25, "sash_dark"); lantern(2.60, YB+.26, 2.62, YB)
LS.box("meterbox", -1.95, -1.65, -.01, .14, 1.30, 1.75, "w"); K.box("meterbox", -.60, -.28, -.01, .16, 2.55, 2.85, "w")
for sx in (-1, 1):                                                      # rain pipes
    B.tube("copper", [(sx*(XE+.035), 3.60, ZE-.16), (sx*(XE+.035), 3.60, 4.95), (sx*(X+.07), 3.60, 4.70), (sx*(X+.07), 3.60, G1-.02)], .04, 4)
    B.tube("copper", [(sx*(XP-.12), YE-.025, ZPE-.18), (sx*(XP-.12), YE-.025, .03)], .04, 4)
B.block("ashlar", (-XP, YE-.04, 0), (XP, YF-.05, .05), "b")      # stone step under the small roof
B.tube("iron", [(1.55, 2.30, roof(1.55)-.10), (1.55, 2.30, roof(1.55)+.62)], .07, 6)
print("PARTS", {p.name: sum(len(f)-2 for f in p.f) for p in (B, L)}); finish(B, L)
