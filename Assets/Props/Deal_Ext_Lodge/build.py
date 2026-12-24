# Deal_Ext_Lodge: forest lodge dealership outside in three stacking pieces round the game's room (14.56 x 22.40 m), after Maaz's picture and DEALERSHIP_EXTERIORS.md.
# V1 ground floor 5.32 | V2 upper floor 3.92 | V3 gable roof with the sign in the gable. The middle of the room is the origin.
# Front (|x| < 6.45) and sides (y < -0.56) stay open: the game puts its glass there. Own small sheet: stone, timber, boards, tiles, iron.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriLamps"))
import kit
from kit import *
SHEET = "Deal_Ext_Lodge_Sheet.png"; STRIP = {}; _t = 0                   # name: (top px, height px, metres across); all repeat sideways, the stone also upwards
for _n, _h, _m in (("stone", 512, 3.92), ("light", 96, 4), ("dark", 96, 4), ("boards", 128, 3.2), ("roof", 128, 4), ("ends", 32, 4), ("iron", 32, 1)): STRIP[_n] = (_t, _h, _m); _t += _h
def lodge_sheet():
    N = 1024; rgb, hgt, rgh = np.zeros((N, N, 3)), np.zeros((N, N)), np.zeros((N, N))
    def soft(seed, h, gh, gw):                                          # soft patches 0..1, repeating both ways
        r = np.random.RandomState(seed).rand(gh, gw); y, x = np.arange(h)/h*gh, np.arange(N)/N*gw; i, j = y.astype(int), x.astype(int); a, b = y-i, x-j; a, b = (a*a*(3-2*a))[:, None], (b*b*(3-2*b))[None]
        k, l = (i+1) % gh, (j+1) % gw; return (r[i][:, j]*(1-b)+r[i][:, l]*b)*(1-a)+(r[k][:, j]*(1-b)+r[k][:, l]*b)*a
    def put(n, c, h, r): t, H, _ = STRIP[n]; s = slice(N-t-H, N-t); rgb[s], hgt[s], rgh[s] = c, h, r
    # rubble: rounded blocks of uneven size with dark joints
    H = 512; R = np.random.RandomState(12); C, Q = 9, 5; pts = np.array([((c+.5*(q % 2)+R.uniform(-.24, .24))/C*2, (q+.5+R.uniform(-.17, .17))/Q) for q in range(Q) for c in range(C)]); w = R.uniform(-.018, .018, len(pts))
    X, Y_ = np.meshgrid(np.arange(N)/N*2, np.arange(H)/H); wx, wy = (soft(5, H, 8, 16)-.5)*.05, (soft(6, H, 8, 16)-.5)*.05; d = []
    for (px, py), e in zip(pts, w): dx, dy = np.abs((X+wx-px+1) % 2-1), np.abs((Y_+wy-py+.5) % 1-.5); d.append(((dx*.92)**3+(dy*1.12)**3)**(1/3)+e)
    d = np.array(d); o = np.argsort(d, 0)[:2]; f1, f2 = np.take_along_axis(d, o, 0); g = f2-f1; dome = np.clip(g/.055, 0, 1); dome = dome*dome*(3-2*dome); joint = np.clip(g/.012, 0, 1)
    tone = R.uniform(.80, 1.16, len(pts))[o[0]]; warm = R.uniform(-1, 1, len(pts))[o[0]]; rough = .5*soft(1, H, 32, 64)+.3*soft(2, H, 90, 180)+.2*soft(3, H, 9, 18)
    c = np.array((.50, .455, .415))*(tone*(.74+.5*rough)*(.62+.38*dome))[..., None]*(1+warm[..., None]*np.array((.05, 0, -.06))); c = c*joint[..., None]+np.array((.15, .13, .115))*(1-joint[..., None]); put("stone", c, .15+.6*dome+.2*rough*joint, .9)
    for k, (n, col) in enumerate((("light", (.455, .305, .195)), ("dark", (.215, .148, .11)))):      # beams, grain along u, worn light edges
        H = 96; y = (np.arange(H)+.5)/H; gr = .5*soft(20+k, H, 24, 10)+.3*soft(30+k, H, 48, 20)+.2*soft(40+k, H, 6, 6); e = np.clip(1-np.minimum(y, 1-y)/.09, 0, 1)[:, None]*(.5+soft(50+k, H, 4, 40))
        put(n, np.array(col)*((.70+.60*gr)*(1+.35*np.clip(e, 0, 1)))[..., None], .3+.5*gr-.2*np.clip(e, 0, 1), .78)
    H = 128; y = ((np.arange(H)+.5)/H)[:, None]; u = (np.arange(N)+.5)/N; b = (u*16).astype(int); f = (u*16) % 1; edge = np.clip(1-np.minimum(f, 1-f)/.07, 0, 1)[None]      # upright boards
    r = np.random.RandomState(60); gr = .6*soft(61, H, 4, 256)+.4*soft(62, H, 8, 128); put("boards", np.array((.43, .28, .175))*((.72+.5*gr)*r.uniform(.8, 1.14, 16)[b][None]*(1-.72*edge)*(1-.30*np.clip(1-y/.12, 0, 1)))[..., None], .3+.4*gr-.3*edge+.2, .75)
    y = np.arange(H)/H; cu = (u*14) % 1; dd = np.minimum(cu, 1-cu); roll = np.sqrt(np.clip(1-(dd/.2)**2, 0, 1))[None]; rr = ((y*9) % 1)[:, None]; ti = r.uniform(.84, 1.12, (9, 14))[(y*9).astype(int)][:, (u*14).astype(int)]      # roof tiles: rolls and pans, nine rows
    put("roof", np.array((.185, .205, .245))*((.62+.75*roll)*ti*np.where(rr > .87, .4, 1)*(.85+.3*soft(70, H, 32, 128)))[..., None], .3+.45*roll+.25*(1-rr), .6)
    H = 32; dx, dy = ((u*14+.5) % 1-.5)[None]*N/14, ((np.arange(H)+.5)-16)[:, None]; q = np.hypot(dx, dy); put("ends", np.array((.185, .205, .245))*(.55+.6*(q < 13)-.25*((q < 9)&(q > 6)))[..., None], np.where(q < 13, .8, .3), .6)
    put("iron", np.array((.07, .068, .07))*(.85+.3*soft(80, 32, 16, 128))[..., None], .5, .5)
    maps(SHEET, np.dstack([rgb, np.ones((N, N))]), hgt, P["materials"]["sheet"], rough=rgh)
def S(n, a, b): t, h, m = STRIP[n]; e = 1.5; return (a/m, 1-(t+h-e-min(max(b, 0), 1)*(h-2*e))/1024)      # a: metres sideways, b: 0..1 up the strip
kit.S = S; lodge_sheet(); B, T, G, W, C = Faces(), Faces(), Faces(), Faces(), Faces()       # Body, Trim, Sign, Lamps, Cover
IX, IY, OX, OF, OB = 7.31, 11.26, 7.83, -11.75, 11.50                  # the free room inside, the outermost lines below the eaves
XE, YE = 8.38, 12.38; V = lambda *p: Vector(p); LOW = .011               # LOW: what stands in front of y = -11.50 starts this high, so that the lowest points are alike in front and behind (pivot = middle of the room)

def box(F, x0, x1, y0, y1, z0, z1, faces="FBLRTU", reg="dark"):
    """beam with the grain along its longest side. faces: Front (-y), Back, Left (-x), Right, Top, Under"""
    x0, x1 = sorted((x0, x1)); lo, hi = (x0, y0, z0), (x1, y1, z1); g = max(range(3), key=lambda i: hi[i]-lo[i]); F.n += 1; o = F.n*.61 % 4
    for k, (ax, sg) in {"F": (1, -1), "B": (1, 1), "L": (0, -1), "R": (0, 1), "T": (2, 1), "U": (2, -1)}.items():
        if k not in faces: continue
        a, b = [i for i in range(3) if i != ax]; pts, uv = [], []
        for i, j in ((0, 0), (1, 0), (1, 1), (0, 1)):
            p = [0, 0, 0]; p[ax] = (lo, hi)[sg > 0][ax]; p[a] = (lo, hi)[i][a]; p[b] = (lo, hi)[j][b]; pts.append(V(*p)); l, c = (a, j) if a == g or b != g else (b, i); uv.append(S(reg, o+ax*.7+p[l], c))
        F.add(pts, uv, [sg*(i == ax) for i in range(3)])
def out(s): return ("R", "L") if s > 0 else ("L", "R")                 # outer and inner side of a piece on side s
def boards(p, q, z0, z1, n):
    p, q = V(*p, 0), V(*q, 0); o = p.x+p.y; L = (q-p).length; B.add([p+Z*z0, q+Z*z0, q+Z*z1, p+Z*z1], [S("boards", o, 0), S("boards", o+L, 0), S("boards", o+L, 1), S("boards", o, 1)], n)
def stone(line, z0, z1, zt, s, seed):
    """rough stone pillar: the line (x, y, pieces to the next point) with its outside on the right, pulled in unevenly every 0.49 m. zt: height where the stone picture starts (pieces continue each other)"""
    P0 = [V(x, y, 0) for x, y, _ in line]; pts, run, nrm = [], [], []; L = 0
    en = [V((b-a).y, -(b-a).x, 0).normalized() for a, b in zip(P0, P0[1:])]
    for i, (a, b) in enumerate(zip(P0, P0[1:])):
        for k in range(line[i][2]): f = k/line[i][2]; pts.append(a.lerp(b, f)); run.append(L+f*(b-a).length); nrm.append(en[i] if f or not i else en[i]+en[i-1])
        L += (b-a).length
    pts.append(P0[-1]); run.append(L); nrm.append(en[-1]); r = random.Random(seed)
    zs = [z0]+[z for z in (zt+.49*k for k in range(40)) if z0+.12 < z < z1-.05]+[z1]; R = []
    for i, z in enumerate(zs): R.append([p-n*(.03 if z in (z0, z1) else r.uniform(0, .085))+Z*z for p, n in zip(pts, nrm)])
    m = lambda p: V(p.x*s, p.y, p.z)
    for (za, A), (zb, C) in zip(zip(zs, R), zip(zs[1:], R[1:])):
        k = int(((za+zb)/2-zt)/1.96+50)-50; va, vb = (za-zt)/1.96-k, (zb-zt)/1.96-k
        for i in range(len(pts)-1): e = nrm[i]+nrm[i+1]; B.add([m(A[i]), m(A[i+1]), m(C[i+1]), m(C[i])], [S("stone", x+seed*.9, v) for x, v in ((run[i], va), (run[i+1], va), (run[i+1], vb), (run[i], vb))], m(V(e.x, e.y, 0)))
    return R

def lamp(c, n, z, inside, double):
    """iron wall lamp with a glowing glass; double: light above and below an iron band"""
    n = V(*n, 0); p = V(*c, 0)+n*.17; r = .125; ir = lambda t, h: S("iron", t, .5)
    def ring(z0, z1, r0, r1, F=B): F.rev([(r0, z0), (r1, z1)], 6, c=(p.x, p.y), uv=ir if F is B else (lambda t, h: (0, 0)))
    def lid(zz, rr, d): B.add([(p.x+rr*cos(pi*k/3), p.y+rr*sin(pi*k/3), zz) for k in range(6)], [S("iron", 0, .5)]*6, d)
    z1 = z+(1.10 if double else .74)
    for a, b in ((z+.06, z+.42), (z+.68, z+1.04)) if double else ((z+.06, z+.62),): ring(a, b, r, r, W)
    ring(z, z+.06, r+.02, r+.02); lid(z, r+.02, -Z); ring(z1-.06 if double else z1-.12, z1, r+.05, .05); lid(z1, .05, Z)
    if double: ring(z+.42, z+.68, r+.025, r+.025)
    z2 = z1 if double else z1-.08
    w = n.cross(Z)*.06; a, b = p-n*(r*.8), p-n*.24                         # flat iron plate behind the lamp
    for s in (-1, 1): B.add([a+w*s+Z*z, b+w*s+Z*z, b+w*s+Z*z2, a+w*s+Z*z2], [S("iron", 0, .5)]*4, w*s)
    B.wire(p+Z*(z-.02), p+Z*(z1+.02)); W.wire(*[p+X*(r*k)+Z*(z+h) for k, h in ((.6, .34), (1.05, .42), (0, .5), (1.05, .68), (.6, .76))]) if double else None; W.wire(p+Z*(z+.5), p-n*.35+Z*(z+.5), inside)

def floor(z0, zb, z1, zt, zl, double, side0):
    """one floor: stone corners and side pillars, board walls behind, beams at the top (zb..z1). side0: where the side walls start"""
    F0 = z0+LOW
    for s in (-1, 1):
        o, i = out(s)
        stone([(6.60, OF+.02, 2), (OX, OF+.02, 1), (OX, -IY, 1), (6.60, -IY, 0)], F0, z1, zt, s, 1); stone([(IX, -.56, 1), (OX, -.56, 2), (OX, .85, 1), (7.6, .85, 0)], z0, z1, zt, s, 2)
        stone([(7.6, 10.1, 1), (OX, 10.1, 2), (OX, OB, 2), (6.45, OB, 1), (6.45, 11.36, 0)], z0, z1, zt, s, 3)
        box(B, s*6.66, s*7.74, -OB, -IY-.03, 0, .06, "FLR", "iron")          # closes the hair gap under the stone
        for q in (((6.60, OF+.05), (OX-.03, OF+.05), (OX-.03, -IY-.03), (6.60, -IY-.03)), ((IX, -.53), (OX-.03, -.53), (OX-.03, .85), (IX, .85)), ((7.4, 10.13), (OX-.03, 10.13), (OX-.03, OB-.03), (7.4, OB-.03)), ((6.48, 11.3), (7.4, 11.3), (7.4, OB-.03), (6.48, OB-.03))): B.add([V(s*x, y, z1) for x, y in q], [S("iron", 0, .5)]*4, Z)      # tops of the stone
        box(B, s*6.45, s*6.64, -11.62, -IY, F0, z1, "FB"+i)             # timber jamb beside the stone
        for y in (3.95, 7.0): box(B, s*7.55, s*7.74, y-.13, y+.13, side0, zb, "FB"+o)
        boards((s*7.62, .8), (s*7.62, 10.15), side0, zb, X*s)
        box(B, s*IX, s*7.74, -IY-.1, -.5, zb, z1, "TU"+i+o, "light"); box(B, s*7.5, s*7.77, .8, 10.15, zb, z1, "TU"+o)      # beams along the side
        box(B, s*2.35, s*2.65, 11.3, 11.46, side0, zb, "BLR"); box(B, s*2.48, s*2.72, -11.60, -IY, F0, zb, "FBLR")
    boards((-6.5, 11.38), (6.5, 11.38), side0, zb, Y); box(B, -6.5, 6.5, 11.28, 11.48, zb, z1, "BTU"); box(B, -6.62, 6.62, -11.66, -IY, zb, z1, "FBUT", "light")
    pts = [V(s*7.5, y, z1-.12) for s, y in ((-1, .1), (-1, -11.5), (1, -11.5), (1, .1))]
    for (s, y), q in zip(((-1, .1), (-1, -11.5), (1, -11.5), (1, .1)), pts): lamp(*(((s*7.22, OF), (0, -1)) if y < 0 else ((s*OX, .15), (s, 0))), zl, q, double)
    W.wire(*pts); cover(z1-.26, z1-.02, True)                          # inside the 0.28 m the game's own floor slab takes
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
    floor(0, 4.90, 5.32, -.56, 3.94, False, .14)
    for s in (-1, 1):
        o, i = out(s)
        B.add([V(s*6.63, OF+.05, LOW), V(s*7.80, OF+.05, LOW), V(s*7.80, -OB, 0), V(s*6.63, -OB, 0)], [S("stone", 0, .1)]*4, -Z)      # lowest point in front
        box(B, s*7.5, s*7.77, .8, 10.15, 0, .16, "T"+o); box(T, s*1.26, s*1.46, -11.68, -IY, LOW, 3.42, "FBLR", "light")
    box(B, -6.5, 6.5, 11.28, 11.48, 0, .16, "BT"); box(T, -2.74, 2.74, OF, -IY, 3.38, 3.66, "FBLRTU", "light")      # door head from slim post to slim post
    plaque(2.1, 3.72, 4.14, -11.66); box(T, -1.17, 1.17, -11.62, -11.52, 3.66, 4.20, "FBLRT")
if VARIANT == 2:
    floor(0, 3.62, 3.92, 0, 1.55, True, .40)
    for s in (-1, 1):
        o, i = out(s)
        box(B, s*IX, s*7.70, -OB, -.5, 0, .28, i+o, "light"); box(B, s*IX, s*7.80, -11.40, -.5, .28, .42, "TU"+i+o); box(B, s*7.5, s*7.77, .8, 10.15, 0, .42, "T"+o)
    box(B, -6.62, 6.62, -OB, -IY, 0, .42, "FB", "light"); box(B, -6.5, 6.5, 11.28, 11.48, 0, .42, "BT")
    box(T, -6.66, 6.66, -11.86, -11.45, LOW, .28, "FULR", "light"); box(T, -6.66, 6.66, -12.05, -IY, .26, .42, "FBTULR")      # ledge between the stone corners
    plaque(1.0, .04, .23, -11.87)
if VARIANT == 3:
    ZE, ZR, TH = .34, 4.62, .20; k = (ZR-ZE)/XE; zr = lambda x: ZR-k*abs(x); m = 2*38; BUMP = .06; ys = [-YE+(YE+OB)*i/m for i in range(m+1)]
    for s in (-1, 1):
        o, i = out(s); n = V(s*k, 0, 1).normalized(); L = (XE*XE+(ZR-ZE)**2)**.5
        at = lambda j, t: V(s*XE*(1-t), ys[j], ZE+(ZR-ZE)*t+(BUMP if j % 2 else 0)); uv = lambda j, v: S("roof", ys[j]*(4/14)/((YE+OB)/m), v)
        for j in range(m):
            for t0, t1 in ((0, .5), (.5, 1)): T.add([at(j, t0), at(j+1, t0), at(j+1, t1), at(j, t1)], [uv(j, 0), uv(j+1, 0), uv(j+1, 1), uv(j, 1)], n)
        for j in range(1, m, 2): T.add([at(j-1, 0), at(j+1, 0), at(j, 0)], [S("ends", ys[j]*(4/14)/((YE+OB)/m)+a, b) for a, b in ((-.13, .1), (.13, .1), (0, .95))], X*s)
        T.add([V(s*XE, -YE, ZE-TH*.6), V(s*XE, OB, ZE-TH*.6), V(s*XE, OB, ZE), V(s*XE, -YE, ZE)], [S("ends", y*(4/14)/((YE+OB)/m), b) for y, b in ((-YE, .0), (OB, .0), (OB, 1), (-YE, 1))], X*s)
        # soffits: along the side, and in front of the gable
        zs = lambda x: zr(x)-TH; q = lambda x, y: V(s*x, y, zs(x) if x < XE else ZE-TH*.6)
        T.add([q(XE, -YE), q(XE, OB), q(7.5, OB), q(7.5, -YE)], [S("boards", y, b) for y, b in ((-YE, .3), (OB, .3), (OB, .9), (-YE, .9))], -Z); T.add([q(7.5, -YE), q(0, -YE), q(0, -11.4), q(7.5, -11.4)], [S("boards", x, b) for x, b in ((7.5, .2), (0, .2), (0, .95), (7.5, .95))], -Z)
        for y, e, d in ((-YE, 1, -Y), (OB, -1, Y)):                      # broad warm boards along the gable edges, dark tile edge over them
            f = lambda x, h, yy=y: V(s*x, yy, zr(x)+h); T.add([f(XE, -.32), f(0, -.46), f(0, -.02), f(XE, -.02)], [S("light", a, b) for a, b in ((0, 0), (L, 0), (L, 1), (0, 1))], d); T.add([f(XE, -.02), f(0, -.02), f(0, .13), f(XE, .13)], [S("ends", a*.7, b) for a, b in ((0, 0), (L, 0), (L, 1), (0, 1))], d)
            T.add([f(XE, .13), f(0, .13), f(0, .13, y+e*.22), f(XE, .13, y+e*.22)], [S("iron", a, .5) for a in (0, 1, 1, 0)], Z)
            if e > 0: T.add([f(XE, -.32), f(0, -.46), f(0, -.46, y+.16), f(XE, -.32, y+.16)], [S("light", a, b) for a, b in ((0, 0), (L, 0), (L, .4), (0, .4))], -Z); T.add([f(XE, -.32, y+.16), f(0, -.46, y+.16), f(0, -.1, y+.16), f(XE, -.1, y+.16)], [S("light", a, b) for a, b in ((0, 0), (L, 0), (L, 1), (0, 1))], Y)
            T.add([f(XE, -.32), f(XE, .13), f(XE, .13, y+e*.2), f(XE, -.32, y+e*.2)], [S("light", a, b) for a, b in ((0, 0), (0, 1), (.2, 1), (.2, 0))], X*s)
        for j in range(24):                                              # rafter tails under the side eaves
            y = -11.0+j*.95; a, b = V(s*(XE-.10), y, zr(XE-.1)-TH-.0), V(s*7.55, y, zr(7.55)-TH+.02); w = Y*.07; h = Z*.17
            T.add([a-w-h, a+w-h, b+w-h, b-w-h], [S("light", c, d) for c, d in ((0, .2), (0, .7), (.8, .7), (.8, .2))], -Z); T.add([a-w-h, a+w-h, a+w+Z*.06, a-w+Z*.06], [S("light", c, d) for c, d in ((0, .2), (0, .7), (.2, .7), (.2, .2))], X*s)
            for t in (-1, 1): T.add([a+w*t-h, b+w*t-h, b+w*t+Z*.05, a+w*t+Z*.05], [S("light", c, d) for c, d in ((0, .2), (.8, .2), (.8, .7), (0, .7))], Y*t)
        box(B, s*IX, s*7.72, -OB, OB, 0, .62, "FBU"+o+i)                   # plate on the walls
    cover(.02, None, False)                                            # ceiling under the roof
    # ridge cap
    for a, b, d in ((-1, 0, -X), (0, 1, X)): T.add([V(a*.26 if a else 0, -YE-.0, ZR+(-.06 if a else .24)), V(a*.26 if a else 0, OB, ZR+(-.06 if a else .24)), V(b*.26 if b else 0, OB, ZR+(-.06 if b else .24)), V(b*.26 if b else 0, -YE, ZR+(-.06 if b else .24))], [S("ends", y, v) for y, v in ((-YE, 0), (OB, 0), (OB, 1), (-YE, 1))], d+Z)
    for y, d in ((-YE, -Y), (OB, Y)): T.add([V(-.26, y, ZR-.06), V(.26, y, ZR-.06), V(0, y, ZR+.24)], [S("iron", a, .5) for a in (0, .3, .15)], d)
    T.beam((0, -YE+.005, ZR+.02), (0, -YE+.30, ZR+.02), (.40, .56), strip="iron", caps="0")
    # gables: dark boards behind a timber frame
    for y, d, t in ((-11.48, -1, .26), (11.36, 1, .12)):
        zt = lambda x: zr(x)-TH+.03
        for a, b in ((-7.6, 0), (0, 7.6)): B.add([V(a, y, 0), V(b, y, 0), V(b, y, zt(b)), V(a, y, zt(a))], [S("boards", x, .12+z/5) for x, z in ((a, 0), (b, 0), (b, zt(b)), (a, zt(a)))], Y*d)
        f = lambda x0, z0, x1, z1, w, o=0, reg="light": B.beam((x0, y+d*(t/2+o), z0), (x1, y+d*(t/2+o), z1), (t, w) if abs(x1-x0) > .01 else (w, t), strip=reg, caps="01" if x0 == x1 else "", up=(None if x0 == x1 else V(0, 0, 1)))
        X1 = 8.05 if d < 0 else 7.7; box(B, -X1, X1, *sorted((y, y+d*(t+(.10 if d < 0 else .02)))), LOW, .44, "FBLRTU", "light")      # tie beam
        f(0, .4, 0, zr(0)-.25, .36, .02); 
        for s in (-1, 1):
            f(s*3.6, .4, s*3.6, zr(3.6)-.25, .28); f(s*.1, .55, s*2.6, zr(2.6)-.36, .24); f(s*3.75, .5, s*5.6, zr(5.6)-.34, .22)
    for s in (-1, 1):                                                  # brackets at the corners and beam ends in front
        for x, z0 in ((s*7.25, .44),): box(B, x-.2, x+.2, -12.2, -11.5, .05, .52, "FLRTU", "light"); box(B, x-.15, x+.15, -11.95, -11.5, LOW, .06, "FLRU")
    box(B, -.22, .22, -12.3, -11.4, 3.62, 4.02, "FLRU", "light"); box(B, -.16, .16, -12.05, -11.4, 3.3, 3.64, "FLRU", "light")
    # sign in the gable
    y, z0, z1 = -12.12, .62, 2.02; G.beam((0, y, z0), (0, y, z1), (6.2, .14), strip="iron", up=Y)
    for z in (z0-.07, z1+.07): box(B, -3.24, 3.24, y-.11, y+.10, z-.08, z+.08, "FBLRTU", "light")
    for s in (-1, 1): box(B, s*3.08, s*3.24, y-.11, y+.10, z0, z1, "FBLR", "light"); box(B, s*2.0, s*2.24, y+.05, -11.45, .8, 1.04, "LRTU"); box(B, s*2.0, s*2.24, y+.05, -11.45, 1.7, 1.94, "LRTU")
    for s in (-1, 1):                                                  # two small lamps over the sign
        a, p = V(s*1.6, -11.5, 2.42), V(s*1.6, -12.30, 2.42); B.beam(a, p, (.06, .06), strip="iron", caps="1"); B.beam(p+Z*.03-X*.26, p+Z*.03+X*.26, (.20, .06), strip="iron"); W.beam(p-Z*.03-X*.22, p-Z*.03+X*.22, (.13, .07), strip="iron"); W.wire(p, a, V(s*1.6, -11.3, 2.42), V(0, -11.3, 2.42))
def weld(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(o.data); bm.free(); return o
for name, F in (("Body", B), ("Trim", T), ("Sign", G), ("Lamps", W), ("Cover", C)): part(name, [weld(F.obj(name))])
