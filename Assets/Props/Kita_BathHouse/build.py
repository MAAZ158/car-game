# Kita public bath after Maaz's picture: hip-and-gable roof, curved gable over the entrance, brick chimney, real bath room. All four sides are finished.
import sys, os; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H_, "..", "_Kita")); sys.path.insert(0, H_)
from kita import *
from bath_sheet import bath_sheet
class Wood(Wood):
    def pattern(self, key, a, b):
        """a picture cell on a face without its own coordinates: one plain colour from its middle"""
        _, x, y, w, h, m = REG[key]; return [((x+w/2)/G, (y+h/2)/G)]*len(a) if m == -1 and (max(a) == min(a) or max(b) == min(b)) else super().pattern(key, a, b)
kita_sheet(); bath_sheet(); B, R, L = Wood("Body"), Wood("Rooms"), Wood("Lamps")
CY = -.60; WX, WY = 6.90, 4.775; EX, EY = 8.00, 5.90                    # middle of the main house, half size of its walls and of its eaves
class C(Side):
    """a Side of a house whose middle is not the pivot"""
    def __init__(self, P, face, hx, hy, cx=0, cy=0): super().__init__(P, face, hx, hy); self.c = (cx, cy)
    def at(self, a, o, z): p = Side.at(self, a, o, z); return (p[0]+self.c[0], p[1]+self.c[1], z)
BASE, Z1, Z2, Z3, WT = .42, 1.65, 3.45, 4.50, 5.38                      # stone foot, beams, top of the walls
def bar(S, a0, a1, z, h=.16, o=.05): S.box("oak", a0, a1, -.01, o, z-h/2, z+h/2, "we")
def post(S, a, z0, z1, w=.18, o=.06): S.box("oak", a-w/2, a+w/2, -.01, o, z0, z1)
F, K, LS, RS = [C(B, f, WX, WY, 0, CY) for f in "fklr"]; YF, YB = CY-WY, CY+WY
# ================================================================ walls
f = []; q = lambda S, k, a0, a1, z0, z1, **o: f.append(S.quad(k, a0, a1, z0, z1, **o)); art = lambda S, k, a0, a1, z0, z1, o=0, flip=False: f.append(B.art(k, [S.at(a, o, z) for a, z in ((a0, z0), (a1, z0), (a1, z1), (a0, z1))], flip))
for S in (LS, RS):
    h = S.half; [art(S, "cement", -h+i*h/2, -h+(i+1)*h/2, 0, BASE) for i in range(4)]
    for z0, z1 in ((BASE, Z1), (Z1, Z2), (Z2, Z3), (Z3, WT)): q(S, "stucco", -h, h, z0, z1)
    for a in (-2.30, 0):
        for z0, z1 in ((Z1+.08, Z2-.08), (Z2+.08, Z3-.08)): [art(S, "frost", a+.07+i*1.08, a+.07+(i+1)*1.08, z0, z1, .02, i) for i in range(2)]
for s in (-1, 1):
    a0, a1 = sorted((s*3.0, s*WX)); m = s*4.95; art(F, "cement", a0, a1, 0, BASE); q(F, "stucco", a0, a1, BASE, Z1); q(F, "stucco", a0, a1, Z2, Z3)
    for b0, b1 in (sorted((s*3.0, m)), sorted((m, s*WX))): [art(F, "sash_bars_lit", b0+k*(b1-b0)/2, b0+(k+1)*(b1-b0)/2, Z1, Z2, .01) for k in (0, 1)]
q(F, "stucco", -WX, WX, Z3, WT)
for a0, a1 in ((-WX, -3.4), (3.3, WX)): art(K, "cement", a0, a1, 0, BASE); q(K, "stucco", a0, a1, BASE, Z2)
q(K, "stucco", -WX, WX, Z2, Z3); q(K, "stucco", -WX, WX, Z3, WT); B.skin(f)
for S in (LS, RS):
    h = S.half; [bar(S, -h, h, z) for z in (BASE+.06, Z1, Z2, Z3, WT-.14)]; [post(S, a, BASE, WT) for a in (-h+.09, -2.36, 0, 2.36, h-.09)]
    for a in (-2.30, 0): S.box("oak", a+1.10, a+1.19, -.01, .05, Z1, Z3, "wbt")
for s in (-1, 1):
    a0, a1 = sorted((s*3.0, s*WX)); [bar(F, a0, a1, z) for z in (BASE+.06, Z1, Z2, Z3)]; [post(F, s*a, BASE, WT) for a in (WX-.09, 4.95)]
[bar(F, -WX, WX, WT-.14)]; [bar(K, -WX, WX, z) for z in (Z3, WT-.14)]; [post(K, a, z, WT) for a, z in ((-WX+.09, .4), (-4.9, .4), (0, 4.4), (3.6, 4.4), (WX-.09, 3.9))]
for a in (-3.55, 3.55):                                                 # vents on the left side
    LS.box("iron", a-.34, a+.34, -.01, .05, 3.68, 4.26, "w"); [LS.box("unit", a-.30, a+.30, .04, .10, z, z+.05, "wet") for z in (3.75, 3.87, 3.99, 4.11)]
K.box("unit", 5.2, 5.6, -.01, .20, 4.55, 4.92, "w")
# ================================================================ main roof
COLS = (-1, -.62, .62, 1); up = lambda s: .26*max(0, (abs(s)-.62)/.38)**2; EDGE = .15; PR = ((0, 5.44), (.95, 5.80), (1.85, 6.30), (3.30, 7.28), (4.60, 8.24), (5.90, 9.10))      # (metres in from the eave, z)
def rz(y): return float(np.interp(min(y-CY+EY, CY+EY-y), [p[0] for p in PR], [p[1] for p in PR]))      # height of the roof over y
def ry(z): return float(np.interp(z, [p[1] for p in PR], [p[0] for p in PR]))+CY-EY                  # front slope: y at a height
f = []
for face in "frkl":
    P = [[(s*((EX if face in "fk" else EY)-d), C(B, face, EX-d, EY-d, 0, CY), z+up(s)*k) for s in COLS] for (d, z), k in zip(PR[:3], (1, .4, 0))]; pt = lambda c, dz=0: c[1].at(c[0], 0, c[2]+dz); v = 0
    for lo, hi, (a, za), (b, zb) in zip(P, P[1:], PR, PR[1:]):
        d = ((b-a)**2+(zb-za)**2)**.5/2.16
        for i in range(3): f.append(B.st("tile", [pt(lo[i]), pt(lo[i+1]), pt(hi[i+1]), pt(hi[i])], (lo[i][0], lo[i+1][0], hi[i+1][0], hi[i][0]), (v, v+d)))
        v += d
    w = C(B, face, WX, WY, 0, CY)
    for a, b in zip(P[0], P[0][1:]): k = w.half/P[0][-1][0]; f.append(B.st("eavetile", [pt(a, -EDGE), pt(b, -EDGE), pt(b), pt(a)], (a[0], b[0], b[0], a[0]))); f.append(B.st("rafter", [w.at(a[0]*k, 0, WT), w.at(b[0]*k, 0, WT), pt(b, -EDGE), pt(a, -EDGE)], (a[0]*k, b[0]*k, b[0], a[0]), (1, 1, 0, 0)))
RX, GX = 6.42, 5.95; rows = [(EY-d, z) for d, z in PR[2:]]; v = 0       # upper roof: half length, gable wall
for (y0, z0), (y1, z1) in zip(rows, rows[1:]):
    d = ((y1-y0)**2+(z1-z0)**2)**.5/2.16
    for s in (-1, 1):
        f.append(B.st("tile", [(-x*RX*s, CY+s*y, z) for x, y, z in ((-1, y0, z0), (1, y0, z0), (1, y1, z1), (-1, y1, z1))], 2*RX, (.1, .1+d)))
        for g in (-1, 1): p = [(g*GX, CY+s*y0, z0-.05), (g*RX, CY+s*y0, z0-.05), (g*RX, CY+s*y1, z1-.05), (g*GX, CY+s*y1, z1-.05)]; w = [(g*RX, CY+s*y0, z0-.36), (g*RX, CY+s*y1, z1-.36), (g*RX, CY+s*y1, z1), (g*RX, CY+s*y0, z0)]; f.append(B.st("oak", p if s*g > 0 else p[::-1], .5)); f.append(B.st("honey", w if s*g < 0 else w[::-1], 1.6, (0, 1) if s*g < 0 else (1, 0)))
B.skin(f)
def beam(key, a, b, w, h):
    """bar without ends and without its hidden underside"""
    T = Wood("t"); T.beam(key, a, b, w, h); g = [([T.v[i] for i in p], u) for p, u in zip(T.f, T.uv)]; g.remove(min(g, key=lambda p: sum(c.z for c in p[0]))); B.skin(g)
def oni(x, y, z, w=.34, h=.42, along="y"):
    """end tile of a ridge: a shield with a small horn"""
    a, b = (w, .09) if along == "y" else (.09, w); B.block("tilecap", (x-a, y-b, z-.10), (x+a, y+b, z+h*.62), "b"); B.block("tilecap", (x-a*.55, y-b*.8, z+h*.6), (x+a*.55, y+b*.8, z+h), "b")
for g in (-1, 1):
    x = g*GX; T = [(x, CY-g*a, z) for a, z in ((rows[0][0], 6.24), (-rows[0][0], 6.24))]+[(x, CY+g*rows[1][0], rows[1][1]-.05), (x, CY, 9.05), (x, CY-g*rows[1][0], rows[1][1]-.05)]
    B.skin([(lambda p: ([Vector(c) for c in p], [((c[1]*g+9)/7.68, B.at("bars", min(1, (c[2]-6.2)/2.9))) for c in p]))([T[0], T[1], T[2], T[3], T[4]])])
    lo, hi = sorted((g*(GX-.02), g*(GX+.12))); B.block("oak", (lo, CY-3.6, 6.28), (hi, CY+3.6, 6.50), "b"); lo, hi = sorted((g*(RX-.05), g*(RX+.05))); B.prism("honey", [(CY-.42, 8.62), (CY-.16, 8.10), (CY, 7.92), (CY+.16, 8.10), (CY+.42, 8.62), (CY, 8.95)], lo, hi, "x")
    for s in (-1, 1):
        for (y0, z0), (y1, z1) in zip(rows, rows[1:]): beam("ridge", (g*(RX-.62), CY+s*y0, z0+.06), (g*(RX-.62), CY+s*(y1-.03), z1+.06), .32, .26)
        oni(g*(RX-.62), CY+s*(rows[0][0]+.02), 6.32, .20, .34); p = [Vector((g*(EX-d), CY+s*(EY-d), z+.26*k+.06)) for (d, z), k in zip(PR[:3], (1, .4, 0))]
        for a, b in zip(p, p[1:]): beam("ridge", a, b+(b-a).normalized()*.05, .30, .26)
        o = Vector((g, s, 0)).normalized(); t = Vector((-o.y, o.x, 0)); c = p[0]-o*.12; lo_, hi_ = [[c+o*x_+t*y_*k+Vector((0, 0, z)) for x_, y_ in ((-.20, -.16), (.10, -.16), (.10, .16), (-.20, .16))] for z, k in ((-.12, 1), (.30, .7))]; B.skin([B.fl("tilecap", [lo_[j], lo_[(j+1) % 4], hi_[(j+1) % 4], hi_[j]]) for j in range(4)]+[B.fl("tilecap", hi_)])
    oni(g*(RX+.02), CY, 9.05, .30, .46, "x")
B.block("ridge", (-RX, CY-.20, 9.0), (RX, CY+.20, 9.28), "blr"); B.block("tilecap", (-RX, CY-.13, 9.27), (RX, CY+.13, 9.35), "blr")
# ================================================================ gable on the front slope
GF, GW = -4.85, -4.42; cv = [(0, 8.74), (1.75, 7.42), (3.75, 6.36)]     # front edge, lattice wall; (x, z) down the slope
f = []
for s in (-1, 1):
    for (x0, z0), (x1, z1), v in zip(cv, cv[1:], (0, .02)):             # tiles: rows across, valley where the main roof comes through
        b0, b1 = ry(z0-.02), max(ry(z1-.02), GF+.02); d = ((x1-x0)**2+(z1-z0)**2)**.5/2.16; p = [(s*x1, GF, z1), (s*x1, b1, z1), (s*x0, b0, z0), (s*x0, GF, z0)]; u = (0, b1-GF, b0-GF, 0); w = (v, v, min(1, v+d), min(1, v+d))
        f.append(B.st("tile", p, u, w) if s > 0 else B.st("tile", p[::-1], u[::-1], w[::-1]))
        for k, (za, zb, y, key) in enumerate(((0, -.13, GF, "eavetile"), (-.13, -.46, GF+.05, "honey"))): p = [(s*x0, y, z0+zb), (s*x1, y, z1+zb), (s*x1, y, z1+za), (s*x0, y, z0+za)]; f.append(B.st(key, p if s > 0 else [p[1], p[0], p[3], p[2]], 2.2))
        p = [(s*x0, GW, z0-.13), (s*x1, GW, z1-.13), (s*x1, GF, z1-.13), (s*x0, GF, z0-.13)]; f.append(B.st("oak", p[::-1] if s < 0 else p, .4)) if 0 else f.append(B.st("oak", p if s < 0 else p[::-1], .45))
B.skin(f); T = [(-3.3, 6.45), (3.3, 6.45), (1.75, 7.30), (0, 8.6), (-1.75, 7.30)]; B.skin([([Vector((x, GW, z)) for x, z in T], [((x+9)/7.68, B.at("bars", min(1, (z-6.4)/2.3))) for x, z in T])])
B.block("oak", (-3.1, GW-.10, 6.36), (3.1, GW+.02, 6.62), "bk"); B.prism("honey", [(-.42, 8.18), (-.16, 7.70), (0, 7.52), (.16, 7.70), (.42, 8.18), (0, 8.50)], GF-.02, GF+.08, "y"); B.block("ridge", (-.17, GF-.02, 8.66), (.17, ry(8.9), 8.94), "b"); oni(0, GF-.02, 8.78, .28, .50)
for s in (-1, 1):
    for (x0, z0), (x1, z1) in zip(cv, cv[1:]): beam("ridge", (s*x1, GF+.20, z1+.05), (s*x0, GF+.20, z0+.05), .26, .20)
# ================================================================ lean-tos and the vent house on the back slope
def shed(x0, x1, ye, ze, yt, zt, t=.13):
    """one roof slope to the back: eave (ye, ze), top (yt, zt)"""
    d = ((yt-ye)**2+(zt-ze)**2)**.5; n = max(1, round(d/2.16+.2)); w = x1-x0; f = []
    for i in range(n): (a, za), (b, zb) = [(ye+(yt-ye)*k/n, ze+(zt-ze)*k/n) for k in (i, i+1)]; f.append(B.st("tile", [(x1, a, za), (x0, a, za), (x0, b, zb), (x1, b, zb)], w, (0, min(1, d/n/2.16))))
    f += [B.st("eavetile", [(x1, ye, ze-t), (x0, ye, ze-t), (x0, ye, ze), (x1, ye, ze)], w), B.st("rafter", [(x1, yt, zt-t), (x0, yt, zt-t), (x0, ye, ze-t), (x1, ye, ze-t)], w, (1, 1, 0, 0))]
    for x, s in ((x0, -1), (x1, 1)): p = [(x, ye, ze-t-.06), (x, yt, zt-t-.06), (x, yt, zt), (x, ye, ze)]; f.append(B.st("oak", p if s > 0 else p[::-1], d))
    B.skin(f)
def sash(S, a0, a1, z0, z1, keys, d=.05):
    S.box("oak", a0-.07, a1+.07, -.01, d, z0-.07, z1+.07, "w"); w = (a1-a0)/len(keys); B.skin([B.art(k, [S.at(a, d+.004, z) for a, z in ((a0+i*w, z0), (a0+(i+1)*w, z0), (a0+(i+1)*w, z1), (a0+i*w, z1))], i % 2) for i, k in enumerate(keys)])
for x0, x1, yw, ye, ze, zt in ((-3.3, 3.4, 7.92, 8.40, 3.54, 4.74), (-6.75, -3.3, 7.12, 7.62, 3.24, 4.06)):
    A = C(B, "k", (x1-x0)/2, 1, (x0+x1)/2, yw-1); h = A.half; zr = lambda y: ze+(ye-y)/(ye-YB)*(zt-ze)-.10; f = [A.quad("stucco", -h, h, .35, zr(yw), v=(.1, .95))]+[B.art("cement", [A.at(a, .02, z) for a, z in ((-h, 0), (h, 0), (h, .38), (-h, .38))])]
    for x, s in ((x0, -1), (x1, 1)): p = [(x, YB, 0), (x, yw, 0), (x, yw, zr(yw)), (x, YB, zr(YB))]; f.append(B.st("stucco", p if s > 0 else p[::-1], yw-YB))
    B.skin(f); shed(x0-.15, x1+.15, ye, ze, YB-.02, zt); [B.post("oak", x+s*.03, yw-.05, 0, zr(yw), .13) for x, s in ((x0, 1), (x1, -1))]
    if x0 > -4: sash(A, -2.80, -1.40, 1.95, 2.70, ["frost"]*2); sash(A, -.95, .45, 1.95, 2.70, ["frost"]*2); A.box("oak", .98, 1.92, -.01, .06, .36, 2.42, "wb"); A.box("unit", 1.05, 1.85, .05, .075, .38, 2.35, "wb"); B.skin([B.art("sash_dark", [A.at(a, .08, z) for a, z in ((1.18, 1.45), (1.72, 1.45), (1.72, 2.2), (1.18, 2.2))])]); A.box("unit", .88, 2.02, -.01, .42, 2.58, 2.68, "w"); A.box("cement", .8, 2.1, -.01, .30, 0, .30, "wb")
    else: A.box("oak", -.98, .98, -.01, .05, 1.92, 2.70, "w"); B.skin([A.quad("bars", -.9, .9, 2.0, 2.62, o=.055)])
B.tube("unit", [(2.85, 7.86, 3.3), (2.85, 7.86, 5.6)], .10, 6); B.block("unit", (2.71, 7.72, 5.55), (2.99, 8.0, 5.70), ""); B.tube("unit", [(3.2, 7.955, 3.1), (3.2, 7.955, 1.05), (2.45, 7.955, 1.05), (2.45, 7.955, .05)], .07, 4)
VY = 1.72; B.skin([B.st("stucco", [(1.95, VY, 7.3), (-1.95, VY, 7.3), (-1.95, VY, 8.5), (1.95, VY, 8.5)], 3.9)]+[B.st("stucco", p if s > 0 else p[::-1], 2) for s in (-1, 1) for p in [[(s*1.95, VY, 7.3), (s*1.95, VY, 8.5), (s*1.95, .2, 9.1), (s*1.95, .2, 8.4)]]])
V = C(B, "k", 1.95, 1, 0, VY-1); V.box("oak", -1.95, 1.95, -.01, .06, 7.62, 8.42, "wb"); B.skin([V.quad("bars", a, a+1.72, 7.72, 8.32, o=.065) for a in (-1.80, .08)]); shed(-2.40, 2.40, 2.32, 8.34, .05, 9.26); B.skin([B.st("tile", [(-2.40, -.45, 9.02), (2.40, -.45, 9.02), (2.40, .05, 9.26), (-2.40, .05, 9.26)], 4.8, (0, .25))]); B.block("ridge", (-2.45, -.07, 9.20), (2.45, .17, 9.40), "b"); [oni(s*2.45, .05, 9.18, .16, .33, "x") for s in (-1, 1)]
# ================================================================ curved gable over the entrance
FL = .24; PY, PF = -7.05, -8.40; HC = [(0, 5.92), (.75, 5.80), (1.45, 5.42), (2.10, 4.90), (2.75, 4.46), (3.45, 4.22), (4.20, 4.20)]; cur = [(-x, z) for x, z in HC[:0:-1]]+HC; f = []; v = 0
for (x0, z0), (x1, z1) in zip(cur, cur[1:]):
    d = ((x1-x0)**2+(z1-z0)**2)**.5/2.16; v = 0 if v+d > 1 else v; L_ = d*2.16; yb = YF+.1
    f.append(B.st("tile", [(x0, yb, z0), (x0, PF+.16, z0), (x1, PF+.16, z1), (x1, yb, z1)], (3, 0, 0, 3), (v, v, v+d, v+d))); f.append(B.fl("verdigris", [(x0, PF+.16, z0), (x0, PF, z0-.07), (x1, PF, z1-.07), (x1, PF+.16, z1)])); f.append(B.fl("verdigris", [(x0, PF, z0-.24), (x1, PF, z1-.24), (x1, PF, z1-.07), (x0, PF, z0-.07)]))
    f.append(B.st("honey", [(x0, PF+.10, z0-.60), (x1, PF+.10, z1-.60), (x1, PF+.10, z1-.22), (x0, PF+.10, z0-.22)], (x0+5, x1+5, x1+5, x0+5))); f.append(B.st("oak", [(x0, yb, z0-.24), (x1, yb, z1-.24), (x1, PF, z1-.24), (x0, PF, z0-.24)], (x0+5, x1+5, x1+5, x0+5))); v += d
for s in (-1, 1): p = [(s*4.2, PF, 3.96), (s*4.2, yb, 3.96), (s*4.2, yb, 4.20), (s*4.2, PF, 4.14)]; f.append(B.st("verdigris" if 0 else "eavetile", p if s > 0 else p[::-1], 3))
f.append(([Vector((x, PY, z)) for x, z in ((-2.7, 3.9), (2.7, 3.9), (2.10, 4.55), (1.45, 5.08), (.75, 5.46), (0, 5.58), (-.75, 5.46), (-1.45, 5.08), (-2.10, 4.55))], [((x+3)/9, B.at("stucco", (z-3.85)/1.8)) for x, z in ((-2.7, 3.9), (2.7, 3.9), (2.10, 4.55), (1.45, 5.08), (.75, 5.46), (0, 5.58), (-.75, 5.46), (-1.45, 5.08), (-2.10, 4.55))]))
B.skin(f); B.block("ridge", (-.18, PF+.30, 5.84), (.18, -5.3, 6.10), "bk"); oni(0, PF+.28, 5.90, .42, .52)
B.prism("honey", [(-.75, 5.42), (-.45, 5.05), (-.14, 5.02), (0, 4.80), (.14, 5.02), (.45, 5.05), (.75, 5.42), (0, 5.62)], PF+.04, PF+.14, "y"); B.prism("oak", [(-.9, 3.95), (.9, 3.95), (.45, 4.28), (.16, 4.75), (-.16, 4.75), (-.45, 4.28)], PY-.10, PY+.02, "y")
PO = C(B, "f", 3.0, 1, 0, PY+1); bx = lambda c, x0, x1, y0, y1, z0, z1, skip="b", P=B: P.block(c, (x0, y0, z0), (x1, y1, z1), skip)
bx("oak", -3.12, 3.12, PY-.14, PY+.14, 3.72, 3.96, ""); bx("oak", -3.0, 3.0, PY-.09, PY+.09, 2.98, 3.16, ""); bx("oak", -.09, .09, PY-.08, PY+.06, 3.1, 3.75, "bt"); B.skin([B.art("sash_bars_lit", [PO.at(a+x, .02, z) for x, z in ((0, 3.14), (.935, 3.14), (.935, 3.74), (0, 3.74))]) for a0 in (-2.88, .08) for a in (a0, a0+.935, a0+1.87)])
for s in (-1, 1):
    x = s*2.96; bx("oak", x-.14, x+.14, PY-.14, PY+.14, .1, 3.75, "bt"); bx("cement", x-.20, x+.20, PY-.20, PY+.20, .1, .42, "b"); bx("oak", x-.12, x+.12, PF+.55, PY, 3.74, 3.92, "k"); bx("honey", x-.17, x+.17, PF+.62, PF+.86, 3.90, 4.06, "b")      # posts and the arms that carry the curved roof
    a, b = sorted((s*1.42, s*2.84)); bx("oak", a, b, PY-.045, PY+.045, FL-.02, 2.99, "bt"); D = [a+.09, (a+b)/2-.03, (a+b)/2+.03, b-.09]
    for c0, c1 in ((D[0], D[1]), (D[2], D[3])): B.skin([B.art("sash_bars_lit", [PO.at(a, .05, z) for a, z in ((c0, 1.42), (c1, 1.42), (c1, 2.86), (c0, 2.86))]), PO.quad("siding", c0, c1, FL+.12, 1.28, o=.05)])      # lattice doors, pushed aside
    P_ = C(B, "r" if s > 0 else "l", 3.0, .85, 0, (PY+YF)/2); h = P_.half; B.skin([P_.quad("stucco", -h, h, z0, z1) for z0, z1 in ((BASE, Z1), (Z1, Z2), (Z2, 4.25))]+[B.art("cement", [P_.at(a, 0, z) for a, z in ((-h, 0), (h, 0), (h, BASE), (-h, BASE))])]); [bar(P_, -h, h, z) for z in (BASE+.06, Z1, Z2)]
for i in range(5): x = -1.38+i*.555; B.skin([B.st("stucco", p, .5, (.2, .9)) for p in ([(x, PY-.088, 2.58), (x+.53, PY-.088, 2.58), (x+.54, PY-.088, 3.0), (x, PY-.088, 3.0)], [(x+.53, PY-.032, 2.58), (x, PY-.032, 2.58), (x, PY-.032, 3.0), (x+.54, PY-.032, 3.0)])])      # split curtain
B.tube("honey", [(-1.46, PY-.06, 2.95), (1.46, PY-.06, 2.95)], .025, 4)
bx("cement", -4.0, 4.0, PF+.05, PY+.3, 0, .12); bx("cement", -3.0, 3.0, PY-.25, YF+.3, 0, FL-.015); bx("cement", -WX+.05, WX-.05, YF+.05, YB-.05, .05, FL-.015)      # steps, floor
for s in (-1, 1):                                                       # rain pipes on the four corners
    for t in (-1, 1): y = CY+t*WY; B.tube("iron", [(s*(EX-.35), CY+t*(EY-.35), 5.46), (s*(WX+.55), y+t*.45, 5.20), (s*(WX+.09), y-t*.09, 4.85), (s*(WX+.09), y-t*.09, .05)], .055, 3)
# ================================================================ chimney
X0, Y0 = 5.30, 6.90; N = 10; bx("cement", X0-1.08, X0+1.08, Y0-1.08, Y0+1.08, 0, .66)
bx("cement", X0-1.08, X0+1.08, YB-.10, Y0-1.0, 0, .09)      # paving to the house
def brick(rows):
    r = [B.circle(a, z, N, (X0, Y0)) for a, z in rows]; w = 2*pi*rows[0][0]/N/17.92; B.grid(r, lambda i, j: [(j*w+i*.13, B.at("brickwork", 0)), ((j+1)*w+i*.13, B.at("brickwork", 0)), ((j+1)*w+i*.13, B.at("brickwork", 1)), (j*w+i*.13, B.at("brickwork", 1))])
def ring(key, rows, at=(X0, Y0), P=B, n=N): P.grid([P.circle(a, z, n, at) for a, z in rows], lambda i, j: P.uvs(key, *F0(4)))
brick([(.96, .6), (.94, 1.75), (.92, 2.90)]); ring("cement", [(.925, 2.80), (1.0, 2.86), (1.0, 3.02), (.80, 3.10)]); hs = np.linspace(3.05, 19.45, 10); rr = lambda z: .82-.20*(z-3.05)/16.4; brick([(rr(z), z) for z in hs]); brick([(.70, 19.42), (.72, 20.28)]); ring("iron", [(rr(19.3), 19.28), (.76, 19.46), (.76, 19.62), (.70, 19.70)]); ring("iron", [(.72, 20.26), (.76, 20.30), (.74, 20.42), (.50, 20.42), (.48, 19.9)])
B.skin([B.fl("iron", B.circle(.49, 19.95, N, (X0, Y0)))])
for z in hs[1:-1]: ring("iron", [(rr(z)+.004, z-.07), (rr(z)+.045, z+.05)])
B.block("iron", (X0+.66, Y0-.02, 19.5), (X0+.70, Y0+.02, 21.0), "b")
for i in range(15): z = 3.9+i*1.02; x = X0+rr(z); B.block("iron", (x-.05, Y0-.16, z), (x+.14, Y0+.16, z+.04), "lt")
# ================================================================ THE ROOM
IX, IF, IB = 6.70, -5.20, 4.0; NX = 3.30; W = lambda key, p, r, z0, z1, u=None, v=(0, 1): R.st(key, [(*p, z0), (*r, z0), (*r, z1), (*p, z1)], (Vector(r)-Vector(p)).length if u is None else u, v)      # p, r: left and right end as seen from inside
rx = lambda c, x0, x1, y0, y1, z0, z1, skip="b": R.block(c, (x0, y0, z0), (x1, y1, z1), skip)
TT, AW, AN, CL, NE, NR = FL+2.25, 3.95, 4.42, 5.10, 5.16, 5.92          # top of the tiles, aisle ceiling at wall and nave, top of the high windows, nave ceiling
RW, LW, BW, FW = Side(R, "l", -IX, 1), Side(R, "r", -IX, 1), Side(R, "f", 1, -IB), Side(R, "k", 1, IF)      # inner walls; a: right wall = -y, left wall = y, back = x, front = -x
f = [];  n = 6
for i in range(n): a, b = IF+(IB-IF)*i/n, IF+(IB-IF)*(i+1)/n; f.append(R.st("b_floor", [(-IX, a, FL), (IX, a, FL), (IX, b, FL), (-IX, b, FL)], 2*IX))
f.append(R.st("b_floor", [(-2.84, PY+.05, FL), (2.84, PY+.05, FL), (2.84, IF, FL), (-2.84, IF, FL)], 5.68))
for p, r in (((-IX, IF), (-IX, IB)), ((-IX, IB), (IX, IB)), ((IX, IB), (IX, IF))): f += [W("b_wall", p, r, FL, TT), W("b_plaster", p, r, TT, AW)]
for s in (-1, 1): p, r = ((IX, IF), (2.2, IF)) if s > 0 else ((-2.2, IF), (-IX, IF)); f += [W("b_wall", p, r, FL, TT), W("b_plaster", p, r, TT, AW)]
f += [W("b_plaster", (2.2, IF), (-2.2, IF), 3.06, AW)]
for y, s in ((IB, 1), (IF, -1)):                                        # gable ends over the side aisles and the nave
    p = [(-IX, y, AW), (IX, y, AW), (IX, y, AW+.02), (NX, y, AN), (NX, y, NE), (0, y, NR), (-NX, y, NE), (-NX, y, AN), (-IX, y, AW+.02)]
    for t in ([p[0], (-NX, y, AW), p[7]], [(NX, y, AW), p[1], p[3]], [(-NX, y, AW), (NX, y, AW), p[4], p[6]], [p[6], p[4], p[5]]): m = [(c[0]/9+1, R.at("b_plaster", min(1, (c[2]-AW)/2))) for c in t]; f.append(([Vector(c) for c in (t if s > 0 else t[::-1])], m if s > 0 else m[::-1]))
for s in (-1, 1):                                                       # ceilings: boards, rafters come below
    p = [(s*IX, IF, AW), (s*IX, IB, AW), (s*NX, IB, AN), (s*NX, IF, AN)]; f.append(R.st("b_ceil", p if s < 0 else p[::-1], IB-IF, (0, 1) if s < 0 else (1, 0))); p = [(s*NX, IF, NE), (s*NX, IB, NE), (0, IB, NR), (0, IF, NR)]; f.append(R.st("b_ceil", p if s < 0 else p[::-1], IB-IF, (0, 1) if s < 0 else (1, 0)))
    p, r = ((s*NX, IF), (s*NX, IB)) if s < 0 else ((s*NX, IB), (s*NX, IF)); f.append(W("b_pane", p, r, AN+.10, CL+.08))
    for y in (-1.9, 1.5): p = [(s*2.35, y, NE+(NR-NE)*.29-.02), (s*2.35, y+1.4, NE+(NR-NE)*.29-.02), (s*.95, y+1.4, NE+(NR-NE)*.71-.02), (s*.95, y, NE+(NR-NE)*.71-.02)]; f.append(R.st("b_pane", p if s < 0 else p[::-1], 1.5))      # roof lights
R.skin(f); wb = lambda a, b, w, h: R.beam("b_wood", a, b, w, h)
for s in (-1, 1):
    rx("b_wood", *sorted((s*NX, s*(NX+.24)) if 0 else (s*(NX-.02), s*(NX+.24))), IF, IB, AN-.24, AN+.12, "fk"); rx("b_wood", *sorted((s*(NX-.12), s*(NX+.02))), IF, IB, CL, CL+.16, "fk")
    for y in (-3.6, IB-.13, .2): rx("b_wood", *sorted((s*(NX-.06), s*(NX+.22))), y-.13, y+.13, FL+.18, AN-.2, "bt")      # posts on stone feet
    for y in (-3.6, .2): rx("b_stone", *sorted((s*(NX-.16), s*(NX+.32))), y-.24, y+.24, FL-.01, FL+.20)
    for i in range(8): y = IF+.6+i*1.14; R.beam("b_wood", (s*IX, y, AW-.05), (s*(NX+.2), y, AN-.05), .09, .11, "t")
    for y in (IF+.05, -2.6, .2, 2.3): rx("b_wood", *sorted((s*(NX-.10), s*(NX+.02))), y-.06, y+.06, AN+.08, CL+.05, "bt")
    S = RW if s > 0 else LW; e = lambda y0, y1: (-y1, -y0) if s > 0 else (y0, y1)
    for z in (TT+.09, 3.62): S.box("b_wood", *e(IF, IB), -.01, .07, z-.08, z+.08, "we")
    for y in (-3.5, -1.3, .9, 3.1): a, b = e(y-.07, y+.07); S.box("b_wood", a, b, -.01, .06, TT+.1, AW, "wbt")
    R.skin([S.quad("b_pane", *e(y, y+1.0), 2.86, 3.36, o=.008) for y in (-1.15, -.10)])
for y in (-3.6, .2): wb((-NX, y, NE-.02), (NX, y, NE-.02), .20, .24); rx("b_wood", -.07, .07, y-.07, y+.07, NE+.08, NR, "bt"); [wb((s*1.7, y, NE+.05), (s*.05, y, NR-.12), .10, .12) for s in (-1, 1)]
wb((0, IF, NR-.06), (0, IB, NR-.06), .16, .18); [wb((s*1.65, IF, (NE+NR)/2-.03), (s*1.65, IB, (NE+NR)/2-.03), .12, .12) for s in (-1, 1)]
BW.box("b_wood", -NX, NX, -.01, .08, AN-.1, AN+.1, "we"); BW.box("b_wood", -NX, NX, -.01, .08, 3.50, 3.66, "we"); [BW.box("b_wood", a-.06, a+.06, -.01, .07, 3.6, 5.2 if a else 5.85, "wbt") for a in (-1.65, 0, 1.65)]
[S_.box("b_wood", -IX, IX, -.01, .07, AW-.08, AW+.08, "we") for S_ in (BW, FW)]; [S_.box("b_wood", *sorted((s*NX, s*IX)), -.01, .06, TT+.01, TT+.17, "we") for S_ in (BW, FW) for s in (-1, 1)]
# painted hill over the second bath
R.skin([R.art("b_mural", [BW.at(a, .03, z) for a, z in ((-2.35, 1.42), (3.10, 1.42), (3.10, 3.40), (-2.35, 3.40))])]); [BW.box("b_glaze", -2.43, 3.18, -.01, .06, z, z+.08, "w") for z in (1.35, 3.39)]; [BW.box("b_glaze", a, a+.08, -.01, .055, 1.42, 3.40, "wbt") for a in (-2.43, 3.10)]
# ---------------------------------------------------------------- big tub: skirting, tiled side, thick glazed rim with a step inside, water
TW_, TD, TH = 4.70, 3.20, .62; tc = (0, -.95); path0 = rounded(TW_/2, TD/2, .62, 3); path = lambda o: [(x+tc[0], y+tc[1]) for x, y in path0(o)]
R.loft("b_glaze", path, [(.07, FL-.01), (.07, FL+.07), (0, FL+.09)]); 
def tubside(z0, z1):
    p = path(0); n = len(p); s = [0]
    for i in range(n): s.append(s[-1]+(Vector(p[(i+1) % n])-Vector(p[i])).length)
    k = 9.6*round(s[-1]/.15)*.15/s[-1]/9.6; R.skin([R.st("b_side", [(*p[i], z0), (*p[(i+1) % n], z0), (*p[(i+1) % n], z1), (*p[i], z1)], (s[i]*k, s[i+1]*k, s[i+1]*k, s[i]*k)) for i in range(n)])
tubside(FL+.08, FL+TH-.08); R.loft("b_glaze", path, [(0, FL+TH-.10), (.06, FL+TH-.07), (.06, FL+TH-.01), (.02, FL+TH+.03), (-.20, FL+TH+.03)]); R.loft("b_white", path, [(-.20, FL+TH+.03), (-.26, FL+TH-.03), (-.26, FL+TH-.12)])
def water(p, z): xs, ys = [c[0] for c in p], [c[1] for c in p]; _, x, y, w, h, _ = REG["b_water"]; return [Vector((*c, z)) for c in p], [((x+1+(w-2)*(c[0]-min(xs))/(max(xs)-min(xs)))/G, (y+1+(h-2)*(c[1]-min(ys))/(max(ys)-min(ys)))/G) for c in p]
R.skin([water(path(-.26), FL+TH-.08)]); tube = lambda key, p, r=.028, n=3: R.tube(key, p, r, n)
for x in (-1.55, -1.05): y = tc[1]+TD/2; tube("b_chrome", [(x, y+.34, FL), (x, y+.34, FL+.95), (x, y+.10, FL+1.22), (x, y-.30, FL+1.10), (x, y-.42, FL+TH-.1)])      # hand rails of the steps
rx("b_glaze", -1.75, -.85, tc[1]+TD/2-.02, tc[1]+TD/2+.32, FL-.01, FL+.30, "bf")
rx("b_stone", 1.55, 2.05, tc[1]+TD/2-.24, tc[1]+TD/2+.02, FL+TH, FL+TH+.34); rx("b_stone", 1.63, 1.97, tc[1]+TD/2-.20, tc[1]+TD/2-.02, FL+TH+.33, FL+TH+.44); rx("b_dark", 1.66, 1.94, tc[1]+TD/2-.245, tc[1]+TD/2-.2, FL+TH+.14, FL+TH+.24, "bk"); rx("b_wash", 1.69, 1.91, tc[1]+TD/2-.30, tc[1]+TD/2-.24, FL+TH-.09, FL+TH+.22, "bk")      # stone spout with running water
for a, b, c, d in ((-TW_/2+.5, TW_/2-.5, -TD/2+.03, -TD/2+.22), (-TW_/2+.5, TW_/2-.5, TD/2-.22, TD/2-.03), (-TW_/2+.03, -TW_/2+.22, -TD/2+.5, TD/2-.5), (TW_/2-.22, TW_/2-.03, -TD/2+.5, TD/2-.5)): bx("cement", a, b, tc[1]+c, tc[1]+d, FL-.05, FL+TH-.02)      # hidden cores, only for the collision of the rim
# ---------------------------------------------------------------- second bath under the painting
a0, a1, y0 = -2.45, 3.20, 2.72; T2 = FL+.66
f = [W("b_side", (a0, y0), (a1, y0), FL, T2-.06, v=(0, 1)), W("b_side", (a0, IB), (a0, y0), FL, T2-.06), W("b_side", (a1, y0), (a1, IB), FL, T2-.06)]; R.skin(f); rx("b_glaze", a0-.05, a1+.05, y0-.05, y0+.24, T2-.07, T2, ""); [rx("b_glaze", *sorted((x, x+s*.24)), y0+.2, IB, T2-.07, T2, "k") for x, s in ((a0-.05, 1), (a1+.05, -1))]; rx("b_glaze", .30, .48, y0+.2, IB, T2-.07, T2-.01, "k"); rx("b_white", .32, .46, y0+.2, IB, T2-.16, T2-.05, "ktb")
R.skin([water([(p, y0+.2), (r, y0+.2), (r, IB), (p, IB)], T2-.10) for p, r in ((a0+.15, .33), (.45, a1-.15))]); bx("cement", a0+.04, a1-.04, y0+.04, y0+.18, FL-.05, T2-.08); rx("b_glaze", -.95, .05, y0-.36, y0, FL-.01, FL+.32, "bk")
for x in (-.95, .05): tube("b_chrome", [(x, y0-.30, FL+.3), (x, y0-.30, FL+1.15), (x, y0-.05, FL+1.30), (x, y0+.30, FL+1.05), (x, y0+.30, T2-.1)])
for x in (-1.6, 1.9): BW.box("b_stone", x-.22, x+.22, -.01, .20, 1.06, 1.26, "w"); BW.box("b_wash", x-.12, x+.12, .19, .24, T2-.11, 1.18, "wb")
# ---------------------------------------------------------------- washing places
CT = FL+.64; CD = .54
def lathe(key, rows, at, n=8, P=R): P.grid([P.circle(r, z, n, at) for r, z in rows], lambda i, j: P.uvs(key, *F0(4)))
def bucket(x, y, z=FL, r=.17):
    _, cx, cy, w, h, _ = REG["b_bucket"]; n = 8; U = lambda j: (cx+1+(w-2)*j/n)/G; V = lambda t: (cy+1+(h-2)*t)/G; R.grid([R.circle(r*.86, z-.005, n, (x, y)), R.circle(r, z+.22, n, (x, y))], lambda i, j: [(U(j), V(0)), (U(j+1), V(0)), (U(j+1), V(1)), (U(j), V(1))]); lathe("b_cream", [(r, z+.22), (r*.76, z+.05)], (x, y), n); R.skin([R.art("b_water", [(x+c, y+d, z+.12) for c, d in ((-.10, -.10), (.10, -.10), (.10, .10), (-.10, .10))])])
def stool(S, a, o):
    S.box("b_slat", a-.20, a+.20, o-.14, o+.14, FL+.27, FL+.32, ""); [S.box("b_wood", a+s*.15-.025, a+s*.15+.025, o-.12, o+.12, FL-.005, FL+.28, "bt") for s in (-1, 1)]
def places(S, a0, n, step, seed, buckets=()):
    """n washing places along a wall, the first one starts at a0: tiled bench, sunk basins, hot and cold tap, spout, mirror with shelf, shower"""
    a1 = a0+n*step; q = np.random.RandomState(seed); at = S.at; f = [S.quad("b_side", a0, a1, FL, CT-.05, o=CD-.03), S.quad("b_glaze", a0, a1, CT-.05, CT, o=CD) if 0 else R.fl("b_glaze", [at(a0, CD, CT-.06), at(a1, CD, CT-.06), at(a1, CD, CT), at(a0, CD, CT)]), R.fl("b_glaze", [at(a0, CD-.03, CT-.06), at(a1, CD-.03, CT-.06), at(a1, CD, CT-.06), at(a0, CD, CT-.06)][::-1])]
    top = lambda x0, x1, o0, o1: f.append(R.fl("b_glaze", [at(x0, o1, CT), at(x1, o1, CT), at(x1, o0, CT), at(x0, o0, CT)])); top(a0, a1, 0, .10); top(a0, a1, .47, CD)
    for e, x in ((0, a0), (1, a1)): p = [at(x, 0, FL), at(x, CD-.03, FL), at(x, CD-.03, CT), at(x, 0, CT)]; f.append(R.st("b_side", p if e == 0 else p[::-1], CD))
    c = [a0+step*(i+.5) for i in range(n)]; ed = [a0]+[v for m in c for v in (m-.29, m+.29)]+[a1]; [top(x0, x1, .10, .47) for x0, x1 in zip(ed[::2], ed[1::2])]
    for i, a in enumerate(c):
        o_ = [at(a-.29, .47, CT+.025), at(a+.29, .47, CT+.025), at(a+.29, .10, CT+.025), at(a-.29, .10, CT+.025)]; m_ = [at(a-.24, .43, CT+.025), at(a+.24, .43, CT+.025), at(a+.24, .14, CT+.025), at(a-.24, .14, CT+.025)]; b_ = [at(a-.17, .37, CT-.15), at(a+.17, .37, CT-.15), at(a+.17, .19, CT-.15), at(a-.17, .19, CT-.15)]; g_ = [at(a-.29, .47, CT-.005), at(a+.29, .47, CT-.005), at(a+.29, .10, CT-.005), at(a-.29, .10, CT-.005)]
        f += [R.fl("b_white", [o_[j], o_[(j+1) % 4], m_[(j+1) % 4], m_[j]]) for j in range(4)]+[R.fl(("b_white", "b_shade")[j % 2], [m_[j], m_[(j+1) % 4], b_[(j+1) % 4], b_[j]]) for j in range(4)]+[R.fl("b_white", [g_[j], g_[(j+1) % 4], o_[(j+1) % 4], o_[j]]) for j in range(4)]+[R.art("b_drain", b_)]
    R.skin(f)
    for i, a in enumerate(c):
        S.box("b_steelgrey", a-.21, a+.21, -.01, .04, CT+.19, CT+.31, "w"); tube("b_chrome", [at(a, .03, CT+.25), at(a, .20, CT+.28), at(a, .27, CT+.15)], .024, 4)
        for s, key in ((-1, "b_hot"), (1, "b_cold")): p = a+s*.135; z = CT+.25; h = .060; g = .020; o1, o2 = .03, .10; pt = lambda x, o, y: at(p+x, o, z+y); R.skin([R.fl("b_white", [pt(-h, o2, -g), pt(h, o2, -g), pt(h, o2, g), pt(-h, o2, g)]), R.fl("b_white", [pt(-g, o2+.002, -h), pt(g, o2+.002, -h), pt(g, o2+.002, h), pt(-g, o2+.002, h)]), R.fl(key, [pt(-g, o2+.004, -g), pt(g, o2+.004, -g), pt(g, o2+.004, g), pt(-g, o2+.004, g)])]+[R.fl("b_chrome", [pt(*a_, o1, b_), pt(*c_, o1, d_), pt(*c_, o2, d_), pt(*a_, o2, b_)]) for (*a_, b_), (*c_, d_) in (((-h, -g), (h, -g)), ((h, g), (-h, g)), ((g, -g), (g, g)), ((-g, g), (-g, -g)))][:0]+[R.fl("b_chrome", [pt(x0, o1, y0), pt(x1, o1, y1), pt(x1, o2, y1), pt(x0, o2, y0)][::-1]) for x0, y0, x1, y1 in ((h, -g, -h, -g), (g, h, g, -h))])      # tap: a cross with a red or blue cap
        S.box("b_wood", a-.25, a+.25, -.01, .04, CT+.46, CT+1.12, "w"); R.skin([R.art("b_mirror", [at(a+x, .043, z) for x, z in ((-.21, CT+.50), (.21, CT+.50), (.21, CT+1.08), (-.21, CT+1.08))])]); S.box("b_glaze", a-.25, a+.25, -.01, .15, CT+.40, CT+.44, "w")
        for k in range(2): x = a-.14+k*.11+q.uniform(0, .10); h = q.uniform(.12, .20); S.box(("b_amber", "b_green", "b_cream", "b_white")[q.randint(4)], x-.03, x+.03, .05, .11, CT+.435, CT+.44+h, "b"+{"l": "r", "r": "l"}[S.face])
        tube("b_chrome", [at(a, -.01, CT+1.20), at(a, .13, CT+1.27), at(a, .22, CT+1.20)], .018, 3); p = at(a, .24, 0); lathe("b_chrome", [(.02, CT+1.22), (.08, CT+1.14)], p[:2], 6); R.skin([R.fl("b_shade", R.circle(.08, CT+1.14, 6, p[:2])[::-1])])
        stool(S, a+q.uniform(-.08, .08), .92)
        if i in buckets: p = at(a+.42, .80, 0); bucket(p[0], p[1])
    for x in [a0+step*i for i in range(1, n)]: S.box("b_side", x-.03, x+.03, 0, .44, CT-.01, CT+.34, "wbt"); S.box("b_glaze", x-.045, x+.045, -.01, .46, CT+.34, CT+.38, "w")
places(RW, -2.35, 6, .98, 3, (1, 4)); places(LW, -.60, 3, .98, 5, (1,)); bucket(4.4, 2.2)
# ---------------------------------------------------------------- clothes lockers at the left wall, duck board, bench
cols, rws = 5, 5; A0, Aw, Z0, Zh, D_ = -4.95, .50, FL+.14, .40, .54; at = LW.at; A1 = A0+cols*Aw; ZT = Z0+rws*Zh
LW.box("b_wood", A0-.05, A1+.05, -.01, D_-.05, FL-.01, Z0+.01, "wb"); LW.box("b_wood", A0-.10, A1+.10, -.01, D_+.08, ZT, ZT+.09, "w"); [LW.box("b_wood", a-.05 if a < -4 else a, a if a < -4 else a+.05, -.01, D_, Z0, ZT, "wbt") for a in (A0, A1)]
R.skin([R.fl("b_dark", [at(A0, .055, FL), at(A1, .055, FL), at(A1, .055, ZT), at(A0, .055, ZT)])])      # dark back
OPEN = {(3, 0), (1, 1), (4, 2), (2, 4)}
[LW.box("b_wood", A0+i*Aw-.02, A0+i*Aw+.02, D_-.06, D_-.005, Z0, ZT, "wbt") for i in range(1, cols)]; [LW.box("b_wood", A0, A1, D_-.06, D_-.01, Z0+j*Zh-.02, Z0+j*Zh+.02, "we") for j in range(1, rws)]
for i in range(cols):
    for j in range(rws):
        a, z = A0+i*Aw, Z0+j*Zh; a_, b_, c_, d_ = a+.015, a+Aw-.015, z+.015, z+Zh-.015
        if (i, j) not in OPEN: LW.box("b_wood", a_, b_, D_-.03, D_+.018, c_, d_, "wbr"); R.skin([R.art("b_locker", [at(x, D_+.021, y) for x, y in ((a_, c_), (b_, c_), (b_, d_), (a_, d_))])]); LW.box("b_brass", b_-.085, b_-.055, D_+.015, D_+.05, z+.13, z+.25, "wbt")
        else:                                                           # open door, dark inside, a folded towel
            p = lambda x, o, y: at(x, o, y); q = [(a_, c_), (b_, c_), (b_, d_), (a_, d_)]; R.skin([R.fl("b_dark", [p(x, .06, y) for x, y in q])]+[R.fl("b_dark", [p(*q[k][:1], D_-.04, q[k][1]), p(q[(k+1) % 4][0], D_-.04, q[(k+1) % 4][1]), p(q[(k+1) % 4][0], .06, q[(k+1) % 4][1]), p(q[k][0], .06, q[k][1])]) for k in range(4)])
            LW.box("b_wood", a_-.012, a_+.018, D_-.02, D_+.40, c_, d_, "w"); LW.box(("b_cream", "b_green", "b_amber", "b_white")[(i+j) % 4], a_+.08, b_-.08, .14, .42, c_-.005, c_+.12, "wb")
rx("b_wood", -IX+.75, -IX+1.65, A0, A1, FL-.01, FL+.07, "bt"); R.skin([R.art("b_slat", [(-IX+1.65, A0+k*.625, FL+.07), (-IX+1.65, A0+(k+1)*.625, FL+.07), (-IX+.75, A0+(k+1)*.625, FL+.07), (-IX+.75, A0+k*.625, FL+.07)]) for k in range(4)]); rx("b_wood", -5.0, -4.62, -4.6, -3.0, FL+.40, FL+.46, ""); [rx("b_wood", -4.98, -4.64, y-.04, y+.04, FL-.01, FL+.41, "bt") for y in (-4.4, -3.2)]
# ---------------------------------------------------------------- shoe lockers on both sides of the entrance
for s in (-1, 1):
    S = Side(R, "l" if s > 0 else "r", -2.84, 1); y0, y1 = -6.86, -5.36; a0 = -y1 if s > 0 else y0; w, h, z0 = .30, .34, FL+.12; at = S.at; S.box("b_wood", a0-.04, a0+5*w+.04, -.01, .36, FL-.01, z0+5*h+.05, "wb"); R.skin([R.art("b_shoe", [at(a0+i*w+x, .345+.02, z0+j*h+y) for x, y in ((.012, .012), (w-.012, .012), (w-.012, h-.012), (.012, h-.012))]) for i in range(5) for j in range(5)])
    [S.box("b_wood", a0+i*w-.018, a0+i*w+.018, .35, .395, z0-.02, z0+5*h+.02, "wbt") for i in range(1, 5)]; [S.box("b_wood", a0-.02, a0+5*w+.02, .35, .39, z0+j*h-.016, z0+j*h+.016, "we") for j in range(1, 5)]
    R.skin([W("b_plaster", *(((-2.84, PY+.05), (-2.84, IF)) if s < 0 else ((2.84, IF), (2.84, PY+.05))), FL, 3.06)]); rx("b_wood", *sorted((s*2.2, s*2.86)), IF-.10, IF+.06, FL-.01, 3.06, "bt")
R.skin([R.st("b_ceil", [(-2.84, IF, 3.06), (2.84, IF, 3.06), (2.84, PY+.05, 3.06), (-2.84, PY+.05, 3.06)], 5.68)]); rx("b_wood", -2.3, 2.3, IF-.10, IF+.08, 2.94, 3.14, "")
# ---------------------------------------------------------------- doors: store room at the back left, side door
rx("b_wall", -IX, -4.35, 2.95, IB, FL-.01, 2.62, "blk") if 0 else R.skin([W("b_wall", (-IX, 2.95), (-4.35, 2.95), FL, TT), W("b_wall", (-4.35, 2.95), (-4.35, IB), FL, TT), R.fl("b_glaze", [(-IX, 2.95, TT), (-4.35, 2.95, TT), (-4.35, IB, TT), (-IX, IB, TT)])]); PT = Side(R, "f", 1, -2.95); PT.box("b_wood", -6.08, -5.02, -.01, .06, FL-.01, 2.24, "wb"); R.skin([R.art("b_door", [PT.at(a, .063, z) for a, z in ((-6.0, FL), (-5.1, FL), (-5.1, 2.16), (-6.0, 2.16))])]); PT.box("b_brass", -5.24, -5.19, .06, .11, 1.12, 1.30, "w")
LW.box("b_wood", -2.10, -.86, -.01, .07, FL-.01, 2.40, "wb"); R.skin([R.art("b_door", [LW.at(a, .073, z) for a, z in ((-2.0, FL), (-.96, FL), (-.96, 2.32), (-2.0, 2.32))])])
# ---------------------------------------------------------------- lamps
def lantern(x, y, top, r, h, n=5):
    """paper lantern of Kita_Sheet with two rows of faces and a bottom; its top hangs in the wood above"""
    _, cx, cy, w, hh, _ = REG["lantern"]; rows = ((.62, 0), (1, .5), (.62, 1)); U = lambda j: (cx+1+(w-2)*j/n)/G; V = lambda t: (cy+1+(hh-2)*t)/G; a = len(B.v)
    B.grid([B.circle(r*k, top-h+h*t, n, (x, y)) for k, t in rows], lambda i, j: [(U(j), V(rows[i][1])), (U(j+1), V(rows[i][1])), (U(j+1), V(rows[i+1][1])), (U(j), V(rows[i+1][1]))])
    B.f.append(list(range(a, a+n))[::-1]); B.uv.append([(U(n/2), V(.5))]*n); B.solids[-1] = (B.solids[-1][0], len(B.f))
for s in (-1, 1):
    lantern(s*2.96, PF+.72, 3.77, .27, .74, 6); [lantern(s*x, CY-EY+.42, z, .21, .56) for x, z in ((4.75, 5.39), (6.40, 5.47))]; [lantern(s*(WX+.68), CY+y, 5.39, .21, .56) for y in (-2.36, 2.36)]
lantern(-.68, 8.15, 3.47, .17, .44); lantern(-5.02, 7.37, 3.17, .17, .44)
def globe(x, y, z, r=.11): L.grid([L.circle(r*k, z+r*a, 6, (x, y)) for k, a in ((.4, -1), (1, -.35), (1, .35), (.4, 1))], lambda i, j: [(.5, .5)]*4); n = len(L.v); L.f += [list(range(n-24, n-18))[::-1], list(range(n-6, n))]; L.uv += [[(.5, .5)]*6]*2; L.solids[-1] = (L.solids[-1][0], len(L.f))
for S, a in ((RW, -1.37), (RW, 1.57), (LW, .87)): p = S.at(a, .17, 2.43); S.box("b_brass", a-.05, a+.05, -.01, .10, 2.36, 2.53, "w"); globe(*p)
print("PARTS", {p.name: sum(len(f)-2 for f in p.f) for p in (B, R, L)}); finish(B, R, L, box=[((-1.4, -8.3, .26), (1.4, -4.4, 2.52))])
