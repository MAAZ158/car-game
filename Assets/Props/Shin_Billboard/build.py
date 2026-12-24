import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
colours(steel=(62, 65, 70, "metal"), dark=(40, 42, 46, "metal"), back=(150, 153, 156), bright=(120, 123, 128, "metal"))
# ---- both pictures on one 1024 px file, our own patterns: V1 waves and circles above, V2 slanting shapes below
def picture():
    H, S = 512, 1024; c = lambda *q: np.array(q)/255; out = np.zeros((S, S, 3)); soft = lambda d, w=.004: np.clip(.5-d/w, 0, 1)[..., None]
    y, x = np.meshgrid((np.arange(H)+.5)/H, (np.arange(S)+.5)/S*2.5, indexing="ij"); p = np.ones((H, S, 3))*c(58, 36, 110)*(1+.35*y)[..., None]
    mix = lambda p, m, col: p*(1-m)+col*m
    for x0, a, ph, w in ((-1.00, .13, .3, .58), (-.22, .15, 1.0, .50), (.52, .13, 1.9, .56), (1.26, .15, .6, .50), (1.98, .13, 1.4, .56)):      # broad waves running up the board
        d = (x-(x0+.95*y+a*np.sin(6.0*y+ph)))
        for lo, hi, col in ((0, .40, c(122, 70, 220)), (.40, .64, c(240, 86, 190)), (.64, .86, c(86, 226, 226)), (.86, 1, c(150, 92, 235))): p = mix(p, soft(np.maximum(lo*w-d, d-hi*w)), col*(.82+.30*y)[..., None])
        p = mix(p, soft(np.abs(d-.70*w)-.006), c(220, 250, 250))
    for cx, cy, r, col, k in ((.30, .20, .27, c(104, 170, 240), .75), (.36, .22, .08, c(244, 90, 180), 1), (2.20, .74, .22, c(246, 100, 180), .95), (2.12, .62, .15, c(100, 190, 235), .7), (1.36, .80, .10, c(110, 220, 226), 1), (.72, .56, .055, c(240, 100, 190), 1), (1.88, .44, .05, c(120, 230, 230), 1)):
        p = mix(p, soft(np.hypot(x-cx, y-cy)-r)*k, col*(.8+.4*np.clip((y-cy)/r*.5+.5, 0, 1))[..., None])
    out[H:] = p
    y, x = np.meshgrid((np.arange(H)+.5)/H, (np.arange(S)+.5)/S*1.55, indexing="ij"); u, v = (x+y)/2**.5, (x-y)/2**.5; O, A, N_, C = c(242, 96, 40), c(250, 172, 40), c(34, 34, 110), c(40, 150, 225); p = np.ones((H, S, 3))*O
    for v0, w, u0, u1, col in ((-.62, .20, -9, 9, A), (-.36, .13, -9, 9, N_), (-.16, .06, -9, .95, A), (-.06, .20, .35, 1.25, N_), (.16, .15, -9, .62, A), (.16, .22, .80, 9, A), (.40, .16, -9, 9, N_), (.60, .05, -9, 9, C), (.70, .17, -9, .95, A), (.90, .18, -9, 9, N_), (-.20, .025, .2, 9, C), (.34, .03, -9, .9, C)):
        p = mix(p, soft(np.maximum(np.maximum(v0-v, v-v0-w), np.maximum(u0-u, u-u1))), col)
    for u0, u1, v0, v1, col in ((.30, .62, -.30, -.02, N_), (.44, .70, -.02, .20, A), (.95, 1.22, .10, .42, N_), (1.02, 1.16, -.34, -.08, O), (.74, .92, .30, .58, O), (.10, .30, .16, .40, O)):      # slanting blocks, one side cut upright
        p = mix(p, soft(np.maximum(np.maximum(np.maximum(u0-u, u-u1), np.maximum(v0-v, v-v1)), (x-(u1+v1)/2**.5+.10))), col)
    out[:H] = p; maps("Shin_Billboard_Screen.png", out, None, P["materials"]["screen"])
picture(); B, S, L = Piece("Body"), Piece("Screen"), Piece("Lamps")
def screen(x, y, z0, z1):
    S.box(None, (-x, y, z0), (x, y+.05, z1)); v0 = .5 if VARIANT == 1 else 0; e = 2/1024
    for i, f in enumerate(S.f): q = [S.v[k] for k in f]; S.uv[i] = [((p.x+x)/(2*x)*(1-2*e)+e, v0+e+(p.z-z0)/(z1-z0)*(.5-2*e)) for p in q] if max(p.y for p in q) < y+.01 else [(.5, v0+.25)]*4
if VARIANT == 1:                                                       # roof frame, 9 m wide; depth -.95 (lamps) to .55 (ladder)
    X, Z0, Z1, F, K = 4.5, 2.0, 5.55, -.35, .35                        # board: half width, foot, top, front and back plane
    B.box("dark", (-X, F, Z0), (X, F+.16, Z0+.14)); B.box("dark", (-X, F, Z1-.14), (X, F+.16, Z1))
    for s in (1, -1): B.box("dark", (s*(X-.14), F+.002, Z0+.02), (s*(X-.002), F+.158, Z1-.02))
    screen(X-.13, F+.06, Z0+.13, Z1-.13); B.box("back", (-X+.10, F+.10, Z0+.10), (X-.10, F+.15, Z1-.10))
    for z in (Z0+.06, (Z0+Z1)/2, Z1-.06): B.box("steel", (-X+.02, K-.10, z-.05), (X-.02, K, z+.05))                                       # rear frame
    for x in (-X+.08, -1.5, 1.5, X-.08): B.box("steel", (x-.05, K-.09, Z0+.03), (x+.05, K-.01, Z1-.03)); [B.box("steel", (x-.04, F+.14, z-.04), (x+.04, K-.05, z+.04)) for z in ((Z0+.08, Z1-.08) if abs(x) > 2 else ())]
    for s in (1, -1):
        B.bar("steel", (s*(X-.08), F+.12, Z0+.10), (s*(X-.08), K-.06, Z1-.10), .06)                              # brace, seen from the side
        x = s*2.75; B.cyl("steel", (x, 0, .05), (x, 0, Z0+.12), .20, 8); B.box("dark", (x-.45, -.45, 0), (x+.45, .45, .07)); B.box("dark", (x-.34, -.30, Z0-.10), (x+.34, .30, Z0+.04))
        B.prism("dark", [(x-.40, .06), (x+.40, .06), (x+.19, .50), (x-.19, .50)], -.03, .03)
    for x in (1.60, 2.05): B.box("bright", (x-.025, .45, .05), (x+.025, .50, 4.0))                                                      # ladder at the back
    for z in np.arange(.45, 3.7, .74).tolist(): B.box("bright", (1.60, .455, z), (2.05, .485, z+.035))
    B.box("bright", (1.58, K-.05, 3.74), (2.07, .47, 3.80))
    for x in (-3.3, -1.1, 1.1, 3.3):                                   # lamps on bent arms
        B.box("dark", (x-.025, F+.05, Z1-.02), (x+.025, F+.10, 5.98)); B.box("dark", (x-.025, -.84, 5.94), (x+.025, F+.08, 5.99))
        B.cyl("bright", (x, -.78, 5.68), (x, -.78, 5.95), .22, 4, .07); L.box(None, (x-.12, -.90, 5.65), (x+.12, -.66, 5.685)); L.link((x-.12, -.90, 5.685), (x, -.78, 5.72))      # hidden in the shade
else:                                                                  # small street board, 2 m wide
    X, Z0, Z1 = 1.0, 2.18, 3.48
    B.box("dark", (-X, -.07, Z0), (X, .07, Z1)); screen(X-.07, -.085, Z0+.07, Z1-.07)
    B.box("back", (-X+.07, .06, Z0+.07), (X-.07, .082, Z1-.07))
    for s in (1, -1): B.box("steel", (s*.55-.03, .07, Z0+.03), (s*.55+.03, .12, Z1-.03))
    B.cyl("steel", (0, 0, .03), (0, 0, Z0+.02), .085, 8); B.box("dark", (-.20, -.20, 0), (.20, .20, .05)); B.prism("dark", [(-.18, .04), (.18, .04), (.08, .26), (-.08, .26)], -.015, .015)
    for s in (1, -1): B.box("dark", (s*.5-.02, -.18, Z0-.03), (s*.5+.02, .02, Z0+.01)); L.box(None, (s*.5-.12, -.20, Z0-.02), (s*.5+.12, -.13, Z0+.02)); L.link((s*.5-.12, -.13, Z0+.02), (s*.5, -.15, Z0-.01))      # two small lamps under the board
n = sum(len(f)-2 for p in (B, S, L) for f in p.f); assert n <= (700, 200)[VARIANT-1], n
finish(B, S, L)
