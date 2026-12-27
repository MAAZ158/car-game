# Nishi drive-through car wash after Maaz's picture: a long corrugated hall, open at both ends. The lane along Y stays free, 6.16 x 4.48, and has no floor: the road runs through.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Nishi"))
from nishi import *
nishi_sheet(); B, L = Plant("Body"), Plant("Lamps")
X, YF, YB = 5.10, -16.20, 16.20; H = House(B, -X, X, YF, YB)
CLEAN, SMOOTH = 0.1641, 0.77979                                             # clean piece of the sign strip, even spot of the teal strip
LW, LH = 3.08, 4.48                                                     # half width and height of the free lane
G0, BASE, C0, C1 = .10, 1.22, 3.05, 4.22                                # slab, top of the concrete, cream band
RIDGE, RX, RF, RK = 6.92, 5.44, YF-.34, YB+.34; roof = lambda x: RIDGE-abs(x)*.26
IX, I0, I1 = X-.22, YF+.24, YB-.24; CE = roof(IX)-.12
def plain():
    """gives the bar just made one even teal, without ribs"""
    a, b = B.solids[-1]; u = B.sheet("corr_teal", (0, 0), (1, 0), 0, 1)[1]; c = (SMOOTH, (u[0][1]+u[2][1])/2); B.uv[a:b] = [[c]*4 for _ in range(a, b)]
def round2(c, rows, at, n, zig=0, star=1.):
    """round upright thing whose facets change between two colours; rows (r, z, (colour, colour) of the band below); zig: every second corner that much higher, star: its radius"""
    g = [[(at[0]+(p[0]-at[0])*(star if j % 2 else 1), at[1]+(p[1]-at[1])*(star if j % 2 else 1), z+(zig if j % 2 and 0 < i < len(rows)-1 else 0)) for j, p in enumerate(B.circle(r, z, n, at))] for i, (r, z, *_) in enumerate(rows)]
    B.grid(g, lambda i, j: B.uvs(rows[i+1][2][j % 2], *F0(4))); return g
# ================================================================ slabs beside the lane, walls
for s in (-1, 1):
    B.block("concrete", (min(s*LW, s*5.88), -16.80, 0), (max(s*LW, s*5.88), 16.80, G0))
    f = "r" if s > 0 else "l"; H.box(f, "concrete", YF-.06, YB+.06, -.10, .06, 0, BASE, "b")
    for c, a, b in (("corr_teal", BASE-.02, C0), ("corr_cream", C0, C1), ("corr_teal", C1, roof(X)-.03)): H.wall(f, c, YF, YB, a, b)
for f, y in (("f", YF), ("k", YB)):
    for s in (-1, 1):
        a, b = sorted((s*(LW+.05), s*X)); t = lambda x: roof(x)-.04
        H.box(f, "concrete", a, b, -.10, .06, 0, BASE, "b")
        for c, z0, z1 in (("corr_teal", BASE-.02, C0), ("corr_cream", C0, C1)): H.wall(f, c, a, b, z0, z1)
        k = (LH+.10-C1)/(RIDGE-C1); g = sorted((0, s*X)); go = lambda p, *q, **w: B.skin([B.sheet("corr_teal", *[H.at(f, x, 0, 0)[:2] for x in (p if f == "f" else p[::-1])], *q, **w)])      # one sheet from the band up to the roof
        go((a, b), C1, LH+.10, v=(0, k)); go(g, LH+.10, RIDGE, v=(k, 1), top=[t(x) for x in (g if f == "f" else g[::-1])])
        H.box(f, "tank_cream", *sorted((s*LW, s*(LW+.22))), -.30, .10, 0, LH+.22, "b")                  # frame of the opening
        H.box(f, "tank_cream", *sorted((s*(X-.16), s*(X+.05))), -.16, .05, BASE-.02, roof(X)-.10, "bt")      # corner boards
    H.box(f, "tank_cream", -LW, LW, -.30, .10, LH, LH+.22, "lr")
    H.box(f, "steel_dk", -1.88, 1.88, -.01, .11, 4.93, 5.93, "w"); p, q = H.at(f, -1.80, .114, 0)[:2], H.at(f, 1.80, .114, 0)[:2]; c, u = B.sheet("signface", *((p, q) if f == "f" else (q, p)), 5.01, 5.85); B.skin([(c, [(a-u[0][0]+CLEAN, b) for a, b in u])])
# ================================================================ roof
SKY = (-10.8, -3.6, 3.6, 10.8)                                          # bands of roof windows
for s in (-1, 1):
    def pl(x0, x1, y0, y1, o, up=True):
        """piece of the roof between |x| = x0 (low) and x1 (high), o above its surface"""
        p = [(s*x0, y1 if s < 0 else y0, roof(x0)+o), (s*x0, y0 if s < 0 else y1, roof(x0)+o), (s*x1, y0 if s < 0 else y1, roof(x1)+o), (s*x1, y1 if s < 0 else y0, roof(x1)+o)]; return p if up else [p[1], p[0], p[3], p[2]]
    B.skin([B.slope("corr_teal", pl(RX, 0, RF, RK, 0))]); B.skin([B.slope("roofing", pl(RX, 0, RF, RK, -.12, False))]+[flat(B, "pin_white", pl(a, b, y-.52, y+.52, -.126, False)) for y in SKY for a, b in ((3.35, 2.09), (2.01, .75))])
    for y in SKY:                                                       # frame, two pale panes, one bare sheet towards the eave
        t, d = pl(3.42, .68, y-.60, y+.60, .035), pl(3.42, .68, y-.60, y+.60, -.05)
        B.skin([flat(B, "zinc", t)]+[flat(B, "zinc", [d[i], d[(i+1) % 4], t[(i+1) % 4], t[i]]) for i in range(4)]+[flat(B, "pin_white", pl(a, b, y-.52, y+.52, .043)) for a, b in ((3.35, 2.09), (2.01, .75))]+[B.slope("roofing", pl(4.70, 3.42, y-.60, y+.60, .012))])
    for y in (RF, RK): B.beam("corr_teal", (s*(RX+.02), y, roof(RX)-.07), (-s*.036, y, RIDGE-.07), .10, .24); plain()
    B.block("steel_dk", (min(s*RX, s*(RX+.15)), RF-.04, roof(RX)-.17), (max(s*RX, s*(RX+.15)), RK+.04, roof(RX)), "")      # gutter
    for y in (-15.85, .9, 15.85):                                # rain pipes
        z = roof(RX)-.15; tube(B, "zinc", [(s*(RX+.075), y, z), (s*(RX+.075), y, z-.20), (s*(X+.11), y, z-.50), (s*(X+.11), y, .50), (s*(X+.30), y, .24)], .065, 4)
        for z in (2.1,): H.box("l" if s < 0 else "r", "steel_dk", y-.10, y+.10, -.01, .19, z, z+.06, "w")
B.beam("corr_teal", (0, RF-.05, RIDGE), (0, RK+.05, RIDGE), .36, .16); plain()
def sit(c, x, y, w, d, z1, skip="b"): B.block(c, (x-w/2, y-d/2, roof(abs(x)+w/2)-.03), (x+w/2, y+d/2, z1), skip)
def turbine(x, y):
    z = roof(x); lathe(B, "zinc", [(.24, z-.10), (.24, z+.26)], (x, y), 8); g = round2(None, [(.20, z+.20), (.40, z+.38, ("zinc", "steel_dk")), (.40, z+.58, ("zinc", "steel_dk")), (.22, z+.76, ("zinc", "steel_dk"))], (x, y), 10); B.skin([flat(B, "zinc", g[-1])])
def roof_unit(x, y, d):
    """wall unit lying on the roof with a second box and its two pipes"""
    sit("ac", x, y, 1.05, 1.15, 6.90); n = 12; B.skin([flat(B, "steel_dk", [(x+.36*cos(2*pi*i/n), y+.36*sin(2*pi*i/n), 6.906) for i in range(n)])]); sit("zinc", x-.05, y+d*1.95, .80, .80, 6.66)
    for k in (0, .16): a = x+(1 if x > 0 else -1)*(.86+k); z = roof(a)+.07; tube(B, "steel_dk", [(x, y+d*(.28-k), z+.10), (a, y+d*(.28-k), z), (a, y+d*(1.92+k), z), (x, y+d*(1.92+k), z+.10)], .045, 4)
def stub(x, y): z = roof(x); lathe(B, "zinc", [(.10, z-.12), (.10, z+.46), (.17, z+.48), (.17, z+.56)], (x, y), 5, "zinc")
turbine(-2.95, -13.6); turbine(2.95, 13.3); roof_unit(2.75, -8.6, 1); roof_unit(-2.75, 8.6, -1); stub(-2.2, -7.2); stub(1.9, 7.4)
for x, y in ((2.95, -14.0), (-2.95, 14.0)): sit("zinc", x, y, .46, .46, roof(x)+.42); B.block("zinc", (x-.36, y-.36, roof(x)+.38), (x+.36, y+.36, roof(x)+.58), "")
# ================================================================ outside: doors, wall units, pipes
def bend(f, pts, r=.07): H.pipe(f, pts, r, .035, n=4)
def door(y, c, w=.52, glass=True):
    H.box("r", "zinc", y-w-.10, y+w+.10, -.01, .12, G0-.02, 2.32, "wb"); H.box("r", c, y-w, y+w, .10, .14, G0, 2.22, "wb"); H.box("r", "iron", y+w-.18, y+w-.06, .13, .20, 1.10, 1.16, "w")
    if glass: H.box("r", "zinc", y-.26, y+.26, .13, .150, 1.28, 2.00, "w"); B.skin([art(B, "pane_dark", [H.at("r", a, .154, z) for a, z in ((y-.22, 1.32), (y+.22, 1.32), (y+.22, 1.96), (y-.22, 1.96))])])
door(-13.7, "ac"); door(12.2, "tank_cream", .62, False); H.box("r", "zinc", 11.36, 13.04, -.01, .62, 2.44, 2.54, "w"); H.lamp("r", -13.7, 2.58, .40); H.lamp("r", 12.2, 2.68, .40)
H.louvre("r", -10.9, 2.15, 1.10, .84); H.box("r", "zinc", -8.05, -7.25, -.01, .30, 3.45, 4.05, "w")
p = [H.at("r", a, o, z) for a in (-8.10, -7.20) for o, z in ((-.01, 4.10), (.50, 3.72), (.50, 3.50), (-.01, 4.02))]; B.skin([flat(B, "zinc", [p[i] for i in q]) for q in ((1, 5, 4, 0), (2, 6, 5, 1), (0, 3, 2, 1), (4, 5, 6, 7))]+[flat(B, "hollow", [p[i] for i in (3, 7, 6, 2)])])
bend("r", [(-14.9, 5.20), (-14.9, 3.55), (-9.0, 3.55), (-9.0, .62), (-3.2, .62)]); bend("r", [(-14.68, 5.20), (-14.68, 3.76), (-8.79, 3.76), (-8.79, .84), (-3.2, .84)], .05)
H.ac("r", -2.7, G0+.14, 1.25, .95, .46, -.01, False); bend("r", [(-1.86, .55), (-1.62, .55), (-1.62, 2.70)]); bend("r", [(8.0, 5.20), (8.0, 1.90)]); H.meter("r", 8.0, 1.50, .46, .66); H.meter("r", 8.9, 1.56, .34, .48)
H.meter("l", 14.2, 1.55, .42, .60); bend("l", [(14.2, 5.20), (14.2, 2.0)]); bend("l", [(13.7, 1.86), (13.2, 1.86), (13.2, .66), (3.2, .66)]); H.box("l", "steel_dk", 13.62, 13.80, -.01, .12, 1.80, 1.92, "w")
H.ac("l", 2.6, G0+.14, 1.25, .95, .46, -.01, False); bend("l", [(1.80, .55), (1.50, .55), (1.50, 2.70)])
for y in (-11.4, -13.0): H.meter("l", y, 1.52, .46, .70); bend("l", [(y-.08, .05), (y-.08, 1.60)], .04); bend("l", [(y+.08, .05), (y+.08, 1.60)], .04)
H.meter("k", 4.25, 1.72, .46, .70); bend("k", [(4.17, .05), (4.17, 1.80)], .04); bend("k", [(4.33, .05), (4.33, 1.80)], .04)
H.meter("k", -4.05, 1.72, .50, .74); bend("k", [(-4.05, .05), (-4.05, 1.80)], .04); bend("k", [(-4.05, 2.40), (-4.05, 5.36), (-1.80, 5.36)])
# ================================================================ inside: walls, steel frames
YS = [-14.1+4.7*i for i in range(7)]
for s in (-1, 1):
    a, b = ((s*IX, I1), (s*IX, I0)); p = (a, b) if s > 0 else (b, a); B.skin([B.sheet("concrete", *p, G0-.02, BASE), B.sheet("shop", *p, BASE, CE+.02, v=(.25, 1))])
    B.skin([B.slope("slab_in", [(s*(LW+.02), I1, G0+.004), (s*(LW+.02), I0, G0+.004), (s*IX, I0, G0+.004), (s*IX, I1, G0+.004)][::1 if s > 0 else -1])])
    for y, d in ((I0, -1), (I1, 1)):
        for x0, x1, z0, col in ((s*(LW+.06), s*IX, G0-.02, "shop"),):
            q = sorted((x0, x1)); q = q if d > 0 else q[::-1]; B.skin([B.sheet(col, (q[0], y), (q[1], y), z0, CE)])
        q = sorted((0, s*IX)); q = q if d > 0 else q[::-1]; B.skin([B.sheet("shop", (q[0], y), (q[1], y), LH+.05, RIDGE, v=(.7, 1), top=[roof(x)-.12 for x in q])])
    for y in YS:
        B.block("frame", (min(s*(IX+.04), s*(IX-.16)), y-.09, G0-.02), (max(s*(IX+.04), s*(IX-.16)), y+.09, CE+.03), "bt")
        B.beam("frame", (s*(IX+.02), y, roof(IX)-.20), (0, y, RIDGE-.20), .12, .16); B.beam("frame", (s*2.45, y, 5.38), (s*2.45, y, roof(2.45)-.20), .08); B.beam("frame", (s*2.45, y, 5.40), (0, y, RIDGE-.28), .08)
    B.beam("frame", (s*2.45, I0-.02, 5.38), (s*2.45, I1+.02, 5.38), .10)
    for x in (3.7, 1.3): B.beam("frame", (s*x, I0-.02, roof(x)-.18), (s*x, I1+.02, roof(x)-.18), .08, .12)
    for z, r in ((2.62, .09), (2.86, .07)): B.beam("zinc" if r > .08 else "steel_dk", (s*(IX-.12), I0, z), (s*(IX-.12), I1, z), r)
for y in YS: B.beam("frame", (-IX, y, 5.38), (IX, y, 5.38), .12, .14)
# ================================================================ pipe arches with warm light in their corners
R0, AX, TOP = 1.10, 3.52, 5.14; CX, CZ = AX-R0, TOP-R0
for y in YS[:5]+YS[6:]:
    q = [(AX, y, G0-.02)]+[(CX+R0*cos(a), y, CZ+R0*sin(a)) for a in np.linspace(0, pi/2, 4)]; tube(B, "zinc", q+[(-a, b, c) for a, b, c in q[::-1]], .055, 5)
    for s in (-1, 1):
        r = R0-.085; tube(L, None, [(s*(CX+r*cos(a)), y, CZ+r*sin(a)) for a in np.linspace(.12, pi/2, 4)]+[(s*1.35, y, CZ+r)], .038, 4)
        B.beam("steel_dk", (s*1.70, y, TOP-.14), (s*1.70, y, 5.42), .045)
    for x in (-.8, .8): B.beam("steel_dk", (x, y, TOP), (x, y, TOP-.20), .07)      # spray heads
# ================================================================ brushes with post, arm and motor; kerbs that lead the cars
def brush(s, y, r=.56, z0=.62, z1=3.78):
    x = s*(LW+.10+r); h = (z1-z0)/4; rows = [(r*.62, z0), (r, z0+h*.45), (r, z0+h*1.45), (r, z0+h*2.45), (r, z1-h*.42), (r*.58, z1)]; n = 10
    def uv(i, j): _, u, v, w, k, _ = REG["brush_"+"ab"[(i+j) % 2]]; a, b = ((.55, 1), (0, 1), (0, 1), (0, 1), (0, .42))[i]; u0, u1, v0, v1 = (u+.5)/G, (u+w-.5)/G, (v+.5+(k-1)*a)/G, (v+.5+(k-1)*b)/G; return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    B.grid([B.circle(q, z, n, (x, y)) for q, z in rows], uv); B.skin([flat(B, "paint_blue", B.circle(r*.58, z1, n, (x, y)))])
    t = rows[-1][1]; px = s*(LW+1.42); B.beam("zinc", (x, y, G0), (x, y, t+.42), .11); B.beam("steel_dk", (px, y, G0-.02), (px, y, t+.42), .16); B.beam("steel_dk", (px+s*.08, y, t+.36), (x-s*.12, y, t+.36), .14)
    B.block("iron", (min(x-s*.20, x+s*.26), y-.22, G0-.02), (max(x-s*.20, x+s*.26), y+.22, z0+.04)); B.block("frame", (min(px-s*.20, px+s*.12), y-.17, 1.30), (max(px-s*.20, px+s*.12), y+.17, 1.90))
for y in (YS[0]+2.35, YS[1]+2.35, YS[2]+2.35, YS[4]+2.35):
    for s in (-1, 1): brush(s, y)
for s in (-1, 1):
    B.block("concrete", (min(s*(LW+.03), s*(LW+.25)), -13.6, G0-.02), (max(s*(LW+.03), s*(LW+.25)), 13.6, G0+.20))
    for d in (-1, 1): B.beam("concrete", (s*(LW+.14), d*13.5, G0+.09), (s*(LW+.42), d*15.3, G0+.05), .20, .20)
    for y in (YS[3]+2.35, YS[5]+2.35): B.block("ac", (min(s*(IX+.02), s*(IX-.30)), y-.45, 1.30), (max(s*(IX+.02), s*(IX-.30)), y+.45, 2.35), ""); B.beam("zinc", (s*(IX-.12), y, 2.30), (s*(IX-.12), y, 2.90), .08)      # switch boxes
print("BUILT parts", [sum(len(f)-2 for f in p.f) for p in (B, L)])
finish(B, L); free((B, L), LW-.002, LH-.002)
