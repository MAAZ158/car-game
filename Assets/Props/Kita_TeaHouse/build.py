# Kita tea house after Maaz's picture: low house under a hip-and-gable roof, railed veranda all round, open paper doors, real tea room. All four sides are finished.
import sys, os; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H_, "..", "_Kita")); sys.path.insert(0, H_)
from kita import *
from tea_sheet import tea_sheet
class Wood(Wood):
    def pattern(self, key, a, b):
        """a picture cell on a face without its own coordinates: one plain colour from its middle"""
        _, x, y, w, h, m = REG[key]; return [((x+w/2)/G, (y+h/2)/G)]*len(a) if m == -1 and (max(a) == min(a) or max(b) == min(b)) else super().pattern(key, a, b)
kita_sheet(); tea_sheet(); B, R, L = Wood("Body"), Wood("Rooms"), Wood("Lamps")
CY = .20; WX, WY = 4.15, 2.45; EX, EY = 5.79, 3.91                    # middle of the house; half size of its walls and of its eaves
FL, TOP, WT = .28, 2.80, 3.42                                           # floor, top of the openings, top of the walls
DX, DF, DB = 5.42, -3.66, 3.90                                          # edges of the veranda
class C(Side):
    """a Side of a house whose middle is not the pivot"""
    def __init__(self, P, face, hx, hy, cx=0, cy=0): super().__init__(P, face, hx, hy); self.c = (cx, cy)
    def at(self, a, o, z): p = Side.at(self, a, o, z); return (p[0]+self.c[0], p[1]+self.c[1], z)
bx = lambda c, x0, x1, y0, y1, z0, z1, skip="b", P=B: P.block(c, (x0, y0, z0), (x1, y1, z1), skip)
rx = lambda c, x0, x1, y0, y1, z0, z1, skip="b": bx(c, x0, x1, y0, y1, z0, z1, skip, R)
F, K, LS, RS = [C(B, f, WX, WY, 0, CY) for f in "fklr"]
# ================================================================ walls: sill, lintel, upright posts; between them plaster, paper doors, boards
LO, HI, OP = FL+.12, TOP+.14, 1.40
def leaf(S, a0, a1, n, o=.03):
    """n paper doors with a wooden panel at the foot"""
    B.skin([S.quad("wains", a0, a1, LO, .78, o=o, v=(.1, .30)), S.leaves("shoji", a0, a1, .78, TOP, n, int(abs(a0*5)) % 7, o)])
def wall(S, posts, gaps=()):
    h = S.half; B.skin([S.quad("stucco", -h, h, HI, WT)]); e = [-h]+[x for g in gaps for x in g]+[h]
    for a, b in zip(e[::2], e[1::2]): S.box("oak", a, b, -.02, .06, FL-.02, LO, "wb")
    S.box("oak", -h, h, (-.14 if S is RS else -.165) if gaps else -.02, .07, TOP, HI, "w"); [S.box("oak", a-.07, a+.07, -.02, .08, FL, WT, "wbt") for a in posts]
wall(F, (-WX+.07, -2.52, 2.52, WX-.07), ((-OP, OP),)); wall(RS, (-WY+.07, 1.16, WY-.07), ((-1.28, .14),)); wall(LS, (-WY+.07, -.86, .86, WY-.07)); wall(K, (-WX+.07, -2.86, -1.86, -.90, .0, 1.00, 1.98, 2.96, WX-.07))
for s in (-1, 1):
    B.skin([F.quad("stucco", *sorted((s*2.5, s*WX)), LO, TOP)]); leaf(F, *sorted((s*(OP+.02), s*2.46)), 1); F.box("oak", *sorted((s*OP, s*(OP+.09))), -.17, .075, FL, TOP, "bt")
leaf(RS, -2.33, -1.30, 1); leaf(RS, .16, 1.10, 1); B.skin([RS.quad("siding", 1.2, WY, LO, TOP)]); [RS.box("oak", *sorted((a, b)), -.17, .075, FL, TOP, "bt") for a, b in ((-1.28, -1.37), (.14, .23))]
B.skin([LS.quad("stucco", *p) for p in ((-WY, -.8, LO, TOP), (.8, WY, LO, TOP), (-.8, .8, LO, 1.42), (-.8, .8, 2.36, TOP))]+[LS.quad("bars", -.8, .8, 1.42, 2.36, o=.01, u=0)]); [LS.box("oak", -.82, .82, -.02, .09, z-.05, z+.05, "w") for z in (1.42, 2.36)]
B.skin([K.quad("stucco", a, b, LO, TOP) for a, b in ((-WX, -2.86), (2.96, WX))]+[B.st("siding", [K.at(a, 0, z) for a, z in ((b, LO), (b, TOP), (a, TOP), (a, LO))], TOP-LO) for a, b in ((-.90, .0), (.0, 1.00))]); leaf(K, -2.79, -1.93, 1); leaf(K, 2.05, 2.89, 1)
for a, b in ((-1.79, -.97), (1.07, 1.91)):                              # doors pushed aside: a shallow lit view, no way in
    f = [B.st("stucco", [K.at(a, -.12, LO), K.at(b, -.12, LO), K.at(b, -.12, TOP), K.at(a, -.12, TOP)], b-a)]; f[0] = (f[0][0], B.art("in_wall", f[0][0])[1]); f += [B.fl("oak", p) for p in ([K.at(a, 0, LO), K.at(a, -.12, LO), K.at(a, -.12, TOP), K.at(a, 0, TOP)], [K.at(b, -.12, LO), K.at(b, 0, LO), K.at(b, 0, TOP), K.at(b, -.12, TOP)])]; B.skin(f)
    m = a+.42*(b-a); K.box("oak", m-.02, m+.02, -.125, -.08, LO, TOP, "wbt"); K.box("honey", a+.05, b-.05, -.125, -.04, 1.20, 1.25, "we")
# ================================================================ roof
COLS = (-1, -.66, .66, 1); up = lambda s: .24*max(0, (abs(s)-.66)/.34)**2; EDGE = .13; PR = ((0, 3.12), (1.0, 3.36), (1.95, 3.72), (3.0, 4.26), (EY, 4.74))      # (metres in from the eave, z)
f = []; GUT = []
for face in "frkl":
    P = [[(s*((EX if face in "fk" else EY)-d), C(B, face, EX-d, EY-d, 0, CY), z+up(s)*k) for s in COLS] for (d, z), k in zip(PR[:3], (1, .4, 0))]; pt = lambda c, dz=0: c[1].at(c[0], 0, c[2]+dz); v = 0; GUT.append([Vector(pt(c)) for c in P[0]])
    for lo, hi, (a, za), (b, zb) in zip(P, P[1:], PR, PR[1:]):
        d = ((b-a)**2+(zb-za)**2)**.5/2.16
        for i in range(3): f.append(B.st("tile", [pt(lo[i]), pt(lo[i+1]), pt(hi[i+1]), pt(hi[i])], (lo[i][0], lo[i+1][0], hi[i+1][0], hi[i][0]), (v, v+d)))
        v += d
    w = C(B, face, WX, WY, 0, CY)
    for a, b in zip(P[0], P[0][1:]): k = w.half/P[0][-1][0]; f.append(B.st("eavetile", [pt(a, -EDGE), pt(b, -EDGE), pt(b), pt(a)], (a[0], b[0], b[0], a[0]))); f.append(B.st("rafter", [w.at(a[0]*k, 0, WT), w.at(b[0]*k, 0, WT), pt(b, -EDGE), pt(a, -EDGE)], (a[0]*k, b[0]*k, b[0], a[0]), (1, 1, 0, 0)))
RX, GX = 4.16, 3.72; rows = [(EY-d, z) for d, z in PR[2:]]; v = 0       # upper roof: half length, gable wall
for (y0, z0), (y1, z1) in zip(rows, rows[1:]):
    d = ((y1-y0)**2+(z1-z0)**2)**.5/2.16
    for s in (-1, 1):
        f.append(B.st("tile", [(-x*RX*s, CY+s*y, z) for x, y, z in ((-1, y0, z0), (1, y0, z0), (1, y1, z1), (-1, y1, z1))], 2*RX, (v, v+d)))
        for g in (-1, 1): p = [(g*GX, CY+s*y0, z0-.04), (g*RX, CY+s*y0, z0-.04), (g*RX, CY+s*y1, z1-.04), (g*GX, CY+s*y1, z1-.04)]; w = [(g*RX, CY+s*y0, z0-.24), (g*RX, CY+s*y1, z1-.24), (g*RX, CY+s*y1, z1), (g*RX, CY+s*y0, z0)]; f.append(B.st("oak", p if s*g > 0 else p[::-1], .5)); f.append(B.st("honey", w if s*g < 0 else w[::-1], 1.2, (0, 1) if s*g < 0 else (1, 0)))
    v += d
B.skin(f)
def beam(key, a, b, w, h):
    """bar without ends and without its hidden underside"""
    T = Wood("t"); T.beam(key, a, b, w, h); g = [([T.v[i] for i in p], u) for p, u in zip(T.f, T.uv)]; g.remove(min(g, key=lambda p: sum(c.z for c in p[0]))); B.skin(g)
def oni(x, y, z, w, h, along="y"):
    """end tile of a ridge: a shield with a small horn"""
    a, b = (w, .07) if along == "y" else (.07, w); B.block("tilecap", (x-a, y-b, z-.10), (x+a, y+b, z+h*.62), "b"); B.block("tilecap", (x-a*.5, y-b*.8, z+h*.6), (x+a*.5, y+b*.8, z+h), "b")
for g in (-1, 1):
    x = g*GX; T = [(x, CY-g*rows[0][0], 3.68), (x, CY+g*rows[0][0], 3.68), (x, CY+g*rows[1][0], rows[1][1]-.04), (x, CY, 4.70), (x, CY-g*rows[1][0], rows[1][1]-.04)]
    B.skin([([Vector(c) for c in T], [((c[1]*g+9)/7.68, B.at("bars", min(1, .1+(c[2]-3.6)/1.3))) for c in T])])
    for z, w in ((3.80, 1.72), (4.22, .92)): lo, hi = sorted((g*(GX-.02), g*(GX+.09))); B.block("oak", (lo, CY-w, z-.06), (hi, CY+w, z+.06), "b"+("l" if g > 0 else "r"))
    lo, hi = sorted((g*(RX-.04), g*(RX+.04))); B.prism("honey", [(CY-.32, 4.44), (CY-.12, 4.12), (CY, 4.02), (CY+.12, 4.12), (CY+.32, 4.44), (CY, 4.66)], lo, hi, "x")
    for s in (-1, 1):
        for (y0, z0), (y1, z1) in zip(rows, rows[1:]): beam("ridge", (g*(RX-.50), CY+s*y0, z0+.05), (g*(RX-.50), CY+s*(y1-.03), z1+.05), .24, .20)
        oni(g*(RX-.50), CY+s*(rows[0][0]+.02), 3.76, .15, .26); p = [Vector((g*(EX-d), CY+s*(EY-d), z+.24*k+.05)) for (d, z), k in zip(PR[:3], (1, .4, 0))]
        for a, b in zip(p, p[1:]): beam("ridge", a, b+(b-a).normalized()*.05, .24, .20)
        o = Vector((g, s, 0)).normalized(); t = Vector((-o.y, o.x, 0)); c = p[0]-o*.10; lo_, hi_ = [[c+o*x_+t*y_*k+Vector((0, 0, z)) for x_, y_ in ((-.16, -.13), (.09, -.13), (.09, .13), (-.16, .13))] for z, k in ((-.10, 1), (.22, .7))]; B.skin([B.fl("tilecap", [lo_[j], lo_[(j+1) % 4], hi_[(j+1) % 4], hi_[j]]) for j in range(4)]+[B.fl("tilecap", hi_)])
    oni(g*(RX+.01), CY, 4.70, .22, .34, "x")
B.block("ridge", (-RX, CY-.15, 4.66), (RX, CY+.15, 4.86), "blr"); B.block("tilecap", (-RX, CY-.10, 4.85), (RX, CY+.10, 4.92), "blr")
for g in GUT:                                                           # bamboo gutter under the edge of the tiles
    for a, b in zip(g, g[1:]): B.beam("honey", a-Vector((0, 0, EDGE+.01)), b-Vector((0, 0, EDGE+.01)), .08, .08)
for s in (-1, 1):
    for y, e in ((DF-.05, CY-EY), (DB+.05, CY+EY)): B.tube("honey", [(s*(EX-.03), e, 3.20), (s*(DX+.06), y, 2.92), (s*(DX+.06), y, 0)], .04, 4)
# ================================================================ veranda: planks, edge board, stone feet, steps, railing
bx("decking", -DX, DX, DF, DB, FL-.02, FL-.01, ""); bx("oak", -DX+.03, DX-.03, DF+.03, DB-.03, .13, FL-.015, "t")
for x in (-5.24, -3.5, -1.72, 1.72, 3.5, 5.24): [bx("cement", x-.12, x+.12, y-.12, y+.12, 0, .14, "bt") for y in (DF+.18, DB-.18)]
[bx("cement", x-.12, x+.12, y-.12, y+.12, 0, .14, "bt") for x in (-5.24, 5.24) for y in (-1.1, 1.4)]
for i in (0, 1): y = -4.20+.27*i; bx("decking", -1.52, 1.52, y, y+.30, .093*(i+1)-.05, .093*(i+1), "k")
for s in (-1, 1): B.prism("oak", [(-4.20, 0), (DF+.04, 0), (DF+.04, FL+.05), (DF-.02, FL+.05), (-4.20, .14)], *sorted((s*1.50, s*1.62)), "x")
bx("cement", -5.84, -DX+.06, CY-.75, CY+.75, 0, .15)                # stepping stone at the left side
RT = .66
def rail(pts, caps):
    """two rails through posts; caps: posts with a dark knob"""
    a, b = pts[0], pts[-1]; along = "x" if abs(a[0]-b[0]) > .1 else "y"; ends = "lr" if along == "x" else "fk"
    for z0, z1, w in ((FL+RT-.05, FL+RT+.03, .045), (FL+.32, FL+.38, .03)): bx("oak", min(a[0], b[0])-(w if along == "y" else 0), max(a[0], b[0])+(w if along == "y" else 0), min(a[1], b[1])-(w if along == "x" else 0), max(a[1], b[1])+(w if along == "x" else 0), z0, z1, ends)
    for i, (x, y) in enumerate(pts):
        if i in caps: bx("oak", x-.07, x+.07, y-.07, y+.07, FL-.03, FL+RT+.12, "b"); B.grid([B.circle(r, z, 4, (x, y)) for r, z in ((.055, FL+RT+.11), (.085, FL+RT+.19), (.01, FL+RT+.29))], lambda i, j: B.uvs("iron", *F0(4)))
        elif i not in (0, len(pts)-1): B.post("oak", x, y, FL-.03, FL+RT-.04, .08)
X_, YF_, YB_ = DX-.10, DF+.10, DB-.10; line = lambda a, b, n: [(a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n) for i in range(n+1)]
for s in (-1, 1): rail(line((s*X_, YF_), (s*1.62, YF_), 3), (0, 3)); 
rail(line((X_, YB_), (-X_, YB_), 7), (0, 7)); rail(line((X_, YF_), (X_, YB_), 5), ()); rail(line((-X_, YF_), (-X_, CY-.85), 2), (2,)); rail(line((-X_, YB_), (-X_, CY+.85), 2), (2,))
# ================================================================ THE ROOM
IX, IF, IB, CE = 4.0, -2.08, 2.52, 3.10; W = lambda key, p, r, z0, z1, u=None, v=(0, 1): R.st(key, [(*p, z0), (*r, z0), (*r, z1), (*p, z1)], (Vector(r)-Vector(p)).length if u is None else u, v)      # p, r: left and right end as seen from inside
BW, FW, LW, RW = Side(R, "f", 1, -IB), Side(R, "k", 1, IF), Side(R, "r", -IX, 1), Side(R, "l", -IX, 1)      # inner walls; a: back = x, front = -x, left = y, right = -y
RZ = 2.36; f = [R.st("t_ceil", [(-IX, b, CE), (IX, b, CE), (IX, a, CE), (-IX, a, CE)], 2*IX) for a, b in [(IF+(IB-IF)*i/5, IF+(IB-IF)*(i+1)/5) for i in range(5)]]
def doors(S, a0, a1, n, k=0): f.append(S.B.st("t_shoji", S.quad("t_shoji", a0, a1, FL, RZ)[0], (k, k+n, k+n, k))); f.append(S.quad("t_ranma", a0, a1, RZ+.12, CE-.06))      # paper doors, lattice above them
pl = lambda S, a0, a1, z0, z1: f.append(S.quad("t_plaster", a0, a1, z0, z1))
pl(BW, -IX, IX, FL, CE); [doors(FW, *sorted((s*1.4, s*2.5)), 1, 2+s) for s in (-1, 1)]; [pl(FW, *sorted((s*2.5, s*IX)), FL, CE) for s in (-1, 1)]; pl(FW, -1.4, 1.4, TOP, CE)
y0, y1 = CY-1.28, CY+.14; doors(RW, -y0, -IF, 1); doors(RW, -(y1+1.02), -y1, 1, 3); pl(RW, -IB, -(y1+1.02), FL, CE); pl(RW, -y1, -y0, TOP, CE)
doors(LW, IF, CY-.86, 1, 4); doors(LW, CY+.86, IB, 1, 6); pl(LW, CY-.86, CY+.86, FL, CE); R.skin(f+[R.art("t_bars", [LW.at(CY+a, .01, z) for a, z in ((-.76, 1.42), (.76, 1.42), (.76, 2.36), (-.76, 2.36))])])
[LW.box("t_wood", CY-.82, CY+.82, -.01, .05, z-.05, z+.05, "w") for z in (1.42, 2.36)]
for S, a0, a1 in ((LW, IF, IB), (RW, -IB, -y1), (RW, -y0, -IF), (FW, -IX, -1.4), (FW, 1.4, IX)): S.box("t_wood", a0, a1, -.01, .05, RZ, RZ+.12, "we"); S.box("t_wood", a0, a1, -.01, .05, CE-.08, CE+.01, "wet")
BW.box("t_wood", -IX, IX, -.01, .05, CE-.08, CE+.01, "wet")
for S, q in ((LW, (IF+.06, CY-.86, CY+.86, IB-.06)), (RW, (-IB+.06, -(y1+1.02), -IF-.06)), (FW, (-IX+.06, -2.5, 2.5, IX-.06))): [S.box("t_wood", a-.06, a+.06, -.01, .065, FL, CE, "wbt") for a in q]
for x in (-2.7, -.9, .9, 2.7): rx("t_wood", x-.05, x+.05, IF, IB, CE-.09, CE+.01, "tfk")
rx("t_wood", -IX, IX, CY-.06, CY+.06, CE-.13, CE+.01, "tlr")
# straw mats: 9 x 5 half mats, the hearth in the middle one
u, w = 2*IX/9, (IB-IF)/5; rot = []
def mat(i, j, up_):
    x0, y0_ = -IX+i*u, IF+j*w; p = [(x0, y0_, FL), (x0+(u if up_ else 2*u), y0_, FL), (x0+(u if up_ else 2*u), y0_+(2*w if up_ else w), FL), (x0, y0_+(2*w if up_ else w), FL)]; rot.append(R.art("t_mat", p[1:]+p[:1] if up_ else p))
for i0 in (0, 5): [mat(i0+i, j, 0) for i in (0, 2) for j in (0, 3, 4)]; [mat(i0+i, 1, 1) for i in range(4)]
mat(4, 0, 1); mat(4, 3, 1); hx, hy = 0, IF+2.5*w; R.skin(rot)
rx("t_dark", hx-u/2, hx+u/2, hy-w/2, hy+w/2, FL-.01, FL+.035, "bt"); R.skin([R.art("t_hearth", [(hx+a*u/2, hy+b*w/2, FL+.035) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])])
bx("oak", -IX-.1, IX+.1, IF-.1, IB+.1, FL-.05, FL-.006)                 # floor under the mats
for a, b, c, d in ((-OP, OP, CY-WY-.05, IF), (IX, WX+.05, y0, y1)): bx("oak", a, b, c, d, FL-.03, FL+.004)      # thresholds
def lathe(key, rows_, at, n=6, P=R): P.grid([P.circle(r, z, n, at) for r, z in rows_], lambda i, j: P.uvs(key, *F0(4)))
def kettle(x, y, z, k=1., key="t_iron"):
    lathe(key, [(.09*k, z-.005), (.15*k, z+.07*k), (.13*k, z+.16*k), (.035*k, z+.20*k), (.004, z+.25*k)], (x, y)); R.beam(key, (x+.11*k, y, z+.08*k), (x+.23*k, y, z+.17*k), .035*k); [R.beam(key, a, b, .022*k) for a, b in (((x, y-.11*k, z+.14*k), (x, y-.08*k, z+.31*k)), ((x, y-.09*k, z+.30*k), (x, y+.09*k, z+.30*k)), ((x, y+.08*k, z+.31*k), (x, y+.11*k, z+.14*k)))]
kettle(hx, hy, FL+.075, 1.25); [rx("t_iron", hx+a-.02, hx+a+.02, hy+b-.02, hy+b+.02, FL+.03, FL+.10, "bt") for a, b in ((-.09, -.06), (.09, -.06), (0, .10))]
cup = lambda x, y, z, key="t_green": lathe(key, [(.03, z-.004), (.052, z+.075), (.004, z+.05)], (x, y), 5)
def table(x, y, w_, d_, h=.36):
    z = FL+h; rx("t_wood", x-w_/2, x+w_/2, y-d_/2, y+d_/2, z-.06, z, "t"); R.skin([R.art("t_top", [(x+a*w_/2, y+b*d_/2, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])]); q = [(s*(w_/2-.10), t*(d_/2-.10)) for s in (-1, 1) for t in (-1, 1)]
    [R.post("t_wood", x+a, y+b, FL-.004, z-.05, .09) for a, b in q]; [rx("t_wood", x-w_/2+.1, x+w_/2-.1, y+t*(d_/2-.10)-.02, y+t*(d_/2-.10)+.02, z-.13, z-.05, "tlr") for t in (-1, 1)]
    bx("oak", x-w_/2+.02, x+w_/2-.02, y-d_/2+.02, y+d_/2-.02, z-.045, z-.015, ""); [B.post("oak", x+a, y+b, FL-.02, z-.03, .05) for a, b in q[:1]]; return z      # hidden cores for the collision
def cushion(x, y, key="t_cushion", r=.27):
    mi, hi = [[(x+a*k, y+b*k, z) for a, b in ((-r, -r), (r, -r), (r, r), (-r, r))] for k, z in ((1, FL-.004), (.90, FL+.09))]; R.skin([R.fl(key, [p[j], p[(j+1) % 4], q[(j+1) % 4], q[j]]) for p, q in ((mi, hi),) for j in range(4)]+[R.art(key, hi)])
tx, ty = -2.35, -.05; z = table(tx, ty, 1.55, .80); kettle(tx-.30, ty+.08, z, .72, "t_clay"); [cup(tx+a, ty+b, z, k) for a, b, k in ((.05, -.16, "t_green"), (.34, .12, "t_white"))]; [cushion(tx+a, ty+b, k) for a, b, k in ((-.40, -.78, "t_cushion"), (.38, -.78, "t_cushion2"), (0, .78, "t_cushion"))]
tx, ty = 2.45, 1.00; z = table(tx, ty, 1.45, .76); kettle(tx+.25, ty+.05, z, .66, "t_iron"); [cup(tx+a, ty+b, z, k) for a, b, k in ((-.15, -.14, "t_white"), (-.42, .10, "t_green"))]; [cushion(tx+a, ty-.76, k) for a, k in ((-.36, "t_cushion2"), (.38, "t_cushion"))]
# alcove with a scroll, shelves beside it
A0, A1, A2, AD = -2.62, .10, 2.62, .72; yb = IB-AD
rx("t_wood", A0, A1, yb, IB, FL-.01, FL+.13, "bk"); rx("t_wood", A1, A2, yb, IB, FL-.01, FL+.06, "bk"); bx("oak", A0+.04, A2-.04, yb+.04, IB+.02, FL-.02, FL+.05); bx("oak", A0+.04, A1-.04, yb+.04, IB+.02, FL+.04, FL+.11)
for a in (A0, A1, A2): rx("t_wood", a-.07, a+.07, yb-.07, yb+.07, FL-.01, CE, "bt"); bx("oak", a-.04, a+.04, yb-.04, yb+.04, FL-.02, CE)
rx("t_wood", A0, A2, yb-.045, yb+.045, 2.46, 2.60, "lr"); R.skin([W("t_plaster", (A0, yb), (A2, yb), 2.55, CE)]+[W("t_plaster", *q, FL, CE) for q in (((A0-.02, IB), (A0-.02, yb)), ((A0+.02, yb), (A0+.02, IB)), ((A1-.02, IB), (A1-.02, yb)), ((A1+.02, yb), (A1+.02, IB)), ((A2-.02, IB), (A2-.02, yb)), ((A2+.02, yb), (A2+.02, IB)))])
for a in (A0, A1, A2): bx("oak", a-.015, a+.015, yb, IB+.05, FL-.02, 2.6)
sx = (A0+A1)/2; R.skin([R.art("t_scroll", [BW.at(sx+a, .02, z) for a, z in ((-.36, 1.02), (.36, 1.02), (.36, 2.28), (-.36, 2.28))])]); [BW.box("t_dark", sx-.42, sx+.42, -.01, .05, z, z+.045, "w") for z in (.99, 2.27)]
vx, vy, vz = A0+.55, IB-.38, FL+.13; lathe("t_green", [(.06, vz-.004), (.11, vz+.12), (.09, vz+.24), (.045, vz+.30), (.06, vz+.35)], (vx, vy))
tw = [((-.06, 0, .26), (.10, -.04, .72)), ((.06, 0, .26), (-.14, .02, .62)), ((.06, -.03, .56), (.24, -.05, .74))]
for a, b in tw: a, b = [Vector((vx, vy, vz))+Vector(c) for c in (a, b)]; R.beam("t_twig", a, b, .022); lathe("t_bloom", [(.004, b.z-.05), (.055, b.z), (.004, b.z+.05)], (b.x, b.y), 4)
rx("t_dark", sx+.30, sx+.86, IB-.50, IB-.24, vz-.005, vz+.07)
cx0, cx1 = A1+.06, A2-.06; rx("t_wood", cx0, cx1, IB-.46, IB, 1.86, 2.34, "k"); n = 4; dw = (cx1-cx0-.04)/n; R.skin([R.art("t_door", [BW.at(cx0+.02+dw*i+a, .464, z) for a, z in ((0, 1.88), (dw, 1.88), (dw, 2.32), (0, 2.32))], i % 2 == 1) for i in range(n)])
cm = (cx0+cx1)/2+.15; rx("t_wood", cx0, cm, IB-.42, IB, 1.44, 1.49, "kl"); rx("t_wood", cm-.05, cx1, IB-.42, IB, 1.14, 1.19, "kr"); rx("t_wood", cm-.05, cm, IB-.40, IB, 1.18, 1.45, "kbt")
rx("t_wood", cx0, cx0+1.24, IB-.48, IB, FL+.05, FL+.56, "bkl"); R.skin([R.art("t_door", [BW.at(cx0+.03+.59*i+a, .484, z) for a, z in ((0, FL+.09), (.59, FL+.09), (.59, FL+.52), (0, FL+.52))], i == 1) for i in (0, 1)]); bx("oak", cx0+.03, cx0+1.21, IB-.44, IB+.02, FL+.03, FL+.53)
kettle(cx1-.40, IB-.22, 1.19, .62); lathe("t_green", [(.06, 1.486), (.09, 1.56), (.05, 1.66)], (cx0+.35, IB-.2)); [cup(cx0+.72+.15*i, IB-.2, 1.49, k) for i, k in enumerate(("t_white", "t_green"))]; lathe("t_clay", [(.07, FL+.556), (.12, FL+.66), (.07, FL+.80), (.08, FL+.83), (.004, FL+.80)], (cx0+.35, IB-.24)); rx("t_wood", cx0+.65, cx0+1.05, IB-.34, IB-.14, FL+.555, FL+.66)
# ================================================================ lamps
def globe(P, key, x, y, z, r, h, n, prof):
    """round paper lantern: its picture runs once round"""
    _, cx, cy, w, hh, _ = REG[key]; U = lambda j: (cx+1+(w-2)*j/n)/G; V = lambda t: (cy+1+(hh-2)*t)/G; a = len(P.v)
    P.grid([P.circle(r*k, z-h+h*t, n, (x, y)) for k, t in prof], lambda i, j: [(U(j), V(prof[i][1])), (U(j+1), V(prof[i][1])), (U(j+1), V(prof[i+1][1])), (U(j), V(prof[i+1][1]))]); P.f.append(list(range(a, a+n))[::-1]); P.uv.append([(U(n/2), V(.5))]*n); P.solids[-1] = (P.solids[-1][0], len(P.f))
def bulb(x, y, z, r=.07, n=5): L.grid([L.circle(r*k, z+r*a, n, (x, y)) for k, a in ((.5, -.8), (1, 0), (.5, .8))], lambda i, j: [(.5, .5)]*4); m = len(L.v); L.f.append(list(range(m-3*n, m-2*n))[::-1]); L.uv.append([(.5, .5)]*n); L.solids[-1] = (L.solids[-1][0], len(L.f))
RD = ((.42, 0), (.90, .24), (1, .5), (.90, .76), (.42, 1)); SM = ((.55, 0), (1, .5), (.55, 1))
lx, ly = -.10, -3.30; globe(B, "lantern", lx, ly, 2.86, .23, .46, 8, RD); B.post("iron", lx, ly, 2.38, 3.20, .05); bulb(lx, ly, 2.41)
for s in (-1, 1):
    for y in (-3.02, 3.42): globe(B, "lantern", s*4.95, y, 2.84, .14, .36, 5, SM); B.post("iron", s*4.95, y, 2.43, 3.37, .035)
globe(B, "lantern", .05, 3.42, 2.80, .14, .36, 5, SM); B.post("iron", .05, 3.42, 2.39, 3.25, .035)
globe(R, "t_lantern", -.10, .22, 2.62, .30, .56, 8, RD); R.post("t_dark", -.10, .22, 2.04, CE-.12, .04); bulb(-.10, .22, 2.06, .06)
w = [(lx, ly, 2.41), (lx, ly, 3.17), (lx, -2.25, 3.48), (lx, .22, 3.48), (lx, .22, 2.05)]; [L.beam(None, a, b, .02) for a, b in zip(w, w[1:])]      # hidden wire over the ceiling: ties the two bulbs together
print("PARTS", {p.name: sum(len(f)-2 for f in p.f) for p in (B, R, L)}); finish(B, R, L, box=[((-1.38, -4.2, .30), (1.38, -2.0, 2.35)), ((-1.38, -2.6, .30), (1.38, -2.0, 2.79)), ((3.96, y0+.02, .30), (4.4, y1-.02, 2.79))])
