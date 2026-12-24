# Deal_Ext_Barn: farm barn dealership outside in three stacking pieces round the game's room (14.56 x 22.40 m), after Maaz's picture and DEALERSHIP_EXTERIORS.md.
# V1 ground floor 5.32 | V2 upper floor 3.92 | V3 metal gable roof with the sign in the gable. The middle of the room is the origin.
# Front (|x| < 6.45) and sides (y < -0.56) stay open: the game puts its glass there. Own small sheet: light boards, black steel, metal roof.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriLamps"))
import kit
from kit import *
SHEET = "Deal_Ext_Barn_Sheet.png"; STRIP = {}; _t = 0                    # name: (top px, height px, metres across); all repeat sideways
for _n, _h, _m in (("post", 448, 4), ("boards", 192, 4), ("light", 96, 4), ("steel", 96, 4), ("roof", 128, 4), ("iron", 32, 1)): STRIP[_n] = (_t, _h, _m); _t += _h
PH, GC = 3.92, 1.95                                                    # "post": boards 3.92 m high with the wall lamp's light on them, lamp middle at 1.95
def barn_sheet():
    N = 1024; rgb, hgt, rgh = np.zeros((N, N, 3)), np.zeros((N, N)), np.full((N, N), .8)
    def soft(seed, h, gh, gw):                                          # soft patches 0..1, repeating both ways
        r = np.random.RandomState(seed).rand(gh, gw); y, x = np.arange(h)/h*gh, np.arange(N)/N*gw; i, j = y.astype(int), x.astype(int); a, b = y-i, x-j; a, b = (a*a*(3-2*a))[:, None], (b*b*(3-2*b))[None]
        k, l = (i+1) % gh, (j+1) % gw; return (r[i][:, j]*(1-b)+r[i][:, l]*b)*(1-a)+(r[k][:, j]*(1-b)+r[k][:, l]*b)*a
    def put(n, c, h, r): t, H, _ = STRIP[n]; s = slice(N-t-H, N-t); rgb[s], hgt[s], rgh[s] = c, h, r
    u = (np.arange(N)+.5)/N; b = (u*16).astype(int); f = (u*16) % 1; edge = np.clip(1.6-np.minimum(f, 1-f)/.03, 0, 1)[None]; tone = np.random.RandomState(7).uniform(.90, 1.09, 16)[b][None]
    line = .6*soft(61, 1, 1, 256)+.4*soft(62, 1, 1, 120)                 # the grain runs straight up, so pieces of any height join without a seam
    def wood(H, s): return np.array((.68, .465, .285))*((.80+.30*line+.10*soft(s, H, 3, 200))*tone*(1-.78*edge))[..., None]
    H = 192; put("boards", wood(H, 63), .3+.3*line-.3*edge+.2, .75)
    H = 448; y = ((np.arange(H)+.5)/H*PH-GC)[:, None]; d = np.clip(np.abs(y)-.24, 0, 9); g = np.zeros((H, N))
    for c in (1.125, 3.0): x = (u*4-c)[None]; g = np.maximum(g, np.exp(-d/.42)*np.exp(-(x/(.15+.42*d))**2))
    w = wood(H, 64); put("post", w+(np.array((1.0, .80, .47))-w)*(.92*g*(1-.35*edge))[..., None], .3+.3*line-.3*edge+.2, .75)
    for k, (n, col, am) in enumerate((("light", (.52, .345, .205), .45), ("steel", (.150, .155, .168), .10))):
        H = 96; q = (np.arange(H)+.5)/H; gr = .5*soft(20+k, H, 24, 10)+.5*soft(30+k, H, 48, 20); e = np.clip(1-np.minimum(q, 1-q)/.07, 0, 1)[:, None]
        put(n, np.array(col)*((1-am/2+am*gr)*(1+(.45-.4*k)*e))[..., None], .5+.3*am*gr-.2*e*(1-k), .78 if k == 0 else .5)
    H = 128; q = ((np.arange(H)+.5)/H)[:, None]; put("roof", np.array((.150, .170, .215))*(.90+.16*soft(70, H, 4, 48)+.10*q)[..., None], .5, .45)
    put("iron", np.array((.075, .075, .08))*(.9+.2*soft(80, 32, 4, 64))[..., None], .5, .5)
    maps(SHEET, np.dstack([rgb, np.ones((N, N))]), hgt, P["materials"]["sheet"], rough=rgh)
def S(n, a, b): t, h, m = STRIP[n]; e = 1.5; return (a/m, 1-(t+h-e-min(max(b, 0), 1)*(h-2*e))/1024)      # a: metres sideways, b: 0..1 up the strip
kit.S = S; barn_sheet(); B, T, G, W, C = Faces(), Faces(), Faces(), Faces(), Faces()       # Body, Trim, Sign, Lamps, Cover
IX, IY, OX, OF, OB = 7.31, 11.26, 7.79, -11.71, 11.50                  # the free room inside, the outer faces
XE, YE = 8.38, 12.10; V = lambda *p: Vector(p); LOW = .011               # LOW: what stands in front of y = -11.50 starts this high, so that the lowest points are alike in front and behind (pivot = middle of the room)

def box(F, x0, x1, y0, y1, z0, z1, faces="FBLRTU", reg="steel"):
    """beam with the grain along its longest side. faces: Front (-y), Back, Left (-x), Right, Top, Under"""
    x0, x1 = sorted((x0, x1)); lo, hi = (x0, y0, z0), (x1, y1, z1); g = max(range(3), key=lambda i: hi[i]-lo[i]); F.n += 1; o = F.n*.61 % 4
    for k, (ax, sg) in {"F": (1, -1), "B": (1, 1), "L": (0, -1), "R": (0, 1), "T": (2, 1), "U": (2, -1)}.items():
        if k not in faces: continue
        a, b = [i for i in range(3) if i != ax]; pts, uv = [], []
        for i, j in ((0, 0), (1, 0), (1, 1), (0, 1)):
            p = [0, 0, 0]; p[ax] = (lo, hi)[sg > 0][ax]; p[a] = (lo, hi)[i][a]; p[b] = (lo, hi)[j][b]; pts.append(V(*p)); l, c = (a, j) if a == g or b != g else (b, i); uv.append(S(reg, o+ax*.7+p[l], c))
        F.add(pts, uv, [sg*(i == ax) for i in range(3)])
def out(s): return ("R", "L") if s > 0 else ("L", "R")                 # outer and inner side of a piece on side s
def wall(p, q, z0, z1, n, zg=None):
    """upright boards from p to q (whole boards, a joint at each corner). zg: height of a lamp whose light shows on them"""
    p, q = V(*p, 0), V(*q, 0); k = max(1, round((q-p).length/.25)); u0 = (1.125 if k % 2 else 3.0)-k*.125; u1 = u0+k*.25
    cuts = [z0, z1] if zg is None else sorted({z0, z1, min(max(zg-GC+.02, z0), z1), min(max(zg-GC+PH-.02, z0), z1)})
    for a, b in zip(cuts, cuts[1:]):
        lit = zg is not None and zg-GC < (a+b)/2 < zg-GC+PH; t = (lambda z: (z-zg+GC)/PH) if lit else (lambda z: float(z == b)); r = "post" if lit else "boards"
        B.add([p+Z*a, q+Z*a, q+Z*b, p+Z*b], [S(r, u0, t(a)), S(r, u1, t(a)), S(r, u1, t(b)), S(r, u0, t(b))], n)
def cap(x0, x1, y0, y1, z, d): B.add([V(x0, y0, z), V(x1, y0, z), V(x1, y1, z), V(x0, y1, z)], [S("light", 0, .5)]*4, d)
def lamp(c, n, z, inside):
    """black wall lamp, a short tube that shines up and down the boards"""
    n = V(*n, 0); p = V(*c, 0)+n*.17; r = .10; ir = lambda t, h: S("iron", t, .5)
    B.rev([(r, z-.24), (r, z+.24)], 8, c=(p.x, p.y), uv=ir); w = n.cross(Z)*.05; a, b = p-n*.08, p-n*.20
    for s in (-1, 1): B.add([a+w*s+Z*(z-.12), b+w*s+Z*(z-.12), b+w*s+Z*(z+.12), a+w*s+Z*(z+.12)], [S("iron", 0, .5)]*4, w*s)
    for s in (-1, 1):
        W.rev([(r*.86, z+min(s*.20, s*.29)), (r*.86, z+max(s*.20, s*.29))], 8, c=(p.x, p.y), uv=lambda t, h: (0, 0)); W.add([(p.x+r*.86*cos(pi*k/4), p.y+r*.86*sin(pi*k/4), z+s*.29) for k in range(8)], [(0, 0)]*8, Z*s)
    e = p+n.cross(Z)*r*.86; W.wire(e-Z*.21+Z*z, e+Z*.21+Z*z); W.wire(e+Z*(z+.2), p+Z*z, p-n*.30+Z*z, inside); B.wire(p+n*r+Z*z, p-n*.18+Z*z)
def steel(z0, z1, fl, F=T):
    """black steel beams round the building; fl: heights of the flanges that stick out"""
    box(B, -6.62, 6.62, -11.64, -IY, z0, z1, "FBUT", "steel"); box(B, -6.55, 6.55, 11.28, 11.42, z0, z1, "BUT", "steel")
    for s in (-1, 1): o, i = out(s); box(B, s*IX, s*7.70, -IY, -.56, z0, z1, "TU"+i+o, "steel"); box(B, s*7.5, s*7.70, .85, 10.1, z0, z1, "TU"+o, "steel")
    for a in fl:
        box(F, -6.62, 6.62, -11.88, -11.60, a, a+.08, "FBTULR", "steel"); box(B, -6.55, 6.55, 11.40, 11.49, a, a+.08, "BTU", "steel")
        for s in (-1, 1): o, i = out(s); [box(B, s*7.66, s*7.90, y0, y1, a, a+.08, "TUFB"+o, "steel") for y0, y1 in ((-IY, -.56), (.85, 10.1))]
def floor(z1, zb, zg, w0):
    """one floor: board pillars, board walls behind from w0 up, steel beams at the top (zb..z1), lamps at zg"""
    for s in (-1, 1):
        o, i = out(s); n = X*s
        wall((s*6.62, OF), (s*OX, OF), LOW, z1, -Y, zg); wall((s*OX, OF), (s*OX, -IY), LOW, z1, n, zg); wall((s*6.62, OF), (s*6.62, -IY), LOW, z1, -n); wall((s*6.62, -IY), (s*OX, -IY), LOW, z1, Y)
        wall((s*OX, -.56), (s*OX, .85), 0, z1, n, zg); wall((s*IX, -.56), (s*OX, -.56), 0, z1, -Y); wall((s*7.55, .85), (s*OX, .85), 0, z1, Y)
        wall((s*OX, 10.1), (s*OX, OB), 0, z1, n); wall((s*7.55, 10.1), (s*OX, 10.1), 0, z1, -Y); wall((s*6.55, OB), (s*OX, OB), 0, z1, Y); wall((s*6.55, 11.3), (s*6.55, OB), 0, z1, -n)
        box(B, s*6.70, s*7.70, -OB, -IY-.03, 0, .06, "FLR", "light"); box(B, s*6.45, s*6.64, -11.58, -IY, LOW, z1, "FB"+i, "steel")      # base line; steel column beside the pillar
        for q in ((6.62, OX, OF, -IY), (IX, OX, -.56, .85), (7.4, OX, 10.1, OB), (6.55, 7.4, 11.3, OB)): cap(*sorted((s*q[0], s*q[1])), q[2], q[3], z1, Z)      # tops of the pillars
        box(B, s*IX, s*7.60, -IY, -11.16, LOW, zb, "B"+i+o, "steel")      # slim steel post at the front end of the side glass
        wall((s*7.62, .85), (s*7.62, 10.1), w0, zb, n)
    wall((-6.55, 11.36), (6.55, 11.36), w0, zb, Y); steel(zb, z1, (zb,), T if VARIANT == 1 else B)
    q = {}; k = z1-.12
    for s in (-1, 1): q[s] = [V(s*7.2, -11.5, k), V(s*7.5, -11.5, k), V(s*7.5, .15, k)]
    for s in (-1, 1):
        for (c, n), e in zip((((s*7.205, OF), (0, -1)), ((s*OX, -11.485), (s, 0)), ((s*OX, .145), (s, 0))), q[s]): lamp(c, n, zg, e)
        W.wire(*q[s])
    W.wire(q[-1][0], q[1][0]); cover(z1-.26, z1-.02, True)              # inside the 0.28 m the game's own floor slab takes
HX, HY = 2.0, (3.32, 8.44)                                             # the game's escalators come up here (|x|, y)
def cover(z, up, hole):
    """boarded deck over a floor: underside at z, top at `up` (None: underside only); hole: leave the escalators' opening free"""
    ys = [-IY-.06, -7.6, -3.9, -.3, HY[0], HY[1], 11.40]
    for y0, y1 in zip(ys, ys[1:]):
        for x0, x1 in ((-7.52, -HX), (HX, 7.52)) if hole and y0 == HY[0] else ((-7.52, 7.52),):
            for h, d in ((z, -Z), (up, Z)):
                if h is not None: C.add([V(x0, y0, h), V(x1, y0, h), V(x1, y1, h), V(x0, y1, h)], [S("boards", x, b) for x, b in ((x0, .13), (x1, .13), (x1, 1), (x0, 1))], d)
    if hole: box(C, -HX, HX, HY[0], HY[0]+.001, z, up, "B"); box(C, -HX, HX, HY[1]-.001, HY[1], z, up, "F"); box(C, -HX, -HX+.001, *HY, z, up, "R"); box(C, HX-.001, HX, *HY, z, up, "L")
def plaque(w, z0, z1, y): G.beam((0, y, z0), (0, y, z1), (w, .08), strip="iron", up=Y)

if VARIANT == 1:
    floor(5.32, 4.90, 4.24, .30)
    for s in (-1, 1):
        o, i = out(s); m = V(0, 0, 0)
        for x0, x1, y0, y1, z0, f in ((6.60, 7.83, -11.75, -IY+.02, LOW, "FBT"+i+o), (IX, 7.83, -.58, .89, 0, "FBT"+o), (7.5, 7.83, 10.06, 11.52, 0, "FBT"+o), (6.51, 7.83, 11.3, 11.52, 0, "BT"+i)): box(B, s*x0, s*x1, y0, y1, z0, .34, f, "light")      # board feet of the pillars
        B.add([V(s*6.63, OF+.05, LOW), V(s*OX, OF+.05, LOW), V(s*OX, -OB, 0), V(s*6.63, -OB, 0)], [S("iron", 0, .5)]*4, -Z)      # lowest point in front
        box(B, s*7.5, s*7.72, .85, 10.1, 0, .30, "T"+o, "steel"); box(T, s*1.265, s*1.46, -11.70, -IY, LOW, 4.92, "FBLR", "steel")      # door posts up to the beam
    box(B, -6.55, 6.55, 11.28, 11.44, 0, .30, "BT", "steel"); box(T, -1.46, 1.46, -11.74, -IY, 3.38, 3.62, "FBLRTU", "steel")
    plaque(2.1, 3.70, 4.14, -11.66); box(T, -1.17, 1.17, -11.62, -11.52, 3.60, 4.20, "FBLRT", "steel")
if VARIANT == 2:
    floor(3.92, 3.62, GC, .40); steel(0+LOW, .42, (.34,))
    for s in (-1, 1): box(B, s*7.4, s*7.7, -OB, OB, 0, .02, "FB"+"LR", "steel")
    box(B, -6.7, 6.7, -OB, -11.3, 0, .06, "F", "steel"); plaque(1.0, .10, .29, -11.68)      # closes the hair gap to the piece below
if VARIANT == 3:
    ZE, ZR, TH = .32, 4.12, .20; k = (ZR-ZE)/XE; zr = lambda x: ZR-k*abs(x); NR = 38
    for s in (-1, 1):
        o, i = out(s); n = V(s*k, 0, 1).normalized(); L = (XE*XE+(ZR-ZE)**2)**.5
        T.add([V(s*XE, -YE, ZE), V(s*XE, OB, ZE), V(0, OB, ZR), V(0, -YE, ZR)], [S("roof", y, v) for y, v in ((-YE, 0), (OB, 0), (OB, 1), (-YE, 1))], n)
        for j in range(NR):                                              # standing seams
            y = -YE+(j+.5)*(YE+OB)/NR; e = [(s*XE, ZE), (s*.1, zr(.1))]
            for d in (-1, 1): T.add([V(e[0][0], y+d*.045, e[0][1]-.005), V(e[1][0], y+d*.045, e[1][1]-.005), V(e[1][0], y, e[1][1]+.085), V(e[0][0], y, e[0][1]+.085)], [S("roof", a, b) for a, b in ((0, .1), (1, .1), (1, .95), (0, .95))], Y*d)
            T.add([V(s*XE, y-.045, ZE-.005), V(s*XE, y+.045, ZE-.005), V(s*XE, y, ZE+.085)], [S("roof", 0, .5)]*3, X*s)
        T.add([V(s*XE, -YE, ZE-TH), V(s*XE, OB, ZE-TH), V(s*XE, OB, ZE), V(s*XE, -YE, ZE)], [S("steel", y, b) for y, b in ((-YE, 0), (OB, 0), (OB, 1), (-YE, 1))], X*s)
        q = lambda x, y: V(s*x, y, zr(x)-TH)                             # boarded underside of the eaves
        T.add([q(XE, -YE), q(XE, OB), q(7.7, OB), q(7.7, -YE)], [S("boards", y, b) for y, b in ((-YE, .1), (OB, .1), (OB, .4), (-YE, .4))], -Z); T.add([q(7.7, -YE), q(0, -YE), q(0, -11.6), q(7.7, -11.6)], [S("boards", x, b) for x, b in ((7.7, .1), (0, .1), (0, .4), (7.7, .4))], -Z)
        for y, e, d in ((-YE, 1, -Y), (OB, -1, Y)):                      # black steel edge along the gables
            f = lambda x, h, yy=y: V(s*x, yy, zr(x)+h); T.add([f(XE, -.24), f(0, -.24), f(0, .10), f(XE, .10)], [S("steel", a, b) for a, b in ((0, 0), (L, 0), (L, 1), (0, 1))], d)
            T.add([f(XE, .10), f(0, .10), f(0, .10, y+e*.12), f(XE, .10, y+e*.12)], [S("steel", a, .95) for a in (0, L, L, 0)], Z); T.add([f(XE, .10, y+e*.12), f(0, .10, y+e*.12), f(0, 0, y+e*.12), f(XE, 0, y+e*.12)], [S("steel", a, .5) for a in (0, L, L, 0)], -d)
            T.add([f(XE, -.24), f(XE, .10), f(XE, .10, y+e*.12), f(XE, -.24, y+e*.12)], [S("steel", a, b) for a, b in ((0, 0), (0, 1), (.2, 1), (.2, 0))], X*s)
        wall((s*OX, OF), (s*OX, OB-.02), .02, zr(OX)-TH+.02, X*s); box(B, s*IX, s*7.77, -OB, OB-.02, 0, .30, "FBU"+i+o, "light")
        box(B, s*7.77, s*8.16, -11.95, OB-.02, .02, .38, "FBU"+o, "light")      # wooden purlin under the eaves
    for a, b, d in ((-1, 0, -X), (0, 1, X)): T.add([V(a*.30, -YE-.01, zr(.30)+(.10 if a else .22+.30*k)), V(a*.30, OB+.0, zr(.30)+(.10 if a else .22+.30*k)), V(b*.30, OB+.0, zr(.30)+(.10 if b else .22+.30*k)), V(b*.30, -YE-.01, zr(.30)+(.10 if b else .22+.30*k))], [S("steel", y, v) for y, v in ((-YE, .1), (OB, .1), (OB, .9), (-YE, .9))], d+Z)      # ridge cap
    for y, d in ((-YE-.01, -Y), (OB, Y)): T.add([V(-.30, y, zr(.30)+.10), V(.30, y, zr(.30)+.10), V(0, y, ZR+.22)], [S("steel", a, .5) for a in (0, .3, .15)], d)
    cover(.02, None, False); box(B, -7.77, 7.77, OF+.01, -11.28, LOW, .06, "BU", "light"); box(B, -7.77, 7.77, -OB, -11.3, 0, .06, "F", "light")      # ceiling under the roof
    for y, d, z0 in ((OF, -1, LOW), (OB-.02, 1, 0)):                     # gables: the same boards as the pillars below
        zt = lambda x: zr(x)-TH+.03
        for a, b in ((-OX, 0), (0, OX)): B.add([V(a, y, z0), V(b, y, z0), V(b, y, zt(b)), V(a, y, zt(a))], [S("boards", x*8/OX, z/5) for x, z in ((a, 0), (b, 0), (b, zt(b)), (a, zt(a)))], Y*d)
    # sign in the gable, wooden frame
    y, z0, z1 = -11.86, .30, 1.80; G.beam((0, y, z0), (0, y, z1), (6.4, .14), strip="iron", up=Y)
    for z in (z0-.06, z1+.06): box(B, -3.34, 3.34, y-.11, OF+.02, z-.07, z+.07, "FBLRTU", "light")
    for s in (-1, 1): box(B, s*3.18, s*3.34, y-.11, OF+.02, z0, z1, "FBLR", "light")
    for s in (-1, 1):                                                  # two small lamps over the sign
        a, p = V(s*1.6, OF+.03, 2.22), V(s*1.6, -12.16, 2.22); B.beam(a, p, (.06, .06), strip="iron", caps="1"); B.beam(p+Z*.03-X*.26, p+Z*.03+X*.26, (.20, .06), strip="iron"); W.beam(p-Z*.03-X*.22, p-Z*.03+X*.22, (.13, .07), strip="iron"); W.wire(p, a, V(s*1.6, -11.5, 2.22), V(0, -11.5, 2.22))
def weld(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(o.data); bm.free(); return o
for name, F in (("Body", B), ("Trim", T), ("Sign", G), ("Lamps", W), ("Cover", C)): part(name, [weld(F.obj(name))])
