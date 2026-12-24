# Deal_Ext_Harbour: harbour dealership outside in three stacking pieces round the game's room (14.56 x 22.40 m), after Maaz's picture and DEALERSHIP_EXTERIORS.md.
# V1 ground floor 5.32 | V2 upper floor 3.92 | V3 sawtooth roof with the sign. The middle of the room is the origin.
# Front (|x| < 6.45) and sides (y < -0.56) stay open: the game puts its glass there. Own small sheet: brick, brick in lamp light, steel, rivet plates, hazard stripes, metal roof.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriLamps"))
import kit
from kit import *
from math import hypot
SHEET = "Deal_Ext_Harbour_Sheet.png"; STRIP = {}; _t = 0                 # name: (top px, height px, metres across); all repeat sideways, the two brick strips also upwards
for _n, _h, _m in (("brick", 224, 4), ("lit", 224, 4), ("steel", 96, 4), ("plate", 64, 16), ("hazard", 64, 8), ("foot", 64, 4), ("roof", 96, 4), ("frame", 32, 4), ("iron", 32, 1)): STRIP[_n] = (_t, _h, _m); _t += _h
BH = 1.96                                                              # one brick strip: 8 courses; "lit": the same bricks with a lamp's light in the middle (3.0 m across)
def harbour_sheet():
    N = 1024; rgb, hgt, rgh = np.zeros((N, N, 3)), np.zeros((N, N)), np.full((N, N), .8)
    def soft(seed, h, gh, gw):                                          # soft patches 0..1, repeating both ways
        r = np.random.RandomState(seed).rand(gh, gw); y, x = np.arange(h)/h*gh, np.arange(N)/N*gw; i, j = y.astype(int), x.astype(int); a, b = y-i, x-j; a, b = (a*a*(3-2*a))[:, None], (b*b*(3-2*b))[None]
        k, l = (i+1) % gh, (j+1) % gw; return (r[i][:, j]*(1-b)+r[i][:, l]*b)*(1-a)+(r[k][:, j]*(1-b)+r[k][:, l]*b)*a
    def put(n, c, h, r): t, H, _ = STRIP[n]; s = slice(N-t-H, N-t); rgb[s], hgt[s], rgh[s] = c, h, r
    H = 224; y, x = np.meshgrid((np.arange(H)+.5)/28, (np.arange(N)+.5)/128, indexing="ij"); row = y.astype(int); xs = x+.5*(row % 2); col = xs.astype(int) % 8
    fy, fx = (y % 1)*28, (xs % 1)*128; d = np.minimum(np.minimum(fy, 28-fy), np.minimum(fx, 128-fx)); k = np.clip((d-1.2)/1.6, 0, 1); r = np.random.RandomState(4); tone = r.uniform(.80, 1.18, (8, 8))[row, col]; warm = r.uniform(-1, 1, (8, 8))[row, col]
    g = .5*soft(1, H, 40, 180)+.5*soft(2, H, 14, 50); br = np.array((.405, .200, .150))*(tone*(.82+.36*g)*(.86+.14*np.clip(d/6, 0, 1))*(1+.10*(fy > 22)))[..., None]*(1+warm[..., None]*np.array((.03, .10, .10)))
    br = br*k[..., None]+np.array((.15, .105, .09))*(1-k[..., None]); hb = .2+.55*k+.15*g*k; put("brick", br, hb, .88)
    gl = np.exp(-((x*.5-3.0)/.34)**2-((y/8*BH-.98)/.52)**2); put("lit", br+(np.array((1.0, .56, .22))*(.35+.9*br.mean(-1, keepdims=True)*2)-br)*(.72*gl)[..., None], hb, .88)
    H = 96; q = (np.arange(H)+.5)/H; gr = .5*soft(20, H, 24, 10)+.5*soft(30, H, 48, 20); e = np.clip(1-np.minimum(q, 1-q)/.06, 0, 1)[:, None]; st = np.array((.165, .168, .180)); put("steel", st*((.93+.14*gr)*(1+.22*e))[..., None], .5, .55)
    H = 64; y, x = np.meshgrid(np.arange(H)+.5, (np.arange(N)+.5) % 64, indexing="ij"); a, b = np.minimum(x, 64-x), np.minimum(y, 64-y); q = np.hypot(a-14, b-14); riv = np.clip((8.5-q)/1.5, 0, 1); rim = np.clip(1-np.minimum(a, b)/3, 0, 1); hi = np.clip(1-np.hypot(x % 32-(12 if 1 else 0), 0)/8, 0, 1)*0
    put("plate", np.array((.205, .208, .220))*(1+.30*rim+.55*riv-.45*np.clip(1-np.abs(q-10)/2, 0, 1))[..., None], .4+.5*riv, .5)
    y, x = np.meshgrid(np.arange(H)+.5, np.arange(N)+.5, indexing="ij"); s = np.abs(((x+y)/32) % 1-.5)*32; w = np.clip((s-7.4)/1.2, 0, 1)[..., None]; put("hazard", np.array((.86, .60, .09))*w+np.array((.10, .10, .105))*(1-w), .5, .6)
    x = x % 128; q = np.hypot(np.minimum(x, 128-x)-16, np.minimum(y, 64-y)-14); put("foot", np.array((.30, .30, .305))*((.9+.2*soft(50, H, 8, 80))*(1+.4*(q < 6)-.35*((q >= 6)&(q < 8.5))))[..., None], .4+.4*(q < 6), .7)
    H = 96; u = (np.arange(N)+.5)/N; f = (u*16) % 1; c = .5+.5*np.cos(2*pi*f); put("roof", np.array((.150, .162, .185))*(.66+.62*c[None]+.06*soft(70, H, 3, 60))[..., None], .2+.6*c[None], .5)
    put("frame", np.array((.50, .335, .20))*(.85+.3*soft(80, 32, 12, 24))[..., None], .5, .7); put("iron", np.array((.08, .078, .08))*(.9+.2*soft(81, 32, 4, 64))[..., None], .5, .5)
    maps(SHEET, np.dstack([rgb, np.ones((N, N))]), hgt, P["materials"]["sheet"], rough=rgh)
def S(n, a, b): t, h, m = STRIP[n]; e = 1.5; return (a/m, 1-(t+h-e-min(max(b, 0), 1)*(h-2*e))/1024)      # a: metres sideways, b: 0..1 up the strip
kit.S = S; harbour_sheet(); B, T, G, W, C = Faces(), Faces(), Faces(), Faces(), Faces()       # Body, Trim, Sign, Lamps, Cover
IX, IY, OX, OB = 7.31, 11.26, 7.79, 11.50                              # the free room inside, the outer faces
V = lambda *p: Vector(p); LOW = .011                                     # LOW: what stands in front of y = -11.50 starts this high, so that the lowest points are alike in front and behind (pivot = middle of the room)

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
# the four brick planes: point at t (sideways), z (up), d (out of the bricks), and the direction they face
PL = {"F": (lambda t, z, d=0: V(t, -11.60-d, z), -Y), "K": (lambda t, z, d=0: V(t, 11.36+d, z), Y), 1: (lambda t, z, d=0: V(7.66+d, t, z), X), -1: (lambda t, z, d=0: V(-7.66-d, t, z), -X)}
def brick(pl, t0, t1, z0, z1, lamp=None):
    """bricks from t0 to t1; lamp: its height, the light shows on the bricks round it"""
    f, n = PL[pl]; off = lamp-.98 if lamp else 0; u = (3.0 if lamp else 1.0)-(t0+t1)/2; cuts = sorted({z0, z1} | {z for z in (off+BH*k for k in range(-4, 5)) if z0+.01 < z < z1-.01})
    for a, b in zip(cuts, cuts[1:]):
        k = floor_((a+b)/2, off); r = "lit" if lamp and k == 0 else "brick"; va, vb = ((z-off)/BH-k for z in (a, b)); B.add([f(t0, a), f(t1, a), f(t1, b), f(t0, b)], [S(r, t+u, v) for t, v in ((t0, va), (t1, va), (t1, vb), (t0, vb))], n)
def floor_(z, off): return int((z-off)/BH+100)-100
def bar(pl, t0, z0, t1, z1, w, d, reg="steel", F=B):
    """flat steel bar lying on the bricks, middle line from (t0, z0) to (t1, z1): its face and both edges"""
    f, n = PL[pl]; L = hypot(t1-t0, z1-z0); h = (-(z1-z0)/L*w/2, (t1-t0)/L*w/2); F.n += 1; o = F.n*.61 % 4; q = lambda e, s, dd: f((t0, t1)[e]+h[0]*s, (z0, z1)[e]+h[1]*s, dd)
    F.add([q(0, -1, d), q(1, -1, d), q(1, 1, d), q(0, 1, d)], [S(reg, o+a, b) for a, b in ((0, 0), (L, 0), (L, 1), (0, 1))], n)
    for s in (-1, 1): F.add([q(0, s, 0), q(1, s, 0), q(1, s, d), q(0, s, d)], [S(reg, o+a, b) for a, b in ((0, .2), (L, .2), (L, .5), (0, .5))], (q(0, s, 0)-q(0, -s, 0)))
def cross(pl, t0, t1, z0, z1, w=.13, both=True, flip=1):
    if flip < 0: t0, t1 = t1, t0
    bar(pl, t0, z1, t1, z0, w, .07)
    if both: bar(pl, t0, z0, t1, z1, w, .05)
def plate(pl, t, z, h, d, F=B):
    """riveted plate on a joint"""
    f, n = PL[pl]; w = .16; h /= 2; F.add([f(t-w, z-h, d), f(t+w, z-h, d), f(t+w, z+h, d), f(t-w, z+h, d)], [S("plate", a, b) for a, b in ((.01, 0), (.99, 0), (.99, 1), (.01, 1))], n)
    for s in (-1, 1): F.add([f(t+w*s, z-h, d-.05), f(t+w*s, z-h, d), f(t+w*s, z+h, d), f(t+w*s, z+h, d-.05)], [S("steel", 0, .5)]*4, f(t+w*s, z)-f(t, z))
SP = (-.45, .74, 3.86, 6.98, 10.21, 11.38); KP = (0, 3.30, 6.66, 7.67)      # middle of the steel posts on the sides (y) and at the back (|x|)
def joints(z, h):
    for s in (-1, 1):
        for x in (6.60, 7.65): plate("F", s*x, z, h, .195)
        for y in (-11.5,)+SP: plate(s, min(y, 11.32), z, h, .185)
        for x in KP[1:]: plate("K", s*min(x, 7.62), z, h, .15)
    plate("K", 0, z, h, .15)
def steel(z0, z1, fl):
    """riveted steel beams all round; fl: heights of the flanges that stick out"""
    box(B, -7.81, 7.81, -11.76, -IY, max(z0, LOW), z1, "FBUTLR"); box(B, -7.81, 7.81, 11.28, 11.49, z0, z1, "BUTLR")
    for s in (-1, 1): o, i = out(s); box(B, s*IX, s*7.81, -11.40, 11.40, z0, z1, "TU"+i+o)
    for a in fl:
        box(T, -7.92, 7.92, -11.89, -11.60, a, a+.08, "FTULR")
        for s in (-1, 1): box(T, s*7.70, s*7.92, -11.80, 11.49, a, a+.08, "TUB"+out(s)[0])
def lamp(pl, t, z, inside):
    """caged orange harbour lamp on an iron arm, middle of the glass at z"""
    f, n = PL[pl]; p = f(t, z, .27); r = .165; ir = lambda a, h: S("iron", a, .5); c = (p.x, p.y)
    W.rev([(r, z-.27), (r, z+.23)], 6, c=c, uv=lambda a, h: (0, 0)); B.rev([(r+.03, z-.34), (r+.03, z-.25)], 6, c=c, uv=ir); B.rev([(r+.07, z+.21), (.04, z+.44)], 6, c=c, uv=ir)
    B.add([(p.x+(r+.03)*cos(pi*k/3), p.y+(r+.03)*sin(pi*k/3), z-.34) for k in range(6)], [S("iron", 0, .5)]*6, -Z); B.add([(p.x+(r+.07)*cos(pi*k/3), p.y+(r+.07)*sin(pi*k/3), z+.21) for k in range(6)], [S("iron", 0, .5)]*6, -Z)
    for k in range(6):                                                   # cage bars
        a = V(cos(pi*k/3), sin(pi*k/3), 0)
        if a.dot(n) < -.3: continue
        e, m = Z.cross(a)*.019, p+a*(r+.022); B.add([m-e-Z*.27, m+e-Z*.27, m+e+Z*.23, m-e+Z*.23], [S("iron", 0, .5)]*4, a)
    q, e = n.cross(Z)*.035, p-n*.33                                        # arm to the wall
    for s in (-1, 1): B.add([p+q*s+Z*.20, e+q*s+Z*.20, e+q*s+Z*.30, p+q*s+Z*.30], [S("iron", 0, .5)]*4, q*s)
    B.add([p+q+Z*.30, p-q+Z*.30, e-q+Z*.30, e+q+Z*.30], [S("iron", 0, .5)]*4, Z); B.wire(p-Z*.35, p+Z*.42); B.wire(p+n*(r+.01)+Z*.22, p-n*.31+Z*.25); W.wire(p+Z*.1, p-n*.35+Z*.25, inside)
HX, HY = 2.0, (3.32, 8.44)                                             # the game's escalators come up here (|x|, y)
def cover(z, up, hole):
    """steel plate deck over a floor: underside at z, top at `up` (None: underside only); hole: leave the escalators' opening free"""
    ys = [-IY-.06, -7.6, -3.9, -.3, HY[0], HY[1], 11.40]
    for y0, y1 in zip(ys, ys[1:]):
        for x0, x1 in ((-7.52, -HX), (HX, 7.52)) if hole and y0 == HY[0] else ((-7.52, 7.52),):
            for h, d in ((z, -Z), (up, Z)):
                if h is not None: C.add([V(x0, y0, h), V(x1, y0, h), V(x1, y1, h), V(x0, y1, h)], [S("steel", x, b) for x, b in ((x0, 0), (x1, 0), (x1, 1), (x0, 1))], d)
    if hole: box(C, -HX, HX, HY[0], HY[0]+.001, z, up, "B"); box(C, -HX, HX, HY[1]-.001, HY[1], z, up, "F"); box(C, -HX, -HX+.001, *HY, z, up, "R"); box(C, HX-.001, HX, *HY, z, up, "L")
def storey(z1, zb, zg, w0, z0=0):
    """one floor from w0 up: brick pillars between steel posts, brick walls behind with braces, beams at the top (zb..z1), lamps at zg"""
    q = {}
    for s in (-1, 1):
        o, i = out(s)
        box(B, s*6.45, s*6.75, -11.73, -IY, LOW, zb, "F"+i+o); box(B, s*7.50, s*OX, -11.73, -IY, LOW, zb, "F"+i+o); brick("F", *sorted((s*6.75, s*7.50)), w0, zb, zg)
        B.add([V(s*6.45, -IY, LOW), V(s*OX, -IY, LOW), V(s*OX, -IY, zb), V(s*6.45, -IY, zb)], [S("steel", a, b) for a, b in ((0, .1), (1.3, .1), (1.3, .9), (0, .9))], Y)
        B.add([V(s*IX, -.56, z0), V(s*OX, -.56, z0), V(s*OX, -.56, zb), V(s*IX, -.56, zb)], [S("steel", a, b) for a, b in ((0, .1), (.5, .1), (.5, .9), (0, .9))], -Y)
        for y in SP: bar(s, y, z0, y, zb, .24 if y > 11 else .22, .13)
        for a, b, l in ((-.34, .63, zg), (.85, 3.75, 0), (3.97, 6.87, 0), (7.09, 10.10, 0), (10.32, 11.26, zg)): brick(s, a, b, w0, zb, l or None)
        for a, b in ((.85, 3.75), (7.09, 10.10)): cross(s, a, b, w0, zb)
        for x in KP[1:]: bar("K", s*x, z0, s*x, zb, .24 if x > 7 else .22, .12)
        for a, b in ((.11, 3.19), (3.41, 6.55), (6.77, 7.55)): brick("K", *sorted((s*a, s*b)), w0, zb)
        cross("K", s*6.55, s*3.41, w0, zb, both=False)
        k = z1-.12; q[s] = [V(s*7.125, -11.5, k), V(s*7.55, -11.3, k), V(s*7.55, .145, k), V(s*7.55, 10.79, k)]
        lamp("F", s*7.125, zg, q[s][0]); lamp(s, .145, zg, q[s][2]); lamp(s, 10.79, zg, q[s][3]); W.wire(*q[s])
    bar("K", 0, z0, 0, zb, .22, .12); W.wire(q[-1][0], q[1][0]); steel(zb, z1, (zb,)); joints((zb+z1)/2+.04, z1-zb-.10); cover(z1-.26, z1-.02, True)      # inside the 0.28 m the game's own floor slab takes

if VARIANT == 1:
    ZG = 4.36; storey(5.32, 4.90, ZG, .30)
    def foot(pl, t0, t1, d, z0, reg="hazard"):                           # striped steel shoe round the foot of a post
        f, n = PL[pl]; t0, t1 = sorted((t0, t1)); B.add([f(t0, z0, d), f(t1, z0, d), f(t1, .52, d), f(t0, .52, d)], [S(reg, t-t0, v) for t, v in ((t0, 0), (t1, 0), (t1, 1), (t0, 1))], n)
        B.add([f(t0, .52, d), f(t1, .52, d), f(t1, .52, 0), f(t0, .52, 0)], [S("steel", 0, .5)]*4, Z)
        for t, m in ((t0, -1), (t1, 1)): B.add([f(t, z0, 0), f(t, z0, d), f(t, .52, d), f(t, .52, 0)], [S("steel", 0, .5)]*4, f(t+m, 0)-f(t, 0))
    for s in (-1, 1):
        for a, b in ((6.43, 6.77), (7.48, 7.83)): foot("F", s*a, s*b, .16, LOW)
        foot("F", s*6.77, s*7.48, .09, LOW, "foot"); foot(s, -11.745, -IY, .17, LOW)
        for a, b in ((-.58, -.32), (.61, .87), (10.08, 10.34), (11.24, 11.495)): foot(s, a, b, .17, 0)
        for a, b in ((-.32, .61), (10.34, 11.24)): foot(s, a, b, .09, 0, "foot")
        foot("K", s*7.52, s*7.83, .15, 0); foot("K", s*6.53, s*6.79, .15, 0); foot("K", s*6.79, s*7.52, .09, 0, "foot")
        bar(s, .85, .15, 10.1, .15, .30, .16); bar("K", s*.0, .15, s*6.55, .15, .30, .14)
        for pl, a, b in (("F", s*6.75, s*7.50), (s, -.34, .63), (s, 10.32, 11.26), ("K", s*6.77, s*7.55)): cross(pl, *sorted((a, b)), .52, 3.04, .10); bar(pl, *sum(((t, 3.18) for t in sorted((a, b))), ()), .28, .10)
        B.add([V(s*6.455, -11.725, LOW), V(s*7.785, -11.725, LOW), V(s*7.785, -OB, 0), V(s*6.455, -OB, 0)], [S("iron", 0, .5)]*4, -Z)      # lowest point in front
        box(T, s*1.265, s*1.46, -11.70, -IY, LOW, 4.92, "FBLR")          # door posts up to the beam
    box(T, -1.46, 1.46, -11.74, -IY, 3.38, 3.62, "FBLRTU"); box(T, -1.17, 1.17, -11.62, -11.52, 3.60, 4.20, "FBLRT")
    G.beam((0, -11.66, 3.70), (0, -11.66, 4.14), (2.1, .08), strip="iron", up=Y)
if VARIANT == 2:
    storey(3.92, 3.62, 2.02, .40); steel(0, .42, (.34,)); joints(.17, .28); box(B, -7.75, 7.75, -OB, -11.3, 0, .06, "F")      # the last box closes the hair gap to the piece below
    for s in (-1, 1): box(B, s*7.4, s*7.7, -OB, OB-.02, 0, .02, "FB")
    G.beam((0, -11.77, .07), (0, -11.77, .27), (1.0, .06), strip="iron", up=Y)
if VARIANT == 3:
    ZV, ZP, X0, X1 = 1.25, 3.20, -7.60, 6.90; w = (X1-X0)/3; YF, YK = -11.66, 11.44      # valleys, peaks, the three teeth
    steel(0, .38, (.30,)); joints(.15, .24); box(B, -7.75, 7.75, -OB, -11.3, 0, .06, "F")
    for s in (-1, 1): box(B, s*7.4, s*7.7, -OB, OB-.02, 0, .02, "FB")
    for s in (-1, 1):                                                  # low brick walls on the sides, steel edge on top
        o, i = out(s); brick(s, -11.6, 11.40, .38, ZV); box(B, s*7.52, s*7.84, -11.78, 11.49, ZV-.04, ZV+.12, "FBTU"+o+i)
        for y in (-11.5,)+SP: bar(s, min(y, 11.36), .38, min(y, 11.36), ZV, .24, .13)
    for pl, d in (("F", .13), ("K", .11)):
        f, n = PL[pl]; brick(pl, -OX, OX, .38, ZV)
        for x in (-7.66, 7.66): bar(pl, x, .38, x, ZV, .26, d)
        for k in range(3):
            a, b = X0+k*w, X0+(k+1)*w; B.add([f(a, ZV), f(b, ZV), f(b, ZP)], [S("brick", a+1, 0), S("brick", b+1, 0), S("brick", b+1, (ZP-ZV)/BH)], n)
            bar(pl, a, ZV-.11, b, ZP-.11, .24, d+.01, F=T); bar(pl, b-.12, .38, b-.12, ZP+.08, .24, d, F=T); plate(pl, b-.14, ZP-.20, .30, d+.05, T)
    for k in range(3):
        a, b = X0+k*w, X0+(k+1)*w
        T.add([V(a, YF, ZV), V(b, YF, ZP), V(b, YK, ZP), V(a, YK, ZV)], [S("roof", y, v) for y, v in ((YF, 0), (YF, 1), (YK, 1), (YK, 0))], V(-1, 0, 2))
        T.add([V(b, YF, ZV-.1), V(b, YK, ZV-.1), V(b, YK, ZP), V(b, YF, ZP)], [S("roof", y, v) for y, v in ((YF, 0), (YK, 0), (YK, .8), (YF, .8))], X); box(T, b-.16, b+.08, YF-.05, YK+.03, ZP-.08, ZP+.10, "FBTULR")
        for y in (-7.2, -2.7, 1.8, 6.3): box(T, b-.01, b+.07, y-.09, y+.09, ZV, ZP, "FBR")      # steel ribs on the upright sides
    T.add([V(X1, YF, ZV), V(7.6, YF, ZV), V(7.6, YK, ZV), V(X1, YK, ZV)], [S("roof", y, v) for y, v in ((YF, 0), (YF, .3), (YK, .3), (YK, 0))], Z)
    cover(.02, None, False)                                            # ceiling under the roof
    # sign in front of the teeth, bronze frame
    y, z0, z1 = -11.92, .44, 1.94; G.beam((0, y, z0), (0, y, z1), (6.4, .14), strip="iron", up=Y)
    for z in (z0-.05, z1+.05): box(B, -3.31, 3.31, y-.11, -11.58, z-.06, z+.06, "FBLRTU", "frame")
    for s in (-1, 1): box(B, s*3.18, s*3.31, y-.11, -11.58, z0, z1, "FBLR", "frame")
    for s in (-1, 1):                                                  # two small lamps on the sign's top edge
        a, p = V(s*1.6, -11.80, 2.34), V(s*1.6, -12.24, 2.34); B.beam(V(s*1.6, -11.80, 1.95), a+Z*.03, (.06, .06), strip="iron"); B.beam(a, p, (.06, .06), strip="iron", caps="1"); B.beam(p+Z*.03-X*.26, p+Z*.03+X*.26, (.20, .06), strip="iron"); W.beam(p-Z*.03-X*.22, p-Z*.03+X*.22, (.13, .07), strip="iron"); W.wire(p, a, V(s*1.6, -11.80, 1.9), V(0, -11.80, 1.9))
def weld(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(o.data); bm.free(); return o
for name, F in (("Body", B), ("Trim", T), ("Sign", G), ("Lamps", W), ("Cover", C)): part(name, [weld(F.obj(name))])
