# Kita inn after Maaz's picture: five wooden floors, tiled eave and red rail round every floor, rows of paper lanterns, real lobby. All four sides are finished.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Kita"))
from kita import *
kita_sheet(); inside(); B, N, R, L = Wood("Body"), Wood("Lanterns"), Wood("Rooms"), Wood("Lamps")
# per floor: half width and depth of the walls, floor, underside of the eave above, half size of that eave, half size of the rail on top of it
WALL = ((7.47, 6.29), (6.54, 5.40), (5.75, 4.55), (4.93, 3.70), (3.98, 2.79)); FLOOR = (.56, 5.44, 9.40, 13.35, 17.25); EAVE = (4.13, 8.10, 12.05, 16.0, 19.74)
OUT = ((8.68, 7.56), (7.94, 6.85), (7.16, 6.08), (6.28, 5.26), (5.46, 4.38)); RAIL = ((7.07, 5.90), (6.30, 5.14), (5.52, 4.35), (4.58, 3.46)); EDGE, RISE = .27, .30
G0, DOOR, LEAF = .28, 1.93, 3.10                                        # floor of the entrance, half width of the opening, outer edge of the paper doors
COLS = (-1, -.86, -.62, .62, .86, 1); up = lambda s: RISE*max(0, (abs(s)-.62)/.38)**1.6      # the eaves turn up at the corners
# ================================================================ tiled eaves
def apron(i, rings, soffit):
    """eave round floor i. rings: (half x, half y, z, share of the turned-up corner) from the edge up"""
    f = []; e = EAVE[i]
    for face in "frkl":
        P = [[(s*(hx if face in "fk" else hy), Side(B, face, hx, hy), z+up(s)*k) for s in COLS] for hx, hy, z, k in rings]; pt = lambda q, dz=0: q[1].at(q[0], 0, q[2]+dz); v = 0
        for lo, hi in zip(P, P[1:]):
            d = (Vector(pt(hi[2]))-Vector(pt(lo[2])))
            d = Vector((d.x*(face in "lr"), d.y*(face in "fk"), d.z)).length/2.16; v = 0 if v+d > 1.001 else v
            for a, b, c, g in zip(lo, lo[1:], hi[1:], hi): f.append(B.st("tile", [pt(a), pt(b), pt(c), pt(g)], (a[0], b[0], c[0], g[0]), (v, v+d)))
            v += d
        for a, b in zip(P[0], P[0][1:]):
            f.append(B.st("eavetile", [pt(a, -EDGE), pt(b, -EDGE), pt(b), pt(a)], (a[0], b[0], b[0], a[0]))); w = Side(B, face, *WALL[i]); q = w.half/P[0][-1][0]
            f.append(B.st("rafter", [w.at(a[0]*q, -.02, soffit), w.at(b[0]*q, -.02, soffit), pt(b, -EDGE), pt(a, -EDGE)], (a[0]*q, b[0]*q, b[0], a[0]), (1, 1, 0, 0)))
    B.skin(f); c = [Vector((r[0], r[1], r[2]+up(1)*r[3])) for r in rings]
    for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):                 # ridges down the corners, tile end at the tip
        q = [Vector((p.x*sx, p.y*sy, p.z+.05)) for p in c]; q[0] += (q[1]-q[0]).normalized()*.30
        for a, b in zip(q, q[1:]): B.beam("ridge", a, b+(b-a).normalized()*.04, .24, .22)
        d = (q[0]-q[1]).normalized(); tip(q[0]-d*.10, d, .17)
def tip(p, d, r):
    """tile at the end of a ridge: a small horn that leans outward, away from the ridge in direction d"""
    d = Vector((d.x, d.y, 0)).normalized(); s = Vector((-d.y, d.x, 0)); k = Vector((0, 0, r)); R4 = []
    for z, fr, w, bk in ((-.75, .55, 1.0, -.9), (.55, .75, .95, -.9), (1.75, 1.15, .42, .25)): R4.append([p+k*z+d*r*a+s*r*w*b for a, b in ((bk, -1), (fr, -1), (fr, 1), (bk, 1))])
    B.skin([B.fl("tilecap", [lo[j], lo[(j+1) % 4], hi[(j+1) % 4], hi[j]]) for lo, hi in zip(R4, R4[1:]) for j in range(4)]+[B.fl("tilecap", R4[-1])])
for i in range(4):
    (ex, ey), (rx, ry), e, z = OUT[i], RAIL[i], EAVE[i]+EDGE, FLOOR[i+1]; apron(i, ((ex, ey, e, 1), ((ex+rx)/2, (ey+ry)/2, e+(z-e)*.43, .35), (rx, ry, z, 0)), EAVE[i]+.16)
PR = ((0, EAVE[4]+EDGE), (1.08, 20.42), (2.08, 20.98), (3.28, 21.95), (4.38, 22.84)); ex, ey = OUT[4]; apron(4, tuple((ex-d, ey-d, z, k) for (d, z), k in zip(PR[:3], (1, .35, 0))), EAVE[4]+.16)
# ================================================================ hip-and-gable roof
RX, GX = 3.83, 3.42; rows = [(ey-d, z) for d, z in PR[2:]]              # half length of the upper roof, gable wall, (y, z) from the gable foot to the ridge
f = []; v = 0
for (y0, z0), (y1, z1) in zip(rows, rows[1:]):
    d = ((y1-y0)**2+(z1-z0)**2)**.5/2.16; v = 0 if v+d > 1 else v
    for s in (-1, 1):                                                   # s: front, back
        f.append(B.st("tile", [(-x*RX*s, s*y, z) for x, y, z in ((-1, y0, z0), (1, y0, z0), (1, y1, z1), (-1, y1, z1))], 2*RX, (v, v+d)))
        for g in (-1, 1):                                               # g: gable end; overhang from below, board along its edge
            p = [(g*GX, s*y0, z0-.03), (g*RX, s*y0, z0-.03), (g*RX, s*y1, z1-.03), (g*GX, s*y1, z1-.03)]; w = [(g*RX, s*y0, z0-.30), (g*RX, s*y1, z1-.30), (g*RX, s*y1, z1), (g*RX, s*y0, z0)]
            f.append(B.st("oak", p if s*g > 0 else p[::-1], .4, (0, 1))); f.append(B.st("honey", w if s*g < 0 else w[::-1], 1.5, (0, 1) if s*g < 0 else (1, 0)))
    v += d
B.skin(f)
for g in (-1, 1):
    q = [[(g*GX, g*k*max(a, .001), z) for k in (-1, 1)] for a, z in rows]; V = lambda z: B.at("stucco", (z-20.98)/1.95*.96+.02); B.skin([([Vector(p) for p in (lo[0], lo[1], hi[1], hi[0])], [(p[1]/9, V(p[2])) for p in (lo[0], lo[1], hi[1], hi[0])]) for lo, hi in zip(q, q[1:])])
    lo, hi = sorted((g*(GX-.02), g*(GX+.10))); B.block("oak", (lo, -2.10, 20.94), (hi, 2.10, 21.18), "b"); B.block("oak", (lo, -.09, 21.1), (hi, .09, 22.5), "bt"); B.block("oak", (lo, -1.15, 21.56), (hi, 1.15, 21.70), "")
    x = g*(RX+.012); q = [(x, -.30, 22.10), (x, .30, 22.10), (x, .30, 22.70), (x, -.30, 22.70)]; B.skin([B.art("carving", q if g > 0 else [q[1], q[0], q[3], q[2]])])
    for s in (-1, 1):
        for (y0, z0), (y1, z1) in zip(rows, rows[1:]): B.beam("ridge", (g*(RX-.22), s*y0, z0+.05), (g*(RX-.22), s*y1, z1+.05), .30, .22)
        tip(Vector((g*(RX-.22), s*(rows[0][0]-.02), rows[0][1]+.08)), Vector((0, s, 0)), .17)
    a, b = sorted((g*(RX-.22), g*(RX+.05))); B.block("tilecap", (a, -.29, 22.60), (b, .29, 23.02), ""); a, b = sorted((g*(RX-.16), g*(RX+.12))); B.block("tilecap", (a, -.15, 22.95), (b, .15, 23.24), "b")
B.block("ridge", (-RX+.2, -.19, 22.70), (RX-.2, .19, 23.06), "blr"); B.block("tilecap", (-RX+.2, -.13, 23.04), (RX-.2, .13, 23.12), "blr")
# ================================================================ red rails, balcony floors
for i in range(4):
    rx, ry = RAIL[i]; z = FLOOR[i+1]; hx, hy = WALL[i+1]
    B.skin([B.st("decking", p, w, (0, .6)) for p, w in (([(-rx, -ry, z+.08), (rx, -ry, z+.08), (hx, -hy, z+.08), (-hx, -hy, z+.08)], 2*rx), ([(rx, -ry, z+.08), (rx, ry, z+.08), (hx, hy, z+.08), (hx, -hy, z+.08)], 2*ry), ([(rx, ry, z+.08), (-rx, ry, z+.08), (-hx, hy, z+.08), (hx, hy, z+.08)], 2*rx), ([(-rx, ry, z+.08), (-rx, -ry, z+.08), (-hx, -hy, z+.08), (-hx, hy, z+.08)], 2*ry))])
    for face in "frkl":
        S = Side(B, face, rx, ry); H = S.half; c = .006*(face in "lr"); S.box("redwood", -H-.05, H+.05, -.14, .05, z-.06+c, z+.20+c, "b" if face in "fk" else "be")
        for h, t, x in ((.60, .07, .16), (.92, .09, .24)): S.box("redwood", -H-x, H+x, -.09, -.09+t, z+h+c, z+h+t+c, "")
        n = max(2, round(2*H/3.0)); m = 3
        for k in range(n*m+(face in "fk")):                             # the corner posts belong to front and back
            a = -H+2*H*k/(n*m); a = min(max(a, -H+.045), H-.045)
            if face in "lr" and k == 0: continue
            S.box("redwood", a-.05, a+.05, -.10, .0, z+.1, z+1.06, "b") if k in (0, n*m) else S.box("redwood", a-.045, a+.045, -.095, -.01, z+.1, z+(.95 if k % m == 0 else .62), "bt" if k % m == 0 else "wbt")
# ================================================================ walls: windows in metres from the middle, plaster between them, posts and beams in front
def wall(i, face, wins, posts, thin=()):
    """wins: (kind, a0, a1, z0, z1, leaves, first leaf); kind shoji, bars, open. posts: main posts, thin: narrow ones beside the windows"""
    hx, hy = WALL[i]; S = Side(B, face, hx, hy); H = S.half; z0 = FLOOR[i]; e = EAVE[i]; zt = e-.62 if i else 3.36; zb = z0 if i else 1.90; f = []; a = -H; pl = lambda a, b, p, q: f.append(S.quad("stucco", a, b, p, q, 0, a+9+i*2.3, (max(0, (p-zb)/(zt-zb)), min(1, (q-zb)/(zt-zb))))) if b-a > .01 and q-p > .01 else None
    for kind, b, c, lo, hi, n, k in sorted(wins, key=lambda w: w[1]):
        pl(a, b, zb, zt); lo, hi = lo or zb, hi or zt; pl(b, c, zb, lo) if lo > zb else None; pl(b, c, hi, zt)
        if kind == "shoji": f.append(S.leaves("shoji", b, c, lo, hi, n, k))
        elif kind == "bars": f.append(S.quad("bars", b, c, lo, hi, 0, round(b/.12)*.12))
        elif kind == "open":                                            # sliding doors pushed aside: a lit room behind them
            D = 1.15; J = [S.at(x, -d, z) for x, d, z in ((b, 0, lo), (c, 0, lo), (c, D, lo), (b, D, lo), (b, 0, hi), (c, 0, hi), (c, D, hi), (b, D, hi))]; q = lambda c_, *n: B.fl(c_, [J[j] for j in n])
            f += [q("in_floor", 0, 1, 2, 3), q("in_wood", 7, 6, 5, 4), B.art("in_wall", [J[j] for j in (0, 3, 7, 4)]), B.art("in_wall", [J[j] for j in (2, 1, 5, 6)]), S.leaves("shoji", b, (b+c)/2, lo, hi, 1, k, -D)]; m = (b+c)/2; f.append(B.art("in_wall", [S.at(m, -D, lo), S.at(c, -D, lo), S.at(c, -D, hi), S.at(m, -D, hi)]))
        a = c
    pl(a, H, zb, zt); f.append(S.quad("stucco", -H, H, zt, e+.18, 0, 3.1*i, (.2, .9)))
    if not i:                                                           # panels at the foot, stone in front of them
        for a, b in (((-H, -LEAF), (LEAF, H)) if face == "f" else ((-H, H),)): f.append(S.quad("wains", a, b, z0-.02, zb, 0, 0 if a < 0 else a % .5)); S.box("oak", a, b, -.01, .06, zb-.07, zb+.05, "wbe")
    B.skin(f); S.box("oak", -H, H, -.01, .07, zt-.02, zt+.12, "we")
    for p in posts: S.box("oak", p-.09, p+.09, -.01, .09, z0-.02, e+.16)
    for p in thin: S.box("oak", p-.045, p+.045, -.01, .055, zb, zt)
    return S
def mir(w): return [(k, -b, -a, lo, hi, n, f) for k, a, b, lo, hi, n, f in w]
sh = lambda a, b, n, k: ("shoji", a, b, 0, 0, n, k); ba = lambda a, b, lo=0, hi=0: ("bars", a, b, lo, hi, 0, 0); edges = lambda *w: [x for a, b in w for x in (a, b)]; both = lambda *v: [s*x for x in v for s in (-1, 1)]
W1 = wall(0, "f", [ba(-6.27, -4.52), ba(4.52, 6.27), ("gap", -LEAF, LEAF, 0, 0, 0, 0)], both(3.24), both(6.32, 4.47))
for i, wn, dr, op, ps in ((1, (3.46, 5.17), (.91, 1.80), .91, 1.98), (2, (2.98, 4.62), (.87, 1.72), .87, 1.84), (3, (2.54, 3.93), (.77, 1.52), .77, 1.66)):
    wall(i, "f", [sh(-wn[1], -wn[0], 2, i), sh(wn[0], wn[1], 2, i+3), sh(-dr[1], -dr[0], 1, i+2), sh(dr[0], dr[1], 1, i), ("open", -op, op, 0, 0, 1, i+4)], both(ps), both(wn[0]-.03, wn[1]+.03, op))
wall(4, "f", [sh(-3.01, -1.98, 1, 2), sh(1.98, 3.01, 1, 5), ba(-1.03, 1.03)], (), both(3.05, 1.94, 1.07)+[0])
for s in "lr":
    q = 1 if s == "r" else -1
    wall(0, s, [ba(-4.68, -2.71), ba(-1.07, .95), ba(2.64, 4.58)], (), [-4.73, -2.66, -1.12, 1.00, 2.59, 4.63])
    wall(1, s, [sh(-4.17, -2.50, 2, 1), ba(-1.04, 1.08), sh(2.44, 4.06, 2, 4)], both(1.62), [-4.21, -2.46, -1.08, 1.12, 2.40, 4.10])
    wall(2, s, [sh(-3.49, -2.50, 1, 3), ba(-1.04, .92), sh(2.44, 3.31, 1, 6)], both(1.57), [-3.53, -2.46, -1.08, .96, 2.40, 3.35])
    wall(3, s, [sh(-2.66, -1.04, 2, 0), sh(.97, 2.60, 2, 5)], [0], [-2.70, -1.00, .93, 2.64])
    wall(4, s, [ba(-.95, .92)], (), [-1.0, 0, .97])
SM = lambda a, b, lo, hi: ba(a, b, lo, hi); K1 = wall(0, "k", [SM(-3.85, -2.84, 2.50, 3.30), SM(-1.77, -.53, 2.42, 3.30), SM(.61, 1.87, 2.42, 3.30), SM(2.47, 4.26, 2.42, 3.30)], (-4.70, -2.25, 0, 2.31, 4.58))
wall(1, "k", [ba(-4.31, -2.26), SM(-1.65, -.53, 6.60, 7.46)], (-4.42, -2.16, 0, 2.13, 4.40)); wall(2, "k", [ba(-4.33, -2.23), ba(2.23, 4.21)], (-4.44, -2.14, 0, 2.12, 4.31))
wall(3, "k", [SM(-1.67, -.53, 14.55, 15.36), SM(.53, 1.60, 14.55, 15.36)], (-2.18, 0, 2.12)); wall(4, "k", [ba(-1.85, -.09), ba(.09, 1.87)], (-1.95, 0, 1.97))
for i, (hx, hy) in enumerate(WALL):
    for sx in (-1, 1):
        for sy in (-1, 1): x, y = sx*(hx-.06), sy*(hy-.06); B.block("oak", (x-.15, y-.15, FLOOR[i]-.02), (x+.15, y+.15, EAVE[i]+.16), "bt")
# ================================================================ stone foot, steps
hx, hy = WALL[0]; f = []; o = .16
for face in "frkl":
    S = Side(B, face, hx+o, hy+o); H = S.half
    for a, b in (((-H, -3.2), (3.2, H)) if face == "f" else ((-H, H),)): f.append(S.quad("ashlar", a, b, 0, .56, 0, None, (0, .60))); w = lambda x: min(max(x, -H+o), H-o); f.append(B.st("ashlar", [S.at(a, 0, .56), S.at(b, 0, .56), S.at(w(b), -o-.02, .56), S.at(w(a), -o-.02, .56)], b-a, (.70, .86)))
B.skin(f); yf = -hy
def step(y0, y1, z): B.skin([B.st("ashlar", [(-3.22, y0, 0), (3.22, y0, 0), (3.22, y0, z), (-3.22, y0, z)], 6.44, (.06, .28))]+[B.st("ashlar", [(a, y0, z), (b, y0, z), (b, y1, z), (a, y1, z)], (a+4, b+4, b+4, a+4), (.36, .64)) for a, b in ((-3.22, 0), (0, 3.22))])
step(yf-.66, yf+.0, G0); step(yf-1.04, yf-.65, G0/2)
for s in (-1, 1): B.prism("ashlar", ((yf-1.18, 0), (yf-1.18, .16), (yf-.14, .60), (yf-.14, 0)), s*3.18, s*3.44, "x")
# ================================================================ entrance: paper doors pushed aside
D = .14; f = []
for s in (-1, 1):
    a, b = sorted((s*DOOR, s*LEAF)); f += [W1.quad("wains", a, b, G0-.02, 1.15, -.02, 0, (0, .62)), W1.leaves("shoji", a, b, 1.15, 3.36, 1, 2+s, -.02)]
    for key, z0, z1 in (("wains", G0-.02, 1.15), ("shoji", 1.15, 3.36)): q = W1.quad(key, a, b, z0, z1, -D, 0, (0, .62)) if key == "wains" else W1.leaves(key, a, b, z0, z1, 1, 4, -D); f.append((q[0][::-1], q[1][::-1]))
    W1.box("oak", s*DOOR-.06, s*DOOR+.06, -D-.02, .03, G0-.02, 3.37, "bt"); W1.box("oak", s*3.24-.13, s*3.24+.13, -.20, .12, G0-.02, 4.2, "bt"); W1.box("oak", a, b, -.03, .015, 1.10, 1.20, "we")
B.skin(f); W1.box("oak", -3.2, 3.2, -.20, .13, 3.32, 3.54, "e")
# ================================================================ rain pipes, meter
def drain(face, a, i=0): S = Side(B, face, *WALL[0]); B.tube("copper", [S.at(a, 1.0, 4.17), S.at(a, .85, 3.92), S.at(a, .16, 3.62), S.at(a, .16, .66), S.at(a, .30, .40), S.at(a, .30, -.0)], .055, 5); S.box("copper", a-.08, a+.08, -.01, .15, 2.9, 2.97, "w")
drain("l", 5.9); drain("r", 1.20); drain("r", 5.75); drain("k", -4.98)
K1.box("meterbox", -5.62, -5.18, -.01, .20, 2.05, 3.05, "w"); B.tube("copper", [K1.at(-5.4, .10, 2.10), K1.at(-5.4, .10, .50)], .04, 4)
# ================================================================ lanterns: rows on beams under the eaves; hidden bars inside the roofs hold them together
def row(i, face, xs, n, B=B):
    S = Side(N, face, *WALL[i])
    for a in xs: x, y, _ = S.at(a, .72, 0); N.lantern(x, y, EAVE[i]-.0, .245, .53, n)
FRONT = (13, 12, 10, 9, 7); SIDES = (0, 0, 0, 0, 0)
B.block("oak", (-.2, -.2, 4.2), (.2, .2, EAVE[4]+.3), "bt")
for i in range(5):
    hx, hy = WALL[i]; e = EAVE[i]; cx = OUT[i][0]-.66
    for s in (-1, 1):
        B.block("oak", (-cx-.12, s*(hy+.72)-.05, e-.03), (cx+.12, s*(hy+.72)+.05, e+.09), "tlr")
        for q in (-1, 1): N.lantern(q*cx, s*(hy+.72), e-.0, .235, .60, 6)
    B.block("oak", (-.06, -hy-.74, e+.075), (.06, hy+.74, e+.15), "tfk")
    w = hx-.92; n = FRONT[i]; row(i, "f", np.linspace(-w, w, n), 8 if i == 0 else 6)
    if SIDES[i]:
        for s in (-1, 1): B.block("oak", (s*(hx+.72)-.05, -hy-.7, e-.028), (s*(hx+.72)+.05, hy+.7, e+.088), "tfk"); w = hy-.35; row(i, "r" if s > 0 else "l", np.linspace(-w, w, SIDES[i]), 6)
# ================================================================ lobby
X, Y0, Y1, F, CE, P0 = 4.9, yf+D, -.95, G0+.004, 3.74, G0+.22; YS = -4.05      # half width, front, back wall, lower floor, ceiling, raised floor and its edge
bx = lambda c, x0, x1, y0, y1, z0, z1, skip="b": R.block(c, (x0, y0, z0), (x1, y1, z1), skip)
def floor(c, x0, x1, y0, y1, z, n): q = np.linspace(y0, y1, n+1); [R.skin([(p, R.uvs(c, [t[0]+u*1.3 for t in p], [t[1] for t in p])) for p in [[Vector((x0, a, z)), Vector((x1, a, z)), Vector((x1, b, z)), Vector((x0, b, z))]]]) for u, (a, b) in enumerate(zip(q, q[1:]))]
floor("boards", -X, X, yf, YS, F, 3); floor("boards", -X, X, YS, Y1, P0, 4); bx("wood", -X, X, YS-.02, YS+.08, F-.02, P0+.012, "bk"); bx("wood", -1.5, 1.5, YS-.42, YS, F-.02, F+.10, "bk")
q = [Vector(p) for p in ((-X, Y1, CE), (X, Y1, CE), (X, Y0, CE), (-X, Y0, CE))]; R.skin([(q, R.uvs("boards", [p.x for p in q], [p.y for p in q]))])
for lo, hi, sk, p in (((-X, Y1, G0), (X, Y1+.10, CE), "bt", None), ((-X-.10, Y0-.02, G0), (-X, Y1, CE), "btk", None), ((X, Y0-.02, G0), (X+.10, Y1, CE), "btk", None)):      # lamp-lit walls, solid
    k = len(B.uv); B.block("in_wall", lo, hi, sk); _, cx, cy, w_, h_, _ = REG["in_wall"]
    for j in range(k, len(B.uv)): B.uv[j] = [((cx+u)/G, (cy+v)/G) for u, v in ((1, 1), (31, 1), (31, 31), (1, 31))]
[bx("plaster", *sorted((s*LEAF, s*X)), Y0-.06, Y0, G0, CE, "btlr") for s in (-1, 1)]; bx("plaster", -LEAF, LEAF, Y0-.06, Y0, 3.36, CE, "btflr")
for y in (-4.9, -3.45, -2.05): bx("wood", -X, X, y-.08, y+.08, CE-.16, CE+.02, "tlr")      # ceiling beams
for s in (-1, 1):
    bx("wood", *sorted((s*X, s*(X-.03))), Y0, Y1, G0, 1.25, "bfk"); bx("wood", *sorted((s*X, s*(X-.06))), Y0, Y1, 3.0, 3.12, "bfk")
    for y in (YS, Y1-.08): bx("wood", *sorted((s*(X+.01), s*(X-.16))), y-.08, y+.08, G0, CE, "bt")
bx("wood", -X, X, Y1-.05, Y1, 3.0, 3.12, "blr"); bx("wood", 1.05, X, Y1-.03, Y1, P0, 1.25, "blr")
for x in (-1.12, 1.05): bx("wood", x-.09, x+.09, Y1-.14, Y1+.01, G0, CE, "bt")
bx("dark", -1.0, .95, Y1-.06, Y1+.01, P0, 2.92, "b"); [bx("slats", a, a+.90, Y1-.10, Y1-.02, P0+.03, 2.84, "b") for a in (-.97, .02)]      # double door at the back
n = 11; h = (CE-P0)/n                                                   # box stairs along the back wall, drawers under them
for k in range(n):
    a = -1.30-k*.30; z = P0+h*(k+1); bx("wood", a-.30, a, Y1-1.10, Y1, P0-.01, z-.05, "bkl"); bx("cognac", a-.31, a+.03, Y1-1.13, Y1, z-.05, z+.0 if k < n-1 else CE, "bkl")
q = [Vector(p) for p in ((-4.62, Y1-1.13, CE-.012), (-3.3, Y1-1.13, CE-.012), (-3.3, Y1, CE-.012), (-4.62, Y1, CE-.012))]; R.skin([(q[::-1], R.uvs("dark", *F0(4)))])
R.skin([(q_, R.uvs("dark", *F0(4))) for x, z in ((-2.65, P0+.12), (-2.65, P0+.58), (-3.3, P0+.12), (-3.3, P0+.58), (-3.3, P0+1.04), (-3.95, P0+.12), (-3.95, P0+.58), (-3.95, P0+1.04), (-3.95, P0+1.50)) for q_ in [[Vector((x-.27, Y1-1.106, z)), Vector((x+.27, Y1-1.106, z)), Vector((x+.27, Y1-1.106, z+.38)), Vector((x-.27, Y1-1.106, z+.38))]]])
bx("wood", -X-.01, -X+.06, -3.95, -2.35, 1.2, 3.05, "l"); LW = Side(B, "l", X-.068, 9); q = LW.leaves("shoji", 2.45, 3.85, 1.30, 2.95, 2, 2); B.skin([(q[0][::-1], q[1][::-1])])      # paper window on the left wall
bx("wood", 1.55, 4.15, -3.75, -3.15, P0-.01, 1.46); bx("cognac", 1.47, 4.23, -3.82, -3.08, 1.46, 1.54, ""); bx("wood", 3.60, 4.15, -3.16, -2.0, P0-.01, 1.46); bx("cognac", 3.53, 4.23, -3.09, -1.94, 1.46, 1.54, "f"); bx("slats", 1.62, 4.08, -3.77, -3.74, P0+.12, 1.36, "bk")      # reception desk
bx("cream", 2.0, 2.42, -3.62, -3.34, 1.54, 1.58); bx("dark", 1.72, 1.78, -3.60, -3.35, 1.54, 1.60); bx("teal", 3.55, 3.71, -3.55, -3.39, 1.54, 1.78); [R.beam("leaf", (3.63, -3.47, 1.76), (3.63+a, -3.47+b, 2.12), .05) for a, b in ((-.12, .03), (.10, -.06), (.02, .10))]
bx("wood", 1.70, 3.30, Y1-.16, Y1, 1.45, 2.85, "k"); R.skin([(q_, R.uvs("gold", *F0(4))) for i in range(5) for j in range(3) for x, z in [(1.90+i*.28, 1.60+j*.42)] for q_ in [[Vector((x, Y1-.166, z)), Vector((x+.10, Y1-.166, z)), Vector((x+.10, Y1-.166, z+.24)), Vector((x, Y1-.166, z+.24))]]])      # key rack
bx("dark", X-.06, X, -3.0, -2.0, 1.55, 2.55, "r"); R.skin([(p, [((REG["art1"][1]+1+62*u)/G, (REG["art1"][2]+1+62*v)/G) for u, v in Q4]) for p in [[Vector((X-.066, y, z)) for y, z in ((-2.07, 1.62), (-2.93, 1.62), (-2.93, 2.48), (-2.07, 2.48))]]])
bx("wood", -3.95, -2.55, -3.50, -2.75, P0+.24, P0+.31, ""); [bx("wood", x-.05, x+.05, y-.05, y+.05, P0-.01, P0+.25, "bt") for x in (-3.8, -2.7) for y in (-3.4, -2.85)]; bx("cream", -3.36, -3.14, -3.22, -3.02, P0+.31, P0+.43)      # low table, cushions
for x, y, c in ((-4.32, -3.12, "red"), (-2.18, -3.12, "red"), (-3.62, -2.42, "teal"), (-2.90, -2.42, "teal"), (-3.62, -3.80, "teal"), (-2.90, -3.80, "teal")): bx(c, x-.25, x+.25, y-.23, y+.23, P0-.01, P0+.10)
bx("wood", -X+.02, -X+.40, Y0+.25, YS-.25, G0, 1.15, "bl"); [bx("dark", -X+.405, -X+.41, Y0+.32, YS-.32, z, z+.30, "blk") for z in (.38, .78)]      # shoe shelf
bx("wood", 4.05, 4.85, Y0+.35, YS-.30, G0+.36, G0+.46, ""); [bx("wood", 4.12, 4.78, y, y+.08, G0-.01, G0+.37, "bt") for y in (Y0+.5, YS-.53)]      # bench
for x, y, r, z in ((-3.25, -3.45, .30, 2.55), (2.7, -3.45, .24, 2.62), (0, -4.9, .30, 2.85)):      # paper lamps
    L.grid([L.circle(r*k, z+r*1.5*h, 8, (x, y)) for k, h in ((.45, 0), (1, .33), (1, .75), (.45, 1.08))], lambda i, j: [(.5, .5)]*4); n = len(L.v); L.f += [list(range(n-32, n-24))[::-1], list(range(n-8, n))]; L.uv += [[(.5, .5)]*8]*2; L.solids[-1] = (L.solids[-1][0], len(L.f)); bx("black", x-.05, x+.05, y-.05, y+.05, z+r*1.5, CE-.05, "bt")
print("PARTS", {p.name: sum(len(f)-2 for f in p.f) for p in (B, N, R, L)}); finish(B, N, R, L, box=[((-1.8, -7.5, .30), (1.8, -4.6, 2.75))])
