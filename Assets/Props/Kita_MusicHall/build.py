# Kita music hall after Maaz's picture: brick and timber storehouse, corrugated roof, canopy with bulbs, open doors, real concert room. All four sides are finished.
import sys, os; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H_, "..", "_Kita")); sys.path.insert(0, H_)
from kita import *
from hall_sheet import hall_sheet
class Wood(Wood):
    def pattern(self, key, a, b):
        """a picture cell on a face without its own coordinates: one plain colour from its middle"""
        _, x, y, w, h, m = REG[key]; return [((x+w/2)/G, (y+h/2)/G)]*len(a) if m == -1 and (max(a) == min(a) or max(b) == min(b)) else super().pattern(key, a, b)
hall_sheet(); REG["ridge"] = REG["roof"]; B, R, L = Wood("Body"), Wood("Rooms"), Wood("Lamps")      # what shines (posters, sign, lit windows, lamp pools on the bricks) is in Rooms too: Body glows weakly
FL, Z0, Z1, Z2, WX, WY, CY = .24, .80, 3.85, 6.02, 10.35, 8.315, .825    # floor, top of the concrete foot, middle beam, upper beam, half size and middle of the walls
RT, SL, EX, Y0, Y1 = 10.0, .3246, 11.40, -7.80, 9.40; zr = lambda x: RT-SL*abs(x)      # roof: ridge, slope, eave, front and back edge
class C(Side):
    """a Side of a house whose middle is not the pivot"""
    def __init__(self, P, face, hx, hy, cx=0, cy=0): super().__init__(P, face, hx, hy); self.c = (cx, cy)
    def at(self, a, o, z): p = Side.at(self, a, o, z); return (p[0]+self.c[0], p[1]+self.c[1], z)
F, K, LS, RS = [C(B, f, WX, WY, 0, CY) for f in "fklr"]; Fr, Kr, Lr, Rr = [C(R, f, WX, WY, 0, CY) for f in "fklr"]; YF, YB = CY-WY, CY+WY
def bar(S, a0, z0, a1, z1, w=.22, o=.07, key="timber", b=-.01, P=None):
    """flat timber on a wall from (a0, z0) to (a1, z1): front and the two long sides"""
    l = ((a1-a0)**2+(z1-z0)**2)**.5; n = (-(z1-z0)/l*w/2, (a1-a0)/l*w/2); c = [(a0-n[0], z0-n[1]), (a1-n[0], z1-n[1]), (a1+n[0], z1+n[1]), (a0+n[0], z0+n[1])]; at = lambda i, d: S.at(c[i][0], d, c[i][1]); u = (a0+z0)*.37; u = (u, u+l, u+l, u)
    f = lambda p, v: (P or S.B).fl(key, p) if REG[key][5] in (None, -1) else (P or S.B).st(key, p, u, v); (P or S.B).skin([f([at(i, o) for i in range(4)], (0, 1)), f([at(0, b), at(1, b), at(1, o), at(0, o)], (0, .3)), f([at(3, o), at(2, o), at(2, b), at(3, b)], (.7, 1))])
def art(S, key, a0, a1, z0, z1, o=0, flip=False): return S.B.art(key, [S.at(a, o, z) for a, z in ((a0, z0), (a1, z0), (a1, z1), (a0, z1))], flip)
def poly(S, key, pts, z0, z1, o=0): m = REG[key][5]; return [Vector(S.at(a, o, z)) for a, z in pts], [(a/m, S.B.at(key, min(1, max(0, (z-z0)/(z1-z0))))) for a, z in pts]
def lathe(key, rows, at, n=6, P=B): P.grid([P.circle(r, z, n, at) for r, z in rows], lambda i, j: P.uvs(key, *F0(4)))
def bulb(x, y, z, top, r=.10, n=6):
    """glowing bulb: a point below, two rings, a point above that touches what it hangs from"""
    k = len(L.v); a = len(L.f); L.v += [Vector(p) for p in L.circle(r*.9, z-r*.42, n, (x, y))+L.circle(r*.9, z+r*.35, n, (x, y))+[(x, y, z-r), (x, y, top)]]
    for j in range(n): q = (j+1) % n; L.f += [[k+q, k+j, k+2*n], [k+j, k+q, k+n+q, k+n+j], [k+n+j, k+n+q, k+2*n+1]]; L.uv += [[(.5, .5)]*3, [(.5, .5)]*4, [(.5, .5)]*3]
    L.solids.append((a, len(L.f)))
def rod(P, key, a, b, r=.03, n=3): P.tube(key, [a, b], r, n)
# ================================================================ ground
B.block("cement", (-11.76, -10.64, 0), (11.76, 10.64, FL-.004), "bt"); sl = lambda x0, x1, y0, y1, P=B, z=FL, key="slab", v=(0, 1), u=0: P.st(key, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (u+x0, u+x1, u+x1, u+x0), v)
B.skin([sl(-11.76, 11.76, -10.64, -9.06), sl(-11.76, 11.76, -9.06, -7.48, u=1.6), sl(-11.76, 11.76, YB-.02, 10.64, u=.8), sl(-11.76, -10.3, -7.48, YB-.02), sl(10.3, 11.76, -7.48, YB-.02), sl(-10.3, 10.3, -7.48, YB-.02)])
# ================================================================ walls
DW, DH = 1.65, 3.05; PA = (5.875, 8.125); f = []; wq = lambda S, key, a0, a1, z0, z1, v=(0, 1): f.append(S.quad(key, a0, a1, z0, z1, u=a0, v=v))      # half the entrance, its height, places of the posters
for S in (F, K, LS, RS):
    h = S.half; side = S in (LS, RS); gaps = [(-h, -DW), (DW, h)] if S is F else [(-h, h)]
    for a0, a1 in gaps: n = max(1, round((a1-a0)/5)); [f.append(art(S, "cement", a0+i*(a1-a0)/n, a0+(i+1)*(a1-a0)/n, FL-.02, Z0, .04)) for i in range(n)]; f.append(B.fl("cement", [S.at(a0, .04, Z0), S.at(a1, .04, Z0), S.at(a1, 0, Z0), S.at(a0, 0, Z0)])); wq(S, "brick", a0, a1, Z0-.05, Z1)
    if S is F: wq(S, "brick", -DW, DW, DH, Z1, (.72, 1))
    f.append(poly(S, "boards", [(-h, Z1), (h, Z1), (h, zr(WX)-.2), (-h, zr(WX)-.2)], Z1, 6.6) if side else poly(S, "boards", [(-h, Z1), (h, Z1), (h, Z2), (-h, Z2)], Z1, Z2))
    if not side: f.append(poly(S, "boards", [(-h, Z2), (h, Z2), (h, zr(h)-.2), (0, RT-.2), (-h, zr(h)-.2)], Z2, RT))
B.skin(f)
for S in (F, K):                                                        # timber frame of the gable walls
    bar(S, -WX, Z2, WX, Z2, .26, .10); [bar(S, s*(WX-.13), FL+.02, s*(WX-.13), zr(WX)-.2, .28, .12) for s in (-1, 1)]; [bar(S, s*4.05, FL+.02 if S is K else .3, s*4.05, zr(4.05)-.25, .24, .09) for s in (-1, 1)]
    bar(S, -WX, Z1, WX, Z1, .24, .08) if S is K else [bar(S, *sorted((s*3.95, s*WX))[:1], Z1, sorted((s*3.95, s*WX))[1], Z1, .24, .08) for s in (-1, 1)]
    for s in (-1, 1): bar(S, s*9.95, Z1+.12, s*7.35, Z2-.10, .18, .06); bar(S, s*4.30, Z1+.12, s*6.90, Z2-.10, .18, .06)
for S in (LS, RS):
    h = S.half; q = (-2.75, 2.70); bar(S, -h, 6.36, h, 6.36, .24, .10); bar(S, -h, Z1, h, Z1, .24, .08); [bar(S, s*(h-.13), FL+.02, s*(h-.13), 6.4, .28, .12) for s in (-1, 1)]; [bar(S, a, FL+.02, a, 6.4, .24, .10) for a in q]
    for a0, a1 in ((-h+.26, q[0]-.12), (q[1]+.12, h-.26)): m = (a0+a1)/2; bar(S, a0, Z1+.12, m-.12, 6.26, .18, .06); bar(S, m+.12, 6.26, a1, Z1+.12, .18, .06)
bar(LS, -h+.3, .95, -2.9, Z1-.15, .09, .05, "iron"); bar(LS, -h+.3, Z1-.15, -2.9, .95, .09, .035, "iron"); m = (-h+.3-2.9)/2; LS.box("iron", m-.14, m+.14, -.01, .08, 2.18, 2.46, "w")
# ================================================================ roof
f = []; xs = (EX, 7.6, 3.8, 0)
for s in (-1, 1):
    for i, (x0, x1) in enumerate(zip(xs, xs[1:])): p = [(s*x0, Y0, zr(x0)), (s*x0, Y1, zr(x0)), (s*x1, Y1, zr(x1)), (s*x1, Y0, zr(x1))]; u = (0, Y1-Y0, Y1-Y0, 0); u = tuple(c+i*3.2 for c in u); f.append(B.st("roof", p, u) if s > 0 else B.st("roof", [p[1], p[0], p[3], p[2]], u))
    e = [(s*EX, Y0, zr(EX)-.20), (s*EX, Y1, zr(EX)-.20), (s*EX, Y1, zr(EX)), (s*EX, Y0, zr(EX))]; f.append(B.fl("gutter", e if s > 0 else [e[1], e[0], e[3], e[2]])); e = [(s*WX, Y0, zr(WX)-.24), (s*WX, Y1, zr(WX)-.24), (s*EX, Y1, zr(EX)-.20), (s*EX, Y0, zr(EX)-.20)]; f.append(B.st("timber", e if s > 0 else [e[1], e[0], e[3], e[2]], Y1-Y0))
    for S, y, w in ((F, Y0, YF), (K, Y1, YB)):                          # boards along the gable edges
        t = s if S is F else -s; o = abs(y-w); p = [(t*EX, zr(EX)-.42), (0, RT-.44), (0, RT-.02), (t*EX, zr(EX)-.02)]; p = p if t < 0 else [p[1], p[0], p[3], p[2]]; f.append(B.st("timber", [S.at(a, o, z) for a, z in p], 12)); a = (t*EX, zr(EX)-.42); b = (0, RT-.44); a, b = (a, b) if t < 0 else (b, a); f.append(B.st("timber", [S.at(a[0], -.02, a[1]), S.at(b[0], -.02, b[1]), S.at(b[0], o, b[1]), S.at(a[0], o, a[1])], 12))
B.skin(f); B.prism("gutter", [(-.42, zr(.42)-.03), (.42, zr(.42)-.03), (.42, zr(.42)+.03), (0, 10.08), (-.42, zr(.42)+.03)], Y0-.03, Y1+.03, "y")
for s in (-1, 1):                                                       # gutters and rain pipes
    x = s*(EX+.09); z = zr(EX)-.10; sq = lambda p: p if s > 0 else [p[1], p[0], p[3], p[2]]; g = lambda x0, z0, x1, z1: B.fl("gutter", sq([(s*x0, Y0-.02, z0), (s*x0, Y1+.02, z0), (s*x1, Y1+.02, z1), (s*x1, Y0-.02, z1)])); X0, X1 = EX-.03, EX+.17
    B.skin([g(X1-.05, z-.14, X1, z), g(X1, z, X1-.03, z-.02), g(X1-.03, z-.04, X0, z-.10), (lambda q: (q[0][::-1], q[1][::-1]))(g(X1-.05, z-.14, X0, z-.14))]+[B.fl("gutter", p if t*s < 0 else p[::-1]) for t, y in ((-1, Y0-.02), (1, Y1+.02)) for p in [[(s*X0, y, z-.14), (s*(X1-.05), y, z-.14), (s*X1, y, z), (s*X0, y, z)]]])
    for y in (YF+.34, YB-.34): B.tube("gutter", [(x, y, z-.08), (x, y, z-.34), (s*(WX+.17), y, z-.98), (s*(WX+.17), y, FL-.02)], .075, 4); [B.block("iron", (min(s*(WX+.04), s*(WX+.27)), y-.10, h_), (max(s*(WX+.04), s*(WX+.27)), y+.10, h_+.06), "l" if s > 0 else "r") for h_ in (1.4, 3.3)]
def neck(x, y, w, d, top):
    """sheet metal box that stands on the slope, its foot follows the roof"""
    c = [(x-w, y-d), (x+w, y-d), (x+w, y+d), (x-w, y+d)]; B.skin([B.fl("duct", [(*c[i], zr(c[i][0])-.04), (*c[(i+1) % 4], zr(c[(i+1) % 4][0])-.04), (*c[(i+1) % 4], top), (*c[i], top)]) for i in range(4)])
def flash(x, y, w, d): z = lambda q: zr(q)+.02; B.skin([B.fl("rustflat", [(x-w, y-d, z(x-w)), (x+w, y-d, z(x+w)), (x+w, y+d, z(x+w)), (x-w, y+d, z(x-w))])])
for x, y in ((-5.1, -3.2), (-5.1, 4.9), (5.3, 4.9)):                    # vents with round hoods
    neck(x, y, .52, .52, 9.22); flash(x, y, .72, .72); a = [(x+.88*cos(pi*i/7), 9.16+.80*sin(pi*i/7)) for i in range(8)]
    B.skin([B.fl("duct" if 1 < i < 5 else "ductd", [(p[0], y-.72, p[1]), (p[0], y+.72, p[1]), (q[0], y+.72, q[1]), (q[0], y-.72, q[1])]) for i, (p, q) in enumerate(zip(a, a[1:]))]+[B.fl("ductd", [(p[0], y+t*.72, p[1]) for p in (a if t < 0 else a[::-1])]) for t in (-1, 1)]+[B.fl("dark", [(x-.88, y+.72, 9.16), (x+.88, y+.72, 9.16), (x+.88, y-.72, 9.16), (x-.88, y-.72, 9.16)])])
x, y = 5.3, -3.2; neck(x, y, .55, .55, 8.75); flash(x, y, .74, .74); B.block("duct", (x-.62, y-.62, 8.72), (x+.62, y+.62, 9.85), "f"); V = C(B, "f", 1, .62, x, y); B.skin([art(V, "louver", -.62, .62, 8.72, 9.85)]); V = C(B, "r", .62, 1, x, y); B.skin([art(V, "louver", -.5, .5, 8.86, 9.72, .008)])
B.tube("duct", [(10.30, 4.85, 3.25), (10.66, 4.85, 3.25), (10.66, 4.85, 7.55)], .13, 6); lathe("ductd", [(.13, 7.50), (.24, 7.56), (.03, 7.78)], (10.66, 4.85)); flash(10.66, 4.85, .3, .3); B.block("ductd", (8.6, 6.6, 7.0), (9.1, 7.1, 7.62), "b"); B.tube("duct", [(8.85, 6.85, 7.5), (8.85, 6.85, 8.1), (8.85, 7.25, 8.1)], .09, 5)
# ================================================================ canopy with bulbs
CX, CF = 4.75, -10.42; cz = lambda y: 4.92+(y-YF)/(CF-YF)*(4.34-4.92); f = [B.st("rust", [(-CX, CF, cz(CF)), (CX, CF, cz(CF)), (CX, YF, cz(YF)), (-CX, YF, cz(YF))], 2*CX), B.st("timber", [(-CX, CF, 4.02), (CX, CF, 4.02), (CX, CF, cz(CF)), (-CX, CF, cz(CF))], 2*CX), B.st("panel", [(-CX, YF, 4.20), (CX, YF, 4.20), (CX, CF+.06, 4.10), (-CX, CF+.06, 4.10)], 2*CX), B.st("timber", [(CX, CF+.08, 4.02), (-CX, CF+.08, 4.02), (-CX, CF+.08, 4.12), (CX, CF+.08, 4.12)], 2*CX), B.fl("frame", [(-CX, CF+.08, 4.02), (CX, CF+.08, 4.02), (CX, CF, 4.02), (-CX, CF, 4.02)])]
for s in (-1, 1): p = [(s*CX, CF, 4.02), (s*CX, YF, 4.02), (s*CX, YF, cz(YF)), (s*CX, CF, cz(CF))]; f.append(B.st("timber", p if s > 0 else [p[1], p[0], p[3], p[2]], 3))
B.skin(f)
for i in range(1, 9): x = -CX+i*2*CX/9; B.skin([B.fl("rustflat", [(x-.03, CF-.01, cz(CF)), (x+.0, CF-.01, cz(CF)+.05), (x, YF, cz(YF)+.05), (x-.03, YF, cz(YF))][::-1]), B.fl("rustflat", [(x+.03, CF-.01, cz(CF)), (x, CF-.01, cz(CF)+.05), (x, YF, cz(YF)+.05), (x+.03, YF, cz(YF))])])
for s in (-1, 1): x = s*4.05; B.beam("timber", (x, YF-.02, 2.95), (x, -9.35, 4.12), .16, .18); rod(B, "iron", (s*4.45, YF-.05, Z2-.02), (s*4.45, CF+.05, 4.02), .03); B.block("iron", (s*4.45-.09, YF-.12, Z2-.12), (s*4.45+.09, YF, Z2+.12), "k")
B.block("iron", (-4.72, CF+.01, 3.99), (4.72, CF+.075, 4.05), "")
for i in range(11): bulb(-4.6+i*.92, CF+.04, 3.89, 3.995, .11)
# ================================================================ entrance: frame, open steel doors
for s in (-1, 1): B.block("iron", (*sorted((s*DW, s*(DW+.12)))[:1], YF-.06, FL-.01), (sorted((s*DW, s*(DW+.12)))[1], YF+.26, DH+.12), "b")
B.block("iron", (-DW, YF-.06, DH), (DW, YF+.26, DH+.12), "lr"); [B.block("dark", (s*4.05-.125, YF-.03, 3.75), (s*4.05+.125, YF+.28, 3.92), "") for s in (-1, 1)]; B.block("frame", (-DW-.45, YF-.16, DH+.12), (DW+.45, YF+.01, DH+.26), "k")
for s in (-1, 1):                                                       # leaves pushed open towards the poster walls
    w, t = 1.60, .035; d = Vector((s*cos(radians(28)), -sin(radians(28)), 0)); n = Vector((-s*d.y*-1, 0, 0)); n = Vector((d.y, -d.x, 0)); n = n if n.y < 0 else -n; h0 = Vector((s*(DW+.10), YF-.08, 0)); P = lambda a, o, z: h0+d*a+n*o+Vector((0, 0, z)); z0, z1 = FL+.03, DH-.02
    q = [P(a, t, z) for a, z in (((0, z0), (w, z0), (w, z1), (0, z1)) if s > 0 else ((w, z0), (0, z0), (0, z1), (w, z1)))]; r = [P(a, -t, z) for a, z in (((w, z0), (0, z0), (0, z1), (w, z1)) if s > 0 else ((0, z0), (w, z0), (w, z1), (0, z1)))]; e = [P(w, -t, z0), P(w, -t, z1), P(w, t, z1), P(w, t, z0)]; tp = [P(0, t, z1), P(w, t, z1), P(w, -t, z1), P(0, -t, z1)]
    B.skin([B.art("door", q, s < 0), B.art("door", r), B.fl("iron", e if s < 0 else e[::-1]), B.fl("iron", tp if s > 0 else tp[::-1])]); B.beam("chrome", P(.12, .11, 1.32), P(w-.12, .11, 1.32), .06, .09); [B.beam("iron", P(a, .02, 1.32), P(a, .15, 1.32), .10, .15) for a in (.16, w-.16)]
# ================================================================ posters, sign, lamps on the walls
def lamp(S, a, z, P=B):
    """bent arm with a tin shade, a bulb and a pool of light on the bricks"""
    rod(B, "iron", S.at(a, -.01, Z1-.05), S.at(a, .43, z+.32), .026); rod(B, "iron", S.at(a, .42, z+.35), S.at(a, .42, z+.06), .026); p = S.at(a, .42, 0)[:2]; lathe("iron", [(.21, z-.06), (.16, z+.05), (.008, z+.14)], p); bulb(*p, z-.05, z+.138, .11, 5)
def pool(S, a): R.skin([R.art("brick_lamp", [S.at(a+x, .012, z) for x, z in ((-1.125, Z0), (1.125, Z0), (1.125, Z1-.02), (-1.125, Z1-.02))])])
for a in (*PA, *(-c for c in PA)):
    pool(Fr, a); lamp(F, a, 3.28); w, z0, z1 = .66, 1.22, 2.98; F.box("frame", a-w-.09, a+w+.09, -.01, .07, z0-.09, z1+.09, "wf"); R.skin([art(Fr, "poster", a-w-.086, a+w+.086, z0-.086, z1+.086, .05)])
    c = [(a-w-.09, z0-.09), (a+w+.09, z0-.09), (a+w+.09, z1+.09), (a-w-.09, z1+.09)]; d = [(a-w, z0), (a+w, z0), (a+w, z1), (a-w, z1)]; B.skin([B.fl("frame", [F.at(c[i][0], .07, c[i][1]), F.at(c[(i+1) % 4][0], .07, c[(i+1) % 4][1]), F.at(d[(i+1) % 4][0], .055, d[(i+1) % 4][1]), F.at(d[i][0], .055, d[i][1])]) for i in range(4)])
F.box("frame", -2.02, 2.02, -.01, .13, 7.0, 8.02, "w"); rod(B, "iron", F.at(1.5, .05, Z2), F.at(1.5, .05, 7.05), .03, 4); R.skin([art(Fr, "sign", -1.92, 1.92, 7.10, 7.92, .137)])
for S, Sr, A in ((LS, Lr, (-5.625, -.875, 5.375)), (RS, Rr, (-5.375, .875)), (K, Kr, (-2.625, 2.625, -8.125, 8.125))):
    for a in A:
        pool(Sr, a); lamp(S, a, 3.28)
        if a in (-.875, 2.625): Sr.box("timber", a-.4, a-.3, -.005, .05, Z1-.08, Z1+.03, "")      # hidden in the beam: ties the pool to the rest
# ================================================================ things in front of the house
for x in (-5.05, 5.05):
    y = -8.35; _, cx, cy, w, h, _ = REG["barrel"]; n = 9; U = lambda j: (cx+1+(w-2)*(j/n))/G; V = lambda t: (cy+1+(h-2)*t)/G; rows = ((.36, 0), (.40, .5), (.36, 1)); B.grid([B.circle(r, FL-.01+1.10*t, n, (x, y)) for r, t in rows], lambda i, j: [(U(j), V(rows[i][1])), (U(j+1), V(rows[i][1])), (U(j+1), V(rows[i+1][1])), (U(j), V(rows[i+1][1]))]); B.skin([B.fl("moss", B.circle(.36, FL+1.05, n, (x, y)))])
for x in (-8.5, -4.3, 4.3, 8.5): B.grid([B.circle(r, z, 6, (x, -10.30)) for r, z in ((.095, FL-.01), (.095, 1.24), (.05, 1.30))], lambda i, j: B.uvs("post", *F0(4))); B.skin([B.fl("post", B.circle(.05, 1.30, 6, (x, -10.30)))])
def ac(S, a, z, d=.52, o=.10, w=1.28, h=.98, feet=True):
    """outdoor unit with a round fan, on feet or on wall brackets"""
    S.box("unit", a-w/2, a+w/2, o, o+d, z, z+h, "w"+S.face); B.skin([art(S, "fan", a-w/2, a+w/2, z, z+h, o+d)]); [S.box("iron", a+s*.42-.05, a+s*.42+.05, o+.04 if feet else -.01, o+d-.03, z-.12 if feet else z-.07, z+.01, "wt") for s in (-1, 1)]
def hood(S, a, z, w=.62, h=.62): p = [(-.01, z+h), (.34, z+h*.75), (.42, z+h*.3), (.42, z)]; B.skin([B.fl("duct", [S.at(a-w/2, o1, y1), S.at(a+w/2, o1, y1), S.at(a+w/2, o0, y0), S.at(a-w/2, o0, y0)]) for (o0, y0), (o1, y1) in zip(p, p[1:])]+[B.fl("ductd", [S.at(a+t*w/2, o_, y_) for o_, y_ in (p+[(-.01, z)])[::t]]) for t in (-1, 1)])
def pipe(S, key, pts, r=.05, n=4): B.tube(key, [S.at(*p) for p in pts], r, n)
# ---- back
F0d = 1.62; bk = K
K.box("iron", -F0d-.09, F0d+.09, -.01, .05, FL-.01, 3.14, "wb"); B.skin([art(K, "door", a, a+F0d-.01, FL+.02, 3.05, .056, i) for i, a in enumerate((-F0d, .01))]); K.box("frame", -F0d-.35, F0d+.35, -.01, .22, 3.14, 3.36, "w"); [K.box("chrome", s*.16-.03, s*.16+.03, .05, .13, 1.35, 1.72, "w") for s in (-1, 1)]
bar(K, 0, 7.10, 0, 8.45, 1.36, .06, "frame"); B.skin([art(K, "louver", -.60, .60, 7.18, 8.37, .066)])
for s in (-1, 1): a = s*7.12; bar(K, a, 4.32, a, 5.22, 2.02, .075, "frame"); R.skin([art(Kr, "window", a-.93, a+.93, 4.40, 5.14, .083)])
K_ = Vector((1, 0, 1)).normalized(); du = [K.at(5.15, o, z) for o, z in ((-.05, 6.62), (.45, 6.62), (.62, 6.45), (.62, 3.55), (.45, 3.38), (-.05, 3.38))]; Plant.pipe(B, "roof", du, .50, 4, side=K_); k = 20; B.uv[-k:] = [B.uvs("duct" if i % 4 != 2 else "ductd", *F0(4)) for i in range(k)]
for z in (4.3, 5.1, 5.9): c = K.at(5.15, .62, z); B.block("ductd", (c[0]-.38, c[1]-.38, z-.03), (c[0]+.38, c[1]+.38, z+.03), "f")
ac(K, -7.3, FL+.12); ac(K, 5.9, FL+.12); ac(K, 6.75, 2.35, o=.12, feet=False); hood(K, -6.75, 2.75)
pipe(K, "wire", [(-9.55, .06, 3.3), (-9.55, .06, .9), (-9.3, .06, .5), (-7.8, .2, .5)]); pipe(K, "wire", [(3.9, .16, 3.62), (-5.55, .16, 3.62), (-5.55, .16, .75), (-6.8, .3, .6)], .06); pipe(K, "wire", [(-1.6, .06, 6.7), (-1.6, .06, 5.05), (-3.72, .15, 5.05), (-3.72, .15, 3.6)], .06); pipe(K, "wire", [(1.95, .06, 5.1), (1.95, .06, 3.6)], .035, 3)
K.box("ductd", 1.45, 2.1, -.01, .24, 5.0, 5.36, "w"); K.box("redbox", 2.18, 2.58, -.01, .16, 1.55, 2.02, "w"); B.tube("duct", [K.at(a, o, z) for a, o, z in ((8.55, -.05, 3.05), (8.55, .24, 3.05), (9.35, .24, 2.75), (9.35, .24, .72), (8.25, .24, .62))], .17, 5); K.box("ductd", 7.75, 8.35, .02, .46, FL-.01, 1.0, "wb"); K.box("ductd", 9.98, 10.32, .11, .40, FL-.01, 1.35, "wb")
# ---- left: side door, unit, conduits
a = 5.375; LS.box("iron", a-.80, a+.80, -.01, .05, FL-.01, 2.80, "wb"); B.skin([art(LS, "door", a-.71, a+.71, FL+.02, 2.71, .056)]); LS.box("chrome", a+.46, a+.62, .05, .13, 1.42, 1.50, "w"); LS.box("frame", a-.42, a+.42, -.01, .10, 2.92, 3.14, "w"); R.skin([art(Lr, "exit", a-.36, a+.36, 2.96, 3.10, .104)])
ac(LS, 1.75, 2.30, o=.12, feet=False); pipe(LS, "wire", [(2.35, .3, 2.75), (3.0, .16, 3.55), (7.9, .16, 3.55)], .035, 3); pipe(LS, "wire", [(3.45, .06, FL), (3.45, .06, 3.35), (3.75, .06, 3.42), (4.3, .06, 3.42)], .035, 3); LS.box("ductd", 3.25, 3.65, -.01, .16, 1.65, 2.10, "w")
# ---- right: meters, louver, hood, two units
for i, a in enumerate((-6.62, -5.82, -5.05, -4.28)): z = 1.62 if i else 1.45; RS.box("ductd", a-.27, a+.27, -.01, .16, z, z+.80, "wr"); B.skin([art(RS, "meter", a-.27, a+.27, z, z+.80, .16)])
pipe(RS, "wire", [(-5.82, .06, 2.4), (-5.82, .06, 6.3)], .032, 3); pipe(RS, "wire", [(-5.05, .06, 2.4), (-5.05, .06, 3.8)], .032, 3); pipe(RS, "wire", [(-4.28, .06, 2.4), (-4.28, .06, 3.3), (-4.5, .06, 3.5), (-5.05, .06, 3.5)], .032, 3); [pipe(RS, "wire", [(a, .06, FL), (a, .06, 1.5)], .032, 3) for a in (-6.70, -6.54)]
bar(RS, -1.35, 2.95, -1.35, 3.52, .98, .05, "frame"); B.skin([art(RS, "louver", -1.77, -.93, 3.0, 3.47, .056)]); hood(RS, 5.95, 2.75); ac(RS, 4.45, FL+.12); ac(RS, 6.25, FL+.12); pipe(RS, "wire", [(7.35, .06, 3.4), (7.35, .06, .8), (6.75, .3, .7)], .045, 4)
# ================================================================ THE ROOM
IX, IF, IB = 10.10, -7.26, 8.90; rx = lambda c, x0, x1, y0, y1, z0, z1, skip="b", P=R: P.block(c, (x0, y0, z0), (x1, y1, z1), skip)
RW, LW, BW, FW = Side(R, "l", -IX, 1), Side(R, "r", -IX, 1), Side(R, "f", 1, -IB), Side(R, "k", 1, IF)      # inner walls; a: right wall = -y, left wall = y, back = x, front = -x
ST, SY = FL+.84, 4.60; rail = lambda x: zr(x)-.24                       # stage: top, front edge; underside of the roof
f = []; ys = np.linspace(IF, 1.0, 5); z = FL+.008
for i, (a, b) in enumerate(zip(ys, ys[1:])): f.append(sl(-IX, IX, a, b, R, z, u=i*1.7))
f += [sl(-IX, IX, 1.0, SY, R, z, "slab_glow"), sl(-DW, DW, YF-.05, IF, R, z)]
def wall(S, a0, a1, foot=True):
    if foot: f.append(S.quad("slab", a0, a1, FL, Z0, o=.05, u=a0, v=(.1, .5))); f.append(R.fl("cement", [S.at(a0, .05, Z0), S.at(a1, .05, Z0), S.at(a1, 0, Z0), S.at(a0, 0, Z0)]))
    f.append(S.quad("brick", a0, a1, Z0-.05, Z1, u=a0))
e = lambda S, y0, y1: (-y1, -y0) if S is RW else (y0, y1)
for S in (RW, LW): wall(S, *e(S, IF, IB)); f.append(S.quad("brick", *e(S, IF, IB), Z1, rail(IX), u=.5))
for a0, a1 in ((-IX, -DW), (DW, IX)): wall(FW, a0, a1)
f.append(FW.quad("brick", -DW, DW, DH, Z1, u=-DW, v=(.72, 1)))
for S, z0 in ((FW, Z1), (BW, ST)): f.append(poly(S, "boards", [(-IX, z0), (IX, z0), (IX, rail(IX)), (0, rail(0)), (-IX, rail(IX))], z0, RT))
for s in (-1, 1): p = [(s*IX, IF, rail(IX)), (s*IX, IB, rail(IX)), (0, IB, rail(0)), (0, IF, rail(0))]; f.append(R.st("panel", p[::-1] if s > 0 else p, (0, IB-IF, IB-IF, 0) if s < 0 else (0, IB-IF, IB-IF, 0), (0, 0, 1, 1)))
R.skin(f); R.skin([BW.B.art("curtain", [BW.at(a, .10, z) for a, z in ((0, ST), (9.9, ST), (9.9, 5.80), (0, 5.80))]), BW.B.art("curtain", [BW.at(a, .10, z) for a, z in ((-9.9, ST), (0, ST), (0, 5.80), (-9.9, 5.80))], True)]); BW.box("iron", -10.0, 10.0, -.01, .14, 5.78, 5.88, "we")
TY = (-4.75, -1.93, 3.525)                                              # roof trusses over the wall posts
for S in (RW, LW):
    bar(S, e(S, IF, IB)[0], Z1, e(S, IF, IB)[1], Z1, .24, .09)
    for y in (IF+.14, *TY[1:], IB-.14): a = e(S, y, y)[0]; bar(S, a, FL, a, rail(IX)+.02, .26, .12)
    for y0, y1 in ((IF+.3, TY[1]-.15), (TY[1]+.15, TY[2]-.15), (TY[2]+.15, IB-.3)): m = (y0+y1)/2; lo, hi = Z1+.12, 6.35; [bar(S, e(S, y, y)[0], lo, e(S, q, q)[0], hi, .16, .07) for y, q in ((y0, m-.12), (y1, m+.12))]
bar(FW, -IX, Z2+.1, IX, Z2+.1, .24, .08); bar(FW, -IX, Z1, IX, Z1, .24, .08); [bar(FW, s*4.05, FL, s*4.05, rail(4.05), .24, .08) for s in (-1, 1)]; bar(FW, -DW-.4, DH+.14, DW+.4, DH+.14, .24, .07)
tb = lambda a, b, w=.20, h=.24, skip="": R.beam("timber", a, b, w, h, skip)
for y in TY:                                                            # king post trusses
    T = 6.12; tb((-IX, y, T), (IX, y, T), .24, .30); rx("timber", -.13, .13, y-.13, y+.13, T+.1, rail(0), "bt")
    for s in (-1, 1): tb((s*IX, y, rail(IX)-.10), (0, y, rail(0)-.10), .18, .22, "t"); tb((s*.10, y, T+.2), (s*4.1, y, rail(4.1)-.15), .15, .17); rx("timber", s*4.55-.09, s*4.55+.09, y-.09, y+.09, T+.1, rail(4.55), "bt"); tb((s*4.65, y, T+.18), (s*7.3, y, rail(7.3)-.12), .13, .15)
for x in (0, 3.4, 6.8): [tb((s*x, IF, rail(x)-.03), (s*x, IB, rail(x)-.03), .16, .20, "t") for s in ((1,) if not x else (-1, 1))]
# ---------------------------------------------------------------- stage; its solid core is in Body
rx("cement", -IX, IX, SY+.02, IB, FL-.02, ST-.01, "blrk", B); R.skin([R.st("panel", [(-IX, SY, FL), (IX, SY, FL), (IX, SY, ST-.10), (-IX, SY, ST-.10)], 2*IX)]+[R.st("stage", [(-IX, a, ST), (IX, a, ST), (IX, b, ST), (-IX, b, ST)], (a, a+2*IX, a+2*IX, a)) for a, b in ((SY-.06, 6.05), (6.05, 7.5), (7.5, IB))]); rx("seat", -IX, IX, SY-.06, SY+.02, ST-.12, ST-.002, "lrkt")
for i in range(3): z = FL+.21*(3-i); y0 = SY-.32*(i+1); B.block("cement", (-7.95, y0+.01, FL-.01), (-6.55, SY+.02, z-.01), "bk"); R.skin([R.st("panel", [(-7.96, y0, z-.21), (-6.54, y0, z-.21), (-6.54, y0, z), (-7.96, y0, z)], 1.4), R.st("stage", [(-7.96, y0, z), (-6.54, y0, z), (-6.54, y0+.32, z), (-7.96, y0+.32, z)], 1.4, (0, .22))]+[R.st("panel", p if s > 0 else p[::-1], .32) for x, s in ((-7.96, -1), (-6.54, 1)) for p in [[(x, y0, FL), (x, y0+.32, FL), (x, y0+.32, z), (x, y0, z)]]])
def disc(P, key, c, d, r, n, flip=1):
    """flat round face looking along d"""
    d = Vector(d).normalized(); u = Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((0, 1, 0)); s = u.cross(d).normalized(); t = d.cross(s); _, x, y, w, h, m = REG[key]; A = [(cos(2*pi*(i+.5)/n), sin(2*pi*(i+.5)/n)) for i in range(n)]
    return [Vector(c)+r*(a*s+b*t) for a, b in A], ([((x+w*(.5+.43*a))/G, (y+h*(.5+.43*b))/G) for a, b in A] if m == -1 else P.uvs(key, *F0(n)))
def drum(key, head, c, d, r, l, n=8, back=None):
    """drum shell from c along d, a head at the far end"""
    d = Vector(d).normalized(); c = Vector(c); a = disc(R, head, c+d*l, d, r, n); lo = [p-d*l for p in a[0]]; k = range(n); R.skin([(R.fl(key, [lo[i], lo[(i+1) % n], a[0][(i+1) % n], a[0][i]])) for i in k]+[a]+([(R.fl(back, lo[::-1]))] if back else []))
DX, DY = 0, 6.75; R.skin([R.art("rug", [(DX-1.5, DY-1.05, ST+.012), (DX+1.5, DY-1.05, ST+.012), (DX+1.5, DY+1.15, ST+.012), (DX-1.5, DY+1.15, ST+.012)])])
drum("drumred", "drum", (DX, DY+.10, ST+.42), (0, -1, 0), .42, .62, 14); st = lambda x, y, z0, z1, r=.02: rod(R, "chrome", (x, y, z0), (x, y, z1), r)
for x in (-.27, .27): drum("drumred", "white", (DX+x, DY-.10, ST+.84), (x*.2, .35, 1), .21, .24, 8, "drumred"); rod(R, "chrome", (DX+x, DY-.05, ST+.90), (DX+x*.2, DY-.12, ST+.70), .025)
drum("drumred", "white", (DX+.82, DY+.42, ST+.14), (0, 0, 1), .28, .46, 9); [rod(R, "chrome", (DX+.82+a*.27, DY+.42+b*.27, ST), (DX+.82+a*.27, DY+.42+b*.27, ST+.5), .018) for a, b in ((-.8, -.6), (.8, -.6), (0, 1))]; drum("chrome", "white", (DX-.72, DY+.42, ST+.55), (0, 0, 1), .23, .17, 9, "drumred"); st(DX-.72, DY+.42, ST, ST+.57)
for x, y, z, r in ((-1.18, .30, .92, .22), (-.80, -.28, 1.42, .30), (.86, -.28, 1.42, .30), (1.32, .22, 1.22, .32)): lathe("cymbal", [(.02, ST+z-.02), (r, ST+z), (.03, ST+z+.06)], (DX+x, DY+y), 8, R); st(DX+x, DY+y, ST, ST+z); [rod(R, "chrome", (DX+x, DY+y, ST+.26), (DX+x+.24*cos(a), DY+y+.24*sin(a), ST), .016) for a in (0, 2.1, 4.2)]
lathe("black", [(.17, ST+.46), (.175, ST+.545)], (DX, DY+.75), 7, R); R.skin([disc(R, "black", (DX, DY+.75, ST+.54), (0, 0, 1), .18, 7)]); st(DX, DY+.75, ST, ST+.55, .03)
def cab(key, x, y, w, d, z0, z1, turn=0, sk="bf", side="black"):
    """box with a picture on its front"""
    c, s_ = cos(radians(turn)), sin(radians(turn)); P = lambda a, b, z: (x+a*c-b*s_, y+a*s_+b*c, z); h = w/2; q = [(-h, 0), (h, 0), (h, d), (-h, d)]; o = [R.art(key, [P(*q[0], z0), P(*q[1], z0), P(*q[1], z1), P(*q[0], z1)])]+[R.fl(side, [P(*q[i], z0), P(*q[(i+1) % 4], z0), P(*q[(i+1) % 4], z1), P(*q[i], z1)]) for i in (1, 2, 3)]+[R.fl("felt", [P(*k, z1) for k in q])]; R.skin(o+([R.fl(side, [P(*k, z0) for k in q[::-1]])] if "u" in sk else []))
for s in (-1, 1):
    cab("speaker", s*4.15, 6.10, .92, .80, ST-.005, ST+1.86, -s*6); cab("speaker", s*5.16, 6.02, .92, .80, ST-.005, ST+1.86, -s*12); cab("amp", s*2.55, 6.80, .98, .55, ST-.005, ST+1.38, -s*8)
    x = s*1.75; y = 5.05; p = [(y, ST-.005), (y+.55, ST-.005), (y+.42, ST+.42), (y+.08, ST+.30)]; R.skin([R.fl("black", [(x-.42, a, z) for a, z in p][::-1]), R.fl("black", [(x+.42, a, z) for a, z in p]), R.fl("black", [(x-.42, *p[0]), (x+.42, *p[0]), (x+.42, *p[3]), (x-.42, *p[3])]), R.fl("felt", [(x-.42, *p[3]), (x+.42, *p[3]), (x+.42, *p[2]), (x-.42, *p[2])]), R.art("array", [(x+.42, *p[1]), (x-.42, *p[1]), (x-.42, *p[2]), (x+.42, *p[2])])])      # stage monitors
    for i in range(3): cab("array", s*6.35, 5.15+i*.05, 1.04, .72, 4.62-i*.42, 5.05-i*.42, -s*8, "u")
    rod(R, "iron", (s*6.35, 5.59, 4.98), (s*6.35, 5.59, 5.36), .05)
st(0, 5.15, ST, ST+1.45); lathe("black", [(.17, ST), (.16, ST+.03), (.02, ST+.05)], (0, 5.15), 7, R); rod(R, "black", (0, 5.15, ST+1.40), (0, 4.94, ST+1.52), .035, 4)      # microphone
rod(R, "chrome", (-3.15, 6.3, ST), (-3.05, 6.55, ST+.62), .02); R.prism("drumred", [(-3.42, ST+.12), (-3.02, ST+.10), (-3.05, ST+.38), (-3.14, ST+.50), (-3.10, ST+.62), (-3.34, ST+.62), (-3.30, ST+.50), (-3.40, ST+.38)], 6.26, 6.33, "y"); rx("leg", -3.25, -3.19, 6.25, 6.29, ST+.55, ST+1.22, "")      # guitar on its stand
# ---------------------------------------------------------------- light truss, towers, spotlights
def lattice(a, b, w, h, n, u=(0, 0, 1)):
    """aluminium truss: four tubes, zigzag on the front and the back"""
    a, b, u = Vector(a), Vector(b), Vector(u); d = b-a; o = Vector((0, 1, 0)); P = lambda t, i, j: a+d*t+u*h/2*i+o*w/2*j; [rod(R, "truss", P(0, i, j), P(1, i, j), .032) for i in (-1, 1) for j in (-1, 1)]
    for j in ((-1, 1) if n > 8 else (-1,)):
        for k in range(n): p, q = P(k/n, -1 if k % 2 else 1, j), P((k+1)/n, 1 if k % 2 else -1, j); p, q = p-(q-p).normalized()*.035, q+(q-p).normalized()*.035; e_ = (q-p).normalized().cross(o)*.018; c = [p-e_, q-e_, q+e_, p+e_]; R.skin([R.fl("truss", c), R.fl("truss", c[::-1])])
TZ, TYY = 5.50, 5.42; lattice((-6.9, TYY, TZ), (6.9, TYY, TZ), .34, .36, 22); [rx('truss', s*6.9-.025, s*6.9+.025, TYY-.21, TYY+.21, TZ-.22, TZ+.22, '') for s in (-1, 1)]; [rx('truss', s*x-.05, s*x+.05, TYY-.20, TYY+.20, TZ+.17, TZ+.22, '') for s in (-1, 1) for x in (3.4, 6.8)]
for s in (-1, 1): lattice((s*4.65, 7.25, ST), (s*4.65, 7.25, 5.35), .26, .28, 8, (1, 0, 0)); rod(R, "truss", (s*4.65, 7.3, 5.33), (s*4.65, TYY+.1, 5.36), .04); [rod(R, "iron", (s*x, TYY, TZ+.16), (s*x, TYY, rail(x)-.05), .022) for x in (3.4, 6.8)]
for x, k in ((-4.7, 0), (-3.4, 0), (-2.2, 2), (-1.05, 1), (0, 0), (1.05, 1), (2.2, 2), (3.4, 0), (4.7, 0)):
    c = Vector((x, TYY-.17, TZ-.44)); d = Vector((-x*.16, .55, -1)).normalized(); s_ = d.orthogonal().normalized(); t = d.cross(s_); rg = lambda r, q: [c+d*q+r*(cos(2*pi*j/7)*s_+sin(2*pi*j/7)*t) for j in range(7)]; R.grid([rg(.008, -.20), rg(.13, -.10), rg(.15, .26)], lambda i, j: R.uvs("black", *F0(4))); rod(R, "iron", (x, TYY-.17, TZ-.17), c-d*.05, .03)
    p = rg(.146, .24); (L if not k else R).skin([(p, [(.5, .5)]*7) if not k else R.fl(("spot_red", "spot_green")[k-1], p)])
# ---------------------------------------------------------------- mixing place at the left front
X, Y = -7.3, -.9; rx("panel", X-1.0, X+1.0, Y-.03, Y+.03, FL, FL+.86, "bt"); [rx("leg", X+s*.97-.04, X+s*.97+.04, Y-.45, Y+.42, FL, FL+.80, "bt") for s in (-1, 1)]; rx("leg", X-1.05, X+1.05, Y-.50, Y+.46, FL+.78, FL+.86, "")
p = [(X-.92, Y-.40, FL+.93), (X+.92, Y-.40, FL+.93), (X+.92, Y+.36, FL+1.14), (X-.92, Y+.36, FL+1.14)]; g = [(c[0], c[1], FL+.85) for c in p]; R.skin([R.art("desk", p)]+[R.fl("black", [g[i], g[(i+1) % 4], p[(i+1) % 4], p[i]]) for i in range(4)])
def flight(x, y, w, d, h, turn=0, top="felt"): cab("case", x, y, w, d, FL+.10, FL+h, turn, "u", "felt"); [rx("black", x+a-.06, x+a+.06, y+b-.06, y+b+.06, FL, FL+.12, "bt") for a in (-w/2+.12, w/2-.12) for b in (.12, d-.12)]
flight(-5.35, -1.35, 1.15, 1.7, 1.02); R.skin([R.art("desk", [(-5.82, -1.2, FL+1.026), (-4.88, -1.2, FL+1.026), (-4.88, .15, FL+1.026), (-5.82, .15, FL+1.026)]), R.st("panel", [(-4.768, -1.38, FL+.12), (-4.768, .38, FL+.12), (-4.768, .38, FL+1.06), (-4.768, -1.38, FL+1.06)], 1.76), R.st("panel", [(-4.768, .38, FL+.12), (-5.93, .38, FL+.12), (-5.93, .38, FL+1.06), (-4.768, .38, FL+1.06)], 1.2)]); flight(-9.2, 2.9, 1.2, .8, .85)
cx, cy = -7.35, -2.0; rx("leather", cx-.26, cx+.26, cy-.24, cy+.26, FL+.46, FL+.54, ""); rx("leather", cx-.25, cx+.25, cy-.27, cy-.20, FL+.68, FL+1.12, ""); [rod(R, "iron", (cx+a, cy+b, FL), (cx+a, cy+b*.98, FL+(1.0 if b < 0 else .5)), .022) for a in (-.23, .23) for b in (-.235, .23)]
# ---------------------------------------------------------------- bar on the right
BX, B0, B1, BH = 6.55, -3.4, 3.2, FL+1.12                               # counter: left edge, front and back end, height
def counter(x0, x1, y0, y1, sides): 
    for k in sides: a, b = {"l": ((x0, y1), (x0, y0)), "r": ((x1, y0), (x1, y1)), "f": ((x0, y0), (x1, y0)), "k": ((x1, y1), (x0, y1))}[k]; R.skin([R.st("panel", [(*a, FL), (*b, FL), (*b, BH-.07), (*a, BH-.07)], (Vector(b)-Vector(a)).length)])
counter(BX, BX+.78, B0, B1, "lrfk"); rx("bartop", BX-.14, BX+.88, B0-.12, B1+.12, BH-.08, BH, ""); rx("leg", BX-.05, BX+.80, B0-.04, B1+.04, FL, FL+.14, "bt"); rod(R, "cymbal", (BX-.17, B0+.1, FL+.24), (BX-.17, B1-.1, FL+.24), .028, 4); [rx("cymbal", BX-.18, BX+.02, y-.02, y+.02, FL+.21, FL+.26, "r") for y in (B0+.4, -.1, B1-.4)]
B.block("cement", (BX+.02, B0+.02, FL-.01), (BX+.76, B1-.02, BH-.09), "b")
for y in (-2.75, -1.55, -.35, .85, 2.05):                               # stools
    x = 5.92; lathe("seat", [(.19, FL+.74), (.20, FL+.80)], (x, y), 8, R); R.skin([disc(R, "seat", (x, y, FL+.80), (0, 0, 1), .20, 8)]); q = [(x+a*.20, y+b*.20, x+a*.12, y+b*.12) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; [rod(R, "leg", (a, b, FL), (c, d, FL+.76), .028) for a, b, c, d in q]; [rod(R, "leg", (q[i][0]*.85+x*.15, q[i][1]*.85+y*.15, FL+.28), (q[(i+1) % 4][0]*.85+x*.15, q[(i+1) % 4][1]*.85+y*.15, FL+.28), .02) for i in range(4)]
WXB = IX-.62; y0, y1 = -3.0, 3.1; R.skin([R.art("cupboard", [(WXB, y1-i*(y1-y0)/2, FL), (WXB, y1-(i+1)*(y1-y0)/2, FL), (WXB, y1-(i+1)*(y1-y0)/2, FL+.92), (WXB, y1-i*(y1-y0)/2, FL+.92)]) for i in range(2)]+[R.st("panel", [(WXB, y0, FL), (IX, y0, FL), (IX, y0, FL+.92), (WXB, y0, FL+.92)], .6)]); rx("bartop", WXB-.05, IX, y0-.05, y1+.05, FL+.90, FL+.97, "r"); B.block("cement", (WXB+.02, y0+.02, FL-.01), (IX, y1-.02, FL+.9), "br")
s0, s1, zb, zt = -1.9, 2.0, FL+.97, 3.62; R.skin([RW.B.art("bottles", [RW.at(-s1+(i+q)*(s1-s0)/3, .06, zb+(j+p)*(zt-zb)/3) for q, p in ((0, 0), (1, 0), (1, 1), (0, 1))], (i+j) % 2) for i in range(3) for j in range(3)])      # bottle shelves
[RW.box("leg", -s1+i*(s1-s0)/3-.035, -s1+i*(s1-s0)/3+.035, -.01, .30, zb-.01, zt, "wb") for i in range(4)]; [RW.box("bartop", -s1, -s0, -.01, .28, zb+j*(zt-zb)/3-.025, zb+j*(zt-zb)/3+.025, "we") for j in (1, 2)]; RW.box("leg", -s1-.08, -s0+.08, -.01, .36, zt-.01, zt+.10, "w")
def bottle(x, y, z, key, h=.34, r=.048): lathe(key, [(r, z-.005), (r, z+h*.60), (r*.36, z+h*.74), (r*.36, z+h)], (x, y), 5, R)
rn = np.random.RandomState(5); G3 = ("glassg", "glassa", "glassc")
for j in range(3):                                                      # real bottles in front of the painted ones
    for i in range(6): y = s0+.32+i*(s1-s0-.6)/5+rn.uniform(-.08, .08); bottle(IX-.20, y, zb+j*(zt-zb)/3+(.025 if j else 0), G3[rn.randint(3)], rn.uniform(.30, .42))
for x, y in ((BX+.55, 2.7), (BX+.48, 2.45), (BX+.60, 2.25), (WXB+.2, -2.6), (WXB+.3, -2.35)): bottle(x, y, BH if x < 8 else FL+.97, G3[rn.randint(3)])
rx("chrome", BX+.28, BX+.44, .2, 1.1, BH-.005, BH+.10, "b"); [rod(R, "chrome", (BX+.36, y, BH+.08), (BX+.36, y, BH+.42), .035, 4) for y in (.35, .65, .95)]; [rx(k, BX+.31, BX+.41, y-.03, y+.03, BH+.40, BH+.60, "b") for y, k in ((.35, "drumred"), (.65, "white"), (.95, "cymbal"))]; rx("chrome", BX+.10, BX+.40, .28, 1.02, BH+.30, BH+.36, "")      # beer taps
[lathe("glassc", [(.035, BH-.004), (.045, BH+.15)], (x, y), 6, R) for x, y in ((BX+.2, -1.5), (BX+.3, -1.3), (BX+.15, -.3))]
rod(R, "iron", (BX+.45, B0-.2, 3.42), (BX+.45, B1+.2, 3.42), .022); [rod(R, "iron", (BX+.45, y, 3.42), (6.8, y, rail(6.8)-.08), .018) for y in (B0+.2, B1-.2)]
for y in (-2.9, -1.7, -.5, .7, 1.9, 3.0): bx = BX+.45; rod(R, "iron", (bx, y, 3.44), (bx, y, 2.84), .016); lathe("iron", [(.22, 2.72), (.17, 2.84), (.008, 2.98)], (bx, y), 7, R); bulb(bx, y, 2.73, 2.978, .12)
# ---------------------------------------------------------------- side door with its lit sign, blank posters, wall lamps
y = CY-5.375; LW.box("iron", y-.80, y+.80, -.01, .08, FL-.01, 2.80, "wb"); R.skin([art(LW, "door", y-.71, y+.71, FL+.01, 2.71, .086)]); LW.box("chrome", y-.62, y-.46, .08, .16, 1.42, 1.50, "w"); LW.box("frame", y-.46, y+.46, -.01, .12, 2.92, 3.20, "w"); R.skin([art(LW, "exit", y-.40, y+.40, 2.97, 3.15, .125)])
for S, a in ((RW, 5.6), (LW, .3), (LW, 1.7), (FW, -5.9), (FW, 5.9)): S.box("frame", a-.52, a+.52, -.01, .05, 1.45, 2.85, "w"); R.skin([art(S, "poster", a-.46, a+.46, 1.51, 2.79, .055)])
for S, a in ((RW, 5.6), (LW, 1.0), (FW, -5.9), (FW, 5.9)): z = 3.22; S.box("iron", a-.03, a+.03, -.01, .06, z+.05, 3.78, "w"); rod(R, "iron", S.at(a, .02, z+.12), S.at(a, .24, z+.02), .03); p = S.at(a, .20, 0)[:2]; lathe("iron", [(.17, z-.12), (.008, z+.10)], p, 6, R); bulb(*p, z-.10, z+.098, .10, 5)
print("PARTS", {p.name: sum(len(f)-2 for f in p.f) for p in (B, R, L)}); finish(B, R, L, box=[((-1.6, -10.2, .27), (1.6, -5.0, 3.0))])
