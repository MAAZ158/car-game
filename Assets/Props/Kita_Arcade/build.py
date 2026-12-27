# Kita retro arcade after the owner's picture: old three-storey timber house on a corner, open ground floor with a real arcade room, neon tubes, joystick on the roof.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Kita"))
from kita import *
kita_sheet(); inside(); B, R, L = Wood("Body"), Wood("Rooms"), Wood("Lamps"); PK, CY, RD = Wood("Neon_Pink"), Wood("Neon_Cyan"), Wood("Neon_Red")
X, Y, G1, F2, F3 = 7.60, 6.20, .20, 3.60, 6.80                          # walls: half width, half depth; foot, floors
XR, YE, ZE, ZR, T = 8.40, 7.0, 9.85, 11.20, .14
roof = lambda y: ZR-(ZR-ZE)/YE*abs(y); WT = roof(Y)-.09
F, K, LS, RS = Side(B, "f", X, Y), Side(B, "k", X, Y), Side(B, "l", X, 0), Side(B, "r", X, 0)      # left: a = -y, right: a = y
B.block("cement", (-X-.15, -Y-.15, 0), (X+.15, Y+.15, G1), "b")
for sx in (-1, 1):
    for sy in (-1, 1): B.block("oak", (sx*X-.10, sy*Y-.10, G1-.01), (sx*X+.10, sy*Y+.10, WT), "bt")      # corner posts
# ---------------------------------------------------------------- ground floor: open front and left, closed back and right
for x in (-5.1, -2.55, 0, 2.55, 5.1): B.block("oak", (x-.13, -Y-.13, G1-.01), (x+.13, -Y+.13, F2))
for y in (-3.1, 0, 3.1): B.block("oak", (-X-.13, y-.13, G1-.01), (-X+.13, y+.13, F2))
F.box("oak", -X, X, -.14, .14, 3.24, F2+.02, "e"); LS.box("oak", -Y, Y, -.14, .14, 3.24, F2+.02, "e")
w = []; q = lambda S, k, a0, a1, z0, z1, v=(0, 1): w.append(S.quad(k, a0, a1, z0, z1, v=v))
for S in (K, RS): q(S, "siding", -X if S is K else -Y, X if S is K else Y, G1-.02, 1.0, (0, .3)); q(S, "stucco", -X if S is K else -Y, X if S is K else Y, 1.0, F2, (0, .5)); q(S, "stucco", -X if S is K else -Y, X if S is K else Y, F2, WT, (.3, .95))
for S in (LS, RS): w.append(B.st("stucco", [S.at(-Y, 0, WT), S.at(Y, 0, WT), S.at(0, 0, ZR-.10)], (0, 2*Y, Y), (.1, .1, .45)))
for S in (F, LS):                                                       # walls between the window bands
    a0, a1 = (-X, X) if S is F else (-Y, Y)
    for z0, z1 in ((F2-.02, 4.17), (6.08, 7.27), (9.18, WT)): q(S, "stucco", a0, a1, z0, z1, (.2, .7))
B.skin(w)
def bar(S, a0, a1, z, h=.12): S.box("oak", a0, a1, -.01, .05, z-h/2, z+h/2, "we")
def post(S, a, z0, z1, wd=.14): S.box("oak", a-wd/2, a+wd/2, -.01, .055, z0, z1)
for S, a0, a1 in ((K, -X, X), (RS, -Y, Y)):
    for z in (1.0, F2, 5.2, F3, 8.4): bar(S, a0, a1, z, .14 if z in (F2, F3) else .09)
    for a in ((-3.8, 0, 3.8) if S is K else (-3.1, 0, 3.1)): post(S, a, G1, WT-.06)
for S in (RS, LS): post(S, 0, WT, ZR-.18, .16); S.box("oak", -3.6, 3.6, -.01, .05, 10.40, 10.52, "we")
# ---------------------------------------------------------------- upper floors on the street sides: big windows glowing pink and cyan, machine outlines
def band(S, a0, a1, n, sill, head):
    S.box("oak", a0, a1, -.37, .08, sill-.10, sill, ""); S.box("oak", a0, a1, -.37, .08, head, head+.10, ""); S.box(None, a0, a1, .06, .11, sill-.08, sill-.03, "", CY)
    e = [a0+(a1-a0)*i/n for i in range(n+1)]
    for i, (p, r) in enumerate(zip(e, e[1:])):
        S.box("oak", p-.10, p+.10, -.37, .07, sill-.02, head+.02, ""); S.box("oak", (p+r)/2-.035, (p+r)/2+.035, -.04, .03, sill-.01, head+.01, ""); S.box("oak", p+.08, r-.08, -.04, .03, sill+(head-sill)*.68, sill+(head-sill)*.68+.07, "")      # window bars
        S.box(None, p+.09, r-.09, -.43, -.36, sill-.01, head+.01, "", PK if (i+int(sill)) % 2 else CY)
        for c in (p+(r-p)*.30, p+(r-p)*.70): S.box("black", c-.21, c+.21, -.37, -.12, sill, sill+1.10+.15*((i+int(c*7)) % 2), "", R)
for S, a0, a1, n in ((F, -X, X, 8), (LS, -Y, Y, 6)): band(S, a0, a1, n, 4.25, 6.0); band(S, a0, a1, n, 7.35, 9.10)
def window(S, a0, a1, z0, z1, key, d=.06):
    S.box("oak", a0-.06, a1+.06, -.01, d, z0-.06, z1+.06, "w"); cw = (a1-a0)/2; B.skin([B.art(key, [S.at(a, d+.004, z) for a, z in ((a0+i*cw, z0), (a0+(i+1)*cw, z0), (a0+(i+1)*cw, z1), (a0+i*cw, z1))], i == 1) for i in range(2)])
for a in (-4.4, 2.2): window(K, a, a+1.5, 4.5, 5.4, "sash_dark"); window(K, a, a+1.5, 7.5, 8.4, "sash_dark")
for a in (-4.0, 1.6): window(RS, a, a+1.4, 4.5, 5.4, "sash_dark"); window(RS, a+.3, a+1.5, 7.5, 8.3, "sash_bars")
window(K, -5.6, -4.6, 1.5, 2.3, "sash_bars"); K.box("oak", 3.0, 4.0, -.01, .06, G1, 2.40, "w"); B.skin([K.quad("wains", 3.06, 3.94, G1+.02, 2.34, .064)])      # back door
K.box("unit", -2.2, -1.4, .10, .40, G1+.05, G1+.62, ""); B.skin([B.art("fan", [K.at(a, .405, z) for a, z in ((-2.18, G1+.07), (-1.42, G1+.07), (-1.42, G1+.60), (-2.18, G1+.60))])]); [K.box("iron", a-.03, a+.03, -.01, .38, G1-.02, G1+.06, "") for a in (-2.1, -1.5)]
K.box("meterbox", 5.4, 5.8, -.01, .15, 1.4, 1.9, "w"); B.tube("copper", [K.at(-1.8, .07, G1+.6), K.at(-1.8, .07, 6.6), K.at(-.6, .07, 6.6)], .04, 4)
for sx in (-1, 1): B.tube("copper", [(sx*(X+.08), Y+.20, WT-.05), (sx*(X+.08), Y+.20, G1-.02)], .05, 4)
# ---------------------------------------------------------------- tiled skirt roofs with pink tubes; pink tubes under the main eave and up the front corners
def skirt(S, a0, a1, zt, o=.85, ba=None):
    ze = zt-.34; B.skin([B.st("tile", [S.at(a0, o, ze), S.at(a1, o, ze), S.at(a1, -.02, zt), S.at(a0, -.02, zt)], a1-a0, (0, .42)), B.st("eavetile", [S.at(a0, o, ze-T), S.at(a1, o, ze-T), S.at(a1, o, ze), S.at(a0, o, ze)], a1-a0),
        B.st("rafter", [S.at(a0, 0, zt-T), S.at(a1, 0, zt-T), S.at(a1, o, ze-T), S.at(a0, o, ze-T)], a1-a0, (1, 1, 0, 0)), B.st("oak", [S.at(a1, o, ze-T), S.at(a1, 0, zt-T), S.at(a1, 0, zt), S.at(a1, o, ze)], .9),
        B.st("oak", [S.at(a0, 0, zt-T), S.at(a0, o, ze-T), S.at(a0, o, ze), S.at(a0, 0, zt)], .9)])
    S.box("oak", a0, a1, o-.06, o+.005, ze-T-.12, ze-T+.01, ""); S.box(None, a0, a1, o-.03, o+.01, ze-T-.17, ze-T-.11, "", PK)
    for a in ba: B.beam("oak", S.at(a, -.02, ze-.50), S.at(a, o-.03, ze-T-.06), .09, .10)
for zt in (3.96, 7.14): skirt(F, -X-.85, X+.85, zt, ba=(-X, X)); skirt(LS, -Y, Y+.85, zt, ba=(-Y, Y)); skirt(RS, -Y-.85, Y, zt, ba=(-Y, Y))
for S, a0, a1 in ((F, -X, X), (LS, -Y, Y)): S.box(None, a0, a1, .06, .11, WT-.26, WT-.20, "", PK)
for sx in (-1, 1): PK.block(None, (sx*X-.04, -Y-.15, 4.0), (sx*X+.04, -Y-.09, WT-.22), "")
# ---------------------------------------------------------------- main roof, joystick
r = []
for sy in (-1, 1):
    x0, x1 = (-XR, XR) if sy < 0 else (XR, -XR); Q = lambda k, x: (x, sy*YE*(1-k), ZE+(ZR-ZE)*k)
    for k in range(4): r.append(B.st("tile", [Q(k/4, x0), Q(k/4, x1), Q((k+1)/4, x1), Q((k+1)/4, x0)], 2*XR, (0, .83)))
    r.append(B.st("eavetile", [(x0, sy*YE, ZE-T), (x1, sy*YE, ZE-T), (x1, sy*YE, ZE), (x0, sy*YE, ZE)], 2*XR)); r.append(B.st("rafter", [(x0, 0, ZR-T), (x1, 0, ZR-T), (x1, sy*YE, ZE-T), (x0, sy*YE, ZE-T)], 2*XR, (1, 1, 0, 0)))
    for x in (-XR+.06, XR-.06): B.beam("oak", (x, sy*YE, ZE-.05), (x, 0, ZR-.05), .16, .26)
    B.block("copper", tuple(map(min, (-XR+.1, sy*(YE-.04), ZE-.24), (XR-.1, sy*YE, ZE-.11))), tuple(map(max, (-XR+.1, sy*(YE-.04), ZE-.24), (XR-.1, sy*YE, ZE-.11))), "")
B.skin(r); B.block("ridge", (-XR-.02, -.18, ZR-.07), (XR+.02, .18, 11.40), "b")
for sx in (-1, 1): B.block("tilecap", (sx*XR-.14, -.26, ZR-.03), (sx*XR+.14, .26, 11.50), "b")
B.block("iron", (-.95, -.75, ZR-.10), (.95, .75, 11.80), "b"); B.block("iron", (-.70, -.55, 11.78), (.70, .55, 11.92), "b"); B.cyl("iron", (0, 0, 11.88), (0, 0, 13.55), .14, 8)
g = [RD.circle(.56*cos(radians(a)), 14.0+.56*sin(radians(a)), 10) for a in range(-72, 73, 24)]; RD.grid(g, lambda i, j: [(.5, .5)]*4); m = len(RD.v)
RD.f += [list(range(m-70, m-60))[::-1], list(range(m-10, m))]; RD.uv += [[(.5, .5)]*10]*2; RD.solids[-1] = (RD.solids[-1][0], len(RD.f))      # glowing red ball
# ---------------------------------------------------------------- the arcade room
CE = 3.42
R.block("navy", (-X+.02, -Y+.02, G1-.02), (X-.02, Y-.02, G1+.04), "b"); R.block("ceiling", (-X, -Y, CE), (X, Y, F2-.04), "t")
R.block("plaster", (-X+.1, Y-.10, G1), (X-.1, Y-.02, CE+.01), "bt"); R.block("plaster", (X-.10, -Y+.1, G1), (X-.02, Y-.1, CE+.01), "bt")
FZ = G1+.04; cols = ("red", "blue", "yellow", "teal", "orange", "navy", "green")
def cabinet(x, y, i):
    R.block(cols[i % 7], (x-.34, y-.30, FZ-.01), (x+.34, y+.40, 1.85), "b"); R.block("dark", (x-.34, y-.50, .90), (x+.34, y-.29, 1.0), "")
    R.block("lit", (x-.32, y-.33, 1.68), (x+.32, y-.28, 1.83), ""); (PK if i % 2 else CY).block(None, (x-.26, y-.33, 1.12), (x+.26, y-.27, 1.60), "")
for i, x in enumerate([-5.6+.9*k for k in range(10)]): cabinet(x, .60, i)                 # row facing the street
for i, x in enumerate([-6.7+.9*k for k in range(11)]): cabinet(x, 5.45, i+3)              # row along the back wall
for x in (4.5, 6.2):                                                    # racing seats with their screens
    y = -2.6; R.block("black", (x-.36, y-.42, FZ-.01), (x+.36, y+.30, .72), "b"); R.block("black", (x-.36, y+.18, .70), (x+.36, y+.42, 1.38), "")
    R.block("red", (x-.58, y-1.75, FZ-.01), (x+.58, y-1.02, 1.95), "b"); CY.block(None, (x-.46, y-1.04, 1.10), (x+.46, y-.98, 1.78), ""); R.block("dark", (x-.18, y-1.03, .82), (x+.18, y-.72, .98), "")
for i, x in enumerate((-6.7, -5.8, -4.9)):                              # claw machines beside the entrance
    y = -4.9; c = ("rose", "yellow", "teal")[i]; R.block(c, (x-.40, y-.40, FZ-.01), (x+.40, y+.40, .95), "b"); R.block("glass", (x-.37, y-.37, .95), (x+.37, y+.37, 1.78), ""); R.block(c, (x-.40, y-.40, 1.78), (x+.40, y+.40, 2.05), ""); R.block("lit", (x-.38, y-.41, 1.84), (x+.38, y-.39, 2.0), "")
R.block("wood", (4.5, 2.30, FZ-.01), (7.30, 2.90, 1.05), "b"); R.block("cognac", (4.42, 2.22, 1.05), (7.38, 2.98, 1.11), "")      # counter
R.block("red", (6.72, -.45, FZ-.01), (7.48, .50, 1.88), "b"); R.block("lit", (6.70, -.32, .95), (6.73, .38, 1.78), "")              # drinks machine
for x in (-4.5, -1.5, 1.5, 4.5):
    for y in (-3.0, 3.0): L.block(None, (x-.25, y-.12, CE-.10), (x+.25, y+.12, CE+.01), "")
print("PARTS", {p.name: sum(len(f)-2 for f in p.f) for p in (B, R, L, PK, CY, RD)}); finish(B, R, L, PK, CY, RD)
