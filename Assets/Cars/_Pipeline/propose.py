# Proposes car.json for a new car: blender -b <Car>_raw.blend --python propose.py -- <car folder> <check sheet folder>      Cuts nothing.
# Looks at the fitted body from five sides (5 mm grid), takes the dark lines in the paint (texture and creases) and follows them with cheapest paths:
# a path over a drawn line costs almost nothing, over plain paint a lot. The share of a path that lies on a drawn line is its "sure" value on the sheet.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import heapq
from mathutils.bvhtree import BVHTree
opt = lambda n: (ARG[ARG.index(n)+1:]+[""])[0] if n in ARG else None; DOORS, TAIL, GLASS_HATCH, COVER, LEFT = opt("--doors"), opt("--tail-colour"), "--glass-hatch" in ARG, "--engine-cover" in ARG, "--mirror-lines" in ARG          # the owner's hints; without them nothing changes
TINT = {"brown-orange": lambda c: (c[..., 0]-c[..., 1] > .04) & (c[..., 0]-c[..., 2] > .07), "smoked": lambda c: np.ptp(c, axis=2) < .15}                                             # lamp colours that are not red
if DOORS not in (None, "2") or TAIL not in (None, *TINT) or {a for a in ARG if a.startswith("--")}-{"--doors", "--tail-colour", "--glass-hatch", "--engine-cover", "--mirror-lines"}: raise SystemExit("STOP: the switches are --doors, --tail-colour, --glass-hatch, --engine-cover and --mirror-lines; --doors takes 2, --tail-colour takes "+" or ".join(TINT))
H, ST, S = .005, .28, bpy.context.scene; NOTE = []; SURE = {}
def note(t): NOTE.append(t); print("SEAM", t)
r3 = lambda p: [[round(float(a), 3), round(float(b), 3)] for a, b in p]
# ---- fit: wheels onto the chassis ----
co, tri, uv = arr(bpy.data.objects["HP_Body"].data); T = load_tex(source("*_texture.png")); W = {k: np.array(v) for k, v in json.loads(S["wheels"]).items()}
yf, yr, zc = (W["FL"][1]+W["FR"][1])/2, (W["RL"][1]+W["RR"][1])/2, np.mean([w[2] for w in W.values()]); k = 2.8/(yf-yr); lo, hi = co.min(0), co.max(0)
FIT = {"x": k, "y": [[float(lo[1]), max(-1.4-(yr-lo[1])*k, -2.31)], [float(yr), -1.4], [float(yf), 1.4], [float(hi[1]), min(1.4+(hi[1]-yf)*k, 2.31)]], "z": [float(-zc), float(k)]}
# ---- paint: the colour that covers most of the body ----
q = np.cross(co[tri[:, 1]]-co[tri[:, 0]], co[tri[:, 2]]-co[tri[:, 0]]); ar = np.linalg.norm(q, axis=1)/2; fc = sample(T, uv.mean(1)); b = (fc*12).astype(int)@[169, 13, 1]; light = fc.max(1) > .25
PAINT = np.median(fc[b == np.argmax(np.bincount(b[light], ar[light]))], 0); sat = np.ptp(PAINT)/PAINT.max(); NEUTRAL = sat < .35
PW = np.ones(3)/3 if NEUTRAL else np.eye(3)[PAINT.argmax()]-np.eye(3)[PAINT.argmin()]; PT = .5*PAINT.mean() if NEUTRAL else .443*np.ptp(PAINT)
BLACK = np.median(fc[(fc.max(1) < .2) & (fc.max(1) > .04)], 0); RED = not NEUTRAL and PAINT.argmax() == 0 and PAINT[1] < .45
pv = co[tri[fc@PW > PT]].reshape(-1, 3); z = (pv[:, 2]-zc)*k; w_ = np.percentile(abs(pv[(z < .55), 0]), 99.99); FIT["x"] = float(np.clip(7.15*ST/2/w_, .92*k, 1.08*k))
if w_*FIT["x"] > 3.6*ST: note("CHECK the body stays wider than 7.2 studs")
P = fit(co, FIT); bv = BVHTree.FromPolygons(P.tolist(), tri.tolist()); Y0, Y1, ZT = P[:, 1].min(), P[:, 1].max(), P[:, 2].max()
# ---- five views ----
def view(u, v, d, org, a0, na, b0, nb):
    """grid over axis u (first index) and v: texture colour, normal, position of what is seen when looking along d"""
    IM, N, X = np.zeros((na, nb, 3)), np.zeros((na, nb, 3)), np.full((na, nb, 3), np.nan); F = -np.ones((na, nb), int); o = [0., 0., 0.]; o[3-u-v] = org
    for i in range(na):
        o[u] = a0+(i+.5)*H
        for j in range(nb):
            o[v] = b0+(j+.5)*H; l, n, f, _ = bv.ray_cast(o, d)
            if l is not None: F[i, j] = f; X[i, j] = l; N[i, j] = n
    m = F >= 0; t = P[tri[F[m]]]; e1, e2, p = t[:, 1]-t[:, 0], t[:, 2]-t[:, 0], X[m]-t[:, 0]; dt = lambda a, b: (a*b).sum(1); d00, d01, d11, d20, d21 = dt(e1, e1), dt(e1, e2), dt(e2, e2), dt(p, e1), dt(p, e2)
    den = d00*d11-d01**2+1e-20; v_, w = (d11*d20-d01*d21)/den, (d00*d21-d01*d20)/den; IM[m] = sample(T, (np.stack([1-v_-w, v_, w], 1)[:, :, None]*uv[F[m]]).sum(1)); return IM, N, X, m
NZ = int((ZT+.35)/H)+3; G = {"left": (view(1, 2, (1, 0, 0), -3, -2.4, 960, -.35, NZ), -2.4, -.35), "right": (view(1, 2, (-1, 0, 0), 3, -2.4, 960, -.35, NZ), -2.4, -.35), "rear": (view(0, 2, (0, 1, 0), -4, -1.1, 440, -.35, NZ), -1.1, -.35),
     "front": (view(0, 2, (0, -1, 0), 4, -1.1, 440, -.35, NZ), -1.1, -.35), "top": (view(1, 0, (0, 0, -1), 3, -2.4, 960, -1.1, 440), -2.4, -1.1)}
# ---- grid tools (numpy only) ----
def roll(a, i, j, fill):
    o = np.full_like(a, fill); n, m = a.shape; o[max(i, 0):n+min(i, 0), max(j, 0):m+min(j, 0)] = a[max(-i, 0):n+min(-i, 0), max(-j, 0):m+min(-j, 0)]; return o
def grow(a, r, f=np.maximum):
    for ax in (0, 1): a = f.reduce([roll(a, i*(ax == 0), i*(ax == 1), a.dtype.type(0) if f is np.maximum else a.dtype.type(1)) for i in range(-r, r+1)])
    return a
shrink = lambda a, r: grow(a, r, np.minimum)
def label(m):
    """connected regions (8 neighbours), biggest first: list of index arrays"""
    left = set(map(tuple, np.argwhere(m))); out = []
    while left:
        s = [left.pop()]; c = []
        while s:
            p = s.pop(); c.append(p)
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    q = (p[0]+i, p[1]+j)
                    if q in left: left.remove(q); s.append(q)
        out.append(np.array(c))
    return sorted(out, key=len, reverse=True)
def path(cost, src, dst):
    """cheapest way over the grid from any src cell to any dst cell (inf = closed)"""
    D = np.full(cost.shape, np.inf); prev = {}; h = []
    for p in map(tuple, np.argwhere(src & np.isfinite(cost))): D[p] = 0; h.append((0., p))
    heapq.heapify(h)
    while h:
        d, p = heapq.heappop(h)
        if d > D[p]: continue
        if dst[p]:
            r = [p]
            while r[-1] in prev: r.append(prev[r[-1]])
            return np.array(r[::-1])
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                q = (p[0]+i, p[1]+j)
                if (i or j) and 0 <= q[0] < cost.shape[0] and 0 <= q[1] < cost.shape[1]:
                    e = d+cost[q]*(1.414 if i and j else 1)
                    if e < D[q]: D[q] = e; prev[q] = p; heapq.heappush(h, (e, q))
    return None
def simple(p, tol=.004):
    """smooth, then as few points as possible"""
    p = np.array(p, float); n = len(p)
    if n > 12: q = np.pad(p, ((4, 4), (0, 0)), "edge"); q[:4] = 2*p[0]-p[4:0:-1]; q[-4:] = 2*p[-1]-p[-2:-6:-1]; p = np.stack([np.convolve(q[:, c], np.ones(9)/9, "valid") for c in (0, 1)], 1)
    keep, st = {0, n-1}, [(0, n-1)]
    while st:
        i, j = st.pop()
        if j-i < 2: continue
        d = p[j]-p[i]; w = p[i+1:j]-p[i]; t = np.clip(w@d/(d@d+1e-12), 0, 1); e = np.linalg.norm(w-t[:, None]*d, axis=1); m = int(e.argmax())
        if e[m] > tol: keep.add(i+1+m); st += [(i, i+1+m), (i+1+m, j)]
    return p[sorted(keep)]
def toll(L, free): q = np.clip(L/.3, 0, 1); return np.where(free, 1-.95*np.maximum(q, .7*grow(q, 1)), np.inf)                  # faint lines count nearly as much as strong ones
class V:
    """one view: masks, the line map, and grid <-> metres"""
    def __init__(s, n):
        (s.im, s.N, s.X, s.hit), s.a0, s.b0 = G[n]; s.n = n; s.paint = s.hit & (s.im@PW > PT); np_ = s.hit & ~s.paint
        s.solid = grow(shrink(np_.astype(float), 2), 2) > 0                                      # wider than 2 cm = real glass, trim or lamp, not a line
        main = np.zeros_like(s.hit); l = label(s.paint); main[tuple(l[0].T)] = True; s.main = main
        b = np.where(s.hit & ~s.solid, np.clip(s.im[..., PAINT.argmax()]/PAINT.max(), 0, 1), 1.); dark = shrink(grow(b, 3), 3)-b; c = np.zeros_like(b)
        for i, j in ((2, 0), (0, 2)): c = np.maximum(c, np.clip((1-(roll(s.N[..., 0], i, j, 0)*roll(s.N[..., 0], -i, -j, 0)+roll(s.N[..., 1], i, j, 0)*roll(s.N[..., 1], -i, -j, 0)+roll(s.N[..., 2], i, j, 0)*roll(s.N[..., 2], -i, -j, 0))-.12)/.4, 0, 1))
        near = grow((s.solid | ~s.hit).astype(float), 2) > 0; s.L = np.clip(dark/.35, 0, 1); s.L = np.maximum(s.L, .5*c)*np.where(near, .25, 1); s.L[s.solid | ~s.hit] = 0
        s.cost = toll(s.L, s.hit & ~s.solid)
    A = property(lambda s: s.a0+(np.arange(s.im.shape[0])+.5)*H); B = property(lambda s: s.b0+(np.arange(s.im.shape[1])+.5)*H)
    def box(s, a0, a1, b0, b1): return ((s.A > a0) & (s.A < a1))[:, None] & ((s.B > b0) & (s.B < b1))[None]
    def xy(s, p): return np.stack([s.A[p[:, 0]], s.B[p[:, 1]]], 1)
    def sure(s, p): return float((grow(s.L, 1)[tuple(np.array(p).T)] > .25).mean())
O = {n: V(n) for n in G}
def follow(name, o, src, dst, cost=None, weak=.45):
    """path in view o -> metres; notes how much of it lies on a drawn line"""
    c = path(o.cost if cost is None else cost, src, dst)
    if c is None: raise SystemExit("STOP: no way found for "+name)
    SURE[name] = o.sure(c)
    if SURE[name] < weak: note("CHECK %s: hardly a drawn line there (%.0f %%), straight guess" % (name, 100*SURE[name]))
    return c
cells = lambda o, p: (lambda m: (m.__setitem__(tuple(np.array(p).T), True), m)[1])(np.zeros(o.hit.shape, bool))
# ---- side windows, belt line, doors ----
def coupe(o, zb):
    """(front, back) y of one long door: two clear upright lines far apart and none where the line between two doors would be; else None"""
    j = (o.B > .05) & (o.B < zb-.08); up = (grow(o.L, 4)[:, j] > .25).mean(1); best = lambda a, b: max((up[i], o.A[i]) for i in np.where((o.A > a) & (o.A < b))[0]); f, m, b = best(.2, .9), best(-.42, .15), best(-1., -.45)
    if DOORS: return f[1], f[1]-.6                                     # said to be one long door: sure of the front edge only, the back edge may curve into the sill
    return (f[1], b[1]) if min(f[0], b[0]) > .75 and m[0] < .6 else None
DOOR = {"front": {}, "mid": {}, "rear": {}}; EX = {}; ONE = []
for n, s in (("left", "L"), ("right", "R")):
    o = O["left" if LEFT else n]                                       # --mirror-lines: the right side takes the lines of the left one (both views have the same grid)
    reg = [c for c in label(o.solid & (abs(o.N[..., 0]) > .4) & o.box(-1.9, 1.3, .35, ZT)) if o.B[c[:, 1]].mean() > .45]
    if not reg: raise SystemExit("STOP: no side windows found ("+n+")")
    dlo = cells(o, reg[0]); ys = np.where(dlo.any(1))[0]; belt = np.array([o.B[np.argmax(dlo[i])] for i in ys]); BELT = lambda y, a=o.A[ys], b=belt: np.interp(y, a, b); zb = float(np.median(belt[(o.A[ys] > -.9) & (o.A[ys] < .3)])); rim = grow(dlo.astype(float), 3) > 0
    rim &= ~o.solid & o.hit & (o.B < zb+.06)[None]
    one = coupe(o, zb); ONE.append(one is not None); y0_, y1_ = (round(one[1]+.03, 2), round(one[0]-.03, 2)) if one else (-.35, .74)
    L_ = {}                                                            # door bottom: the highest clear line along the sill (the lines under it are creases)
    for z in np.arange(-.2, .13, .02):
        c = path(np.where(o.box(y0_-.01, y1_+.01, z-.03, z+.03), o.cost, np.inf), o.box(y1_, y1_+.005, -1, 1), o.box(y0_-.005, y0_, -1, 1))
        if c is not None: L_[z] = float(np.clip(grow(o.L, 1)[tuple(c.T)]/.3, 0, 1).mean())
    z = max(k for k in L_ if L_[k] > .8*max(L_.values())); sill = follow("sill line "+s, o, o.box(y1_, y1_+.005, -1, 1), o.box(y0_-.005, y0_, -1, 1), np.where(o.box(y0_-.01, y1_+.01, z-.03, z+.03), o.cost, np.inf)); z_ = o.xy(sill); zs_ = np.interp(o.A, z_[::-1, 0], z_[::-1, 1])
    SURE.setdefault("sill", 1)
    if one:                                                            # the door may start ahead of the window, at the foot of the windscreen
        F = follow("front door, front edge "+s, o, o.hit & ~o.solid & o.box(one[0]-.2, one[0]+.12, zb-.03, zb+.01), cells(o, sill[:1]))
        if DOORS: M = follow("between the doors "+s, o, rim & o.box(-1.2, one[0]-.9, -1, 2), cells(o, sill[:1]), np.where(o.box(-9, y1_+.01, z-.03, z+.04) | o.box(-9, y1_-.1, z, 9), o.cost, np.inf))[:-1]      # down the curve and along the sill to the front edge, but not along that edge
        else: M = follow("between the doors "+s, o, rim & o.box(one[1]-.15, one[1]+.15, -1, 2), cells(o, sill[-1:]))
        DOOR["front"][s], DOOR["mid"][s] = simple(o.xy(F)), simple(o.xy(M)); EX[s] = (O[n], dlo, BELT, zb, M, None); continue
    M = follow("between the doors "+s, o, rim & o.box(-.7, .1, -1, 2), cells(o, sill) & o.box(-.7, .1, -1, 2)); my = o.A[M[:, 0]]; shut = lambda m: np.where((m[:, None] & (o.B > z_[:, 1].max()+.02)[None]) | (o.B[None] < zs_[:, None]-.012), np.inf, o.cost)         # the other door lines may not use this one
    F = follow("front door, front edge "+s, o, rim & o.box(.4, 1.2, -1, 2), cells(o, sill[:1]), shut(o.A < my.max()+.2)); R = follow("rear door, back edge "+s, o, rim & o.box(-1.6, -.8, -1, 2), cells(o, sill[-1:]), shut(o.A > my.min()-.15))
    DOOR["front"][s], DOOR["mid"][s], DOOR["rear"][s] = simple(o.xy(F)), simple(o.xy(M)), simple(o.xy(R))[::-1]; EX[s] = (O[n], dlo, BELT, zb, M, R)
if LEFT: note("the right side's windows and door lines are the left side's, mirrored")
if ONE[0] != ONE[1]: raise SystemExit("STOP: one side looks like a two-door car, the other does not")
four = not ONE[0] and SURE["rear door, back edge L"]+SURE["rear door, back edge R"] > .9; note("doors: %d (change \"doors\" if that is wrong: no \"rear\" = two doors)" % (4 if four else 2))
o, dlo, BELT, zb, M, R = EX["L"]; mt, rt, ft = DOOR["mid"]["L"][0], None if ONE[0] else DOOR["rear"]["L"][-1], DOOR["front"]["L"][0]
# glass or black trim: the glass is what lies in the middle of the panes
g = o.im[..., 1]; deep, edge = shrink(dlo.astype(float), 12) > 0, dlo & ~(shrink(dlo.astype(float), 4) > 0); gg, gt = np.median(g[deep]), np.median(g[edge]); tone = float(gt+.15*(gg-gt)); pane = dlo & ((g > (gg+gt)/2) == (gg > gt))
if abs(gg-gt) < .015: note("CHECK glass and black trim have almost the same tone: look at the window frames after the build")
pane = shrink(grow(pane.astype(float), 2), 3) > 0; pc = np.where(dlo, np.where(pane, 12., 1+sum(1.5*(grow(pane.astype(float), r) > 0) for r in (2, 4, 6, 8, 10))), np.where(o.hit, 3., 4.)); top = np.array([o.B[max(np.where(r)[0])] if r.any() else 9 for r in dlo])
def pillar(y0, a, b):
    i = int(np.argmin(abs(o.A-y0))); j = int(np.argmin(abs(o.B-(BELT(y0)+.02)))); src = np.zeros_like(dlo); src[i-2:i+3, j-1:j+2] = True
    c = path(np.where(o.box(y0+a, y0+b, -1, 9), pc, np.inf), src, (o.B[None] > top[:, None]+.03) & dlo.any(1)[:, None]); q = simple(o.xy(c), .012); q[-1, 1] += .08; return q[1:]
DOOR["pillar"] = pillar(mt[0], -.25, .15); up = [i for i in range(len(top)) if dlo[i].any()]; zs = np.arange(zb+.07, np.max(top[up])-.01, .03)
fr = np.array([[o.A[np.where(dlo[:, int((z-o.b0)/H)])[0].max()]+.09, z] for z in zs]); DOOR["window_front"] = np.r_[[[fr[-1, 0], zs[-1]+.10]], simple(fr, .02)[::-1]]
DOOR["belt_front"] = [[y, max(BELT(y), zb)+.04] for y in (mt[0]-.01, ft[0]-.3, ft[0]-.1)]
if four: DOOR["window_rear"] = pillar(rt[0]+.03, -.05, .35); DOOR["belt_rear"] = [[y, BELT(y)+.045] for y in (rt[0]+.02, rt[0]+.12, mt[0]-.01)]
else: del DOOR["rear"]
fo = O["front"]; half = np.nanmax(np.where(o.paint & (abs(o.B-zb+.03) < .02)[None] & o.box(-.3, .6, -1, 9), abs(o.X[..., 0]), np.nan)); mir = P[(abs(P[:, 0]) > half+.04) & (P[:, 2] > zb-.07) & (P[:, 1] > 0) & (P[:, 1] < 1.2)]
if len(mir): DOOR["mirror"] = {"y": [round(float(np.percentile(mir[:, 1], 1)-.04), 3), round(float(mir[:, 1].max()+.02), 3)], "z": [round(float(mir[:, 2].min()-.02), 3), round(float(mir[:, 2].max()+.02), 3)], "x": round(float(half-.01), 3)}
# owner rule: mirrors are body colour and part of the doors' paint (README: mirrors). Inner limit = the body's side just behind the mirror, a little farther out
MIRROR = {}
if len(mir):
    (y0, y1), (z0, z1) = DOOR["mirror"]["y"], DOOR["mirror"]["z"]; behind = (o.A > y0-.06) & (o.A < y0+.02); line_ = []
    for z in np.arange(z0, z1+.02, .02):
        x = np.where(o.hit & behind[:, None] & (abs(o.B-z) < .012)[None], abs(o.X[..., 0]), 0).max()
        if x: line_.append([round(float(z), 3), round(float(min(x+.012, line_[-1][1] if line_ else 9)), 3)])
    if line_: MIRROR = {"mirrors": {"y": [round(y0-.01, 3), round(y1+.02, 3)], "z": [z0, round(z1+.02, 3)], "x": line_}}
if not MIRROR: note("CHECK no side mirrors found: add \"mirrors\" to car.json by hand, they must be part of the doors' paint")
# ---- lamps ----
LAMPS = {}; OUT3 = {}
def outline(p):
    """convex hull of points (|x|, z)"""
    p = sorted(set(map(tuple, np.round(p, 3)))); h = []
    for q in (p, p[::-1]):
        b = []
        for c in q:
            while len(b) > 1 and (b[-1][0]-b[-2][0])*(c[1]-b[-2][1])-(b[-1][1]-b[-2][1])*(c[0]-b[-2][0]) <= 0: b.pop()
            b.append(c)
        h += b[:-1]
    if TAIL: h = [np.add(a, np.subtract(b, a)*f) for a, b in zip(h, h[1:]+h[:1]) for f in np.arange(0, 1, .004/max(np.hypot(*np.subtract(b, a)), .004))]      # evenly spaced, so smoothing keeps the corners
    return simple(np.array(h+h[:1]), .006)[:-1]
for nm, v, sg, hidden in (("head", "front", 1, NEUTRAL), ("tail", "rear", -1, RED and not TAIL)):
    for hidden in dict.fromkeys((hidden, hidden or NEUTRAL)):          # no lamp by its colour on a grey car: look for framed islands
        pts = []
        for w in (v, "left", "right"):
            q = O[w]; c = q.im; m = q.hit & (abs(q.X[..., 0]) > (.3 if sg > 0 else .22)) & (q.X[..., 1]*sg > 1.5) & (q.X[..., 2] > (.1 if sg > 0 else .3)) & (q.X[..., 2] < .95)
            if hidden: m &= q.paint & ~q.main                             # same colour as the paint: look for islands inside a dark frame
            else: m &= (~q.paint & q.solid & (c.mean(2) > .17) & (c@PW < .12)) if sg > 0 else (~q.paint & (TINT[TAIL](c) if TAIL else c[..., 0]-c[..., 1] > .28))
            if TAIL == "smoked" and sg < 0: m &= q.solid & (q.X[..., 1] < Y0+.35)      # grey like the window and the shadows: only solid panels at the very back
            l = label(m)
            if hidden:
                for a in l: c_ = cells(q, a); g_ = (grow(c_.astype(float), 3) > 0) & ~(grow(c_.astype(float), 1) > 0); m[tuple(a.T)] &= (q.solid | ~q.paint)[g_].mean() > .8
                l = label(m)
            pts += [q.X[tuple(a.T)] for a in l if len(a) > 40]
        if pts: break
    pts = [p for p in pts if len(p) > .25*max(map(len, pts))]
    if not pts:
        note("CHECK %slamps: not found, this box is a guess" % nm); pts = [np.array([[x, 2.1*sg, z] for x in (.5, .85) for z in ((.25, .42) if sg > 0 else (.5, .65))])]; hidden = True
    p = np.concatenate(pts); ax = abs(p[:, 0]); a, b = np.percentile(ax, 1), ax.max(); z0, z1 = np.percentile(p[:, 2], (1, 99)); OUT3[nm] = p
    d = LAMPS[nm] = {"x": [round(float(a-(.03 if sg > 0 else .12)), 3), 9], "y": sorted([9*sg, round(float((p[:, 1]*sg).min()-.1)*sg, 3)]), "z": [round(float(z0-.08), 3), round(float(z1+.05), 3)]}
    if hidden: note("CHECK %slamps have the colour of the paint: the build cuts them along the drawn outline" % nm)
    if hidden or (TAIL and sg < 0): d["outline"] = r3(outline(np.c_[ax, p[:, 2]]))                                                   # the build only knows red lamps by their colour
    if sg > 0: xs = np.linspace(a, b, 6); mid_ = [np.median(p[abs(ax-x) < .04, 2]) if (abs(ax-x) < .04).any() else (z0+z1)/2 for x in xs]; d["strip"] = r3([[x, z] for x, z in zip(xs[:-1], mid_[:-1])]+[[xs[-1]-.02, z0]])
    else: d["reverse_x"] = round(float(a+.4*(b-a)), 3)
# ---- wing: black with air under it ----
WING = None; gap = []; deck = {}
for y in np.arange(Y0+.05, -1.2, .03):
    for x in (0., .25, -.25):
        z = 2.; hits = []
        while len(hits) < 8:
            l, nn, f, _ = bv.ray_cast((x, y, z), (0, 0, -1))
            if l is None: break
            hits.append((l.z, nn.z, f)); z = l.z-1e-4
        up_ = [h for h in hits if h[1] > .2]
        if len(up_) > 1 and (sample(T, uv[up_[0][2]].mean(0)[None])[0]@PW < PT) and [h for h in hits if h[1] < -.2 and up_[1][0]+.03 < h[0] < up_[0][0]]: gap.append(y); deck.setdefault(round(float(y), 3), []).append(up_[1][0])
        elif up_: deck.setdefault(round(float(y), 3), []).append(up_[0][0])
if len(gap) > 4:
    a, b = min(gap), max(gap); ks = [k for k in sorted(deck) if a-.06 <= k <= b+.06 and np.median(deck[k]) > max(deck[j][0] for j in deck if j <= b)-.35]; dk = np.array([(k, np.median(deck[k])) for k in ks]); dk[:, 1] = np.maximum.accumulate(dk[:, 1]); wp = abs(P[(P[:, 1] > a) & (P[:, 1] < b) & (P[:, 2] > np.interp(P[:, 1], dk[:, 0], dk[:, 1])+.06) & (abs(P[:, 0]) < .95)][:, 0])
    if len(wp):                                                        # nothing above the deck = it was the rear window over the boot
        wx = float(wp.max()); WING = {"y": round(float(b+.06), 3), "cut_y": round(float(b+.01), 3), "z": round(float(dk[:, 1].min()+.03), 3), "x": round(wx+.05, 3), "clear": .035, "deck": r3(simple(dk, .008))}
# ---- tailgate or boot lid: lower edge from behind (both halves folded together), upper edge from above ----
r = O["rear"]; NX = r.im.shape[0]//2; fold = lambda a, f=np.maximum: f(a[NX:], a[:NX][::-1]); fs, fh, fL = fold(r.solid), fold(r.hit), (r.L[NX:]+r.L[:NX][::-1])/2; FA = r.A[NX:]; fc_ = toll(fL, fh & ~fs)
tl = OUT3["tail"]; lamp = np.zeros_like(fs); lamp[np.clip((abs(tl[:, 0])/H).astype(int), 0, NX-1), np.clip(((tl[:, 2]-r.b0)/H).astype(int), 0, r.im.shape[1]-1)] = True; lamp = grow(lamp.astype(float), 2) > 0
for c in label(fs):
    if lamp[tuple(c.T)].any() and len(c)*H*H < .15: lamp[tuple(c.T)] = True                   # with its dark frame
il, jl = np.where(lamp); lz0, lz1 = r.B[jl.min()], r.B[jl.max()]; split_z = float(np.percentile(r.B[jl], 98)+.01); badge_free = np.where(fs & (FA < .3)[:, None] & ~lamp, .6, fc_); c0 = grow(fL, 1)[:90].mean(0); best = []
for j in range(2, len(c0)-2):
    if .12 < r.B[j] < (lz0+lz1)/2 and c0[j] > max(.12, .5*c0[(r.B > .12) & (r.B < (lz0+lz1)/2)].max()) and c0[j] == c0[j-2:j+3].max():
        d = np.zeros_like(fs); d[0, j-1:j+2] = True; c = path(np.where((r.B > r.B[j]-.03)[None], badge_free, np.inf), (grow(lamp.astype(float), 3) > 0) & ~fs & (r.B < (lz0+lz1)/2)[None], d)
        if c is not None: best.append((float(fL[tuple(c.T)].mean()), float((grow(fL, 1)[tuple(c.T)] > .12).mean()), j, c))
if COVER: best = [(1., 1., 0, np.stack([np.arange(40), np.full(40, int((split_z-.2-r.b0)/H))], 1))]                    # the lid does not reach the tail: a stand-in, replaced below
if not best: raise SystemExit("STOP: no lower edge of the tailgate found")
m_ = max(b[0] for b in best); _, SURE["tailgate, lower edge"], _, c = min((b for b in best if b[0] > .6*m_), key=lambda b: b[2])      # the lowest clear line across: lines above it are creases
if SURE["tailgate, lower edge"] < .45: note("CHECK tailgate, lower edge: hardly a drawn line there")
lw = simple(np.stack([FA[c[:, 0]], r.B[c[:, 1]]], 1)); x0 = lw[0, 0]; under = [(FA[i], r.B[np.where(lamp[i])[0].min()]+.01) for i in range(int(il.min())+2, int(x0/H), 8)]; tip = int(np.where(lamp[il.min():il.min()+3].any(0))[0].mean())
inner = [(FA[np.where(lamp[:, j])[0].min()]+.005, r.B[j]) for j in range(int((split_z-r.b0)/H), tip, -4) if lamp[:, j].any()]; LOW = [(inner[0][0] if inner else under[0][0], split_z+.08)]+inner+under+[tuple(p) for p in lw if p[0] > .03]
t = O["top"]; ft_ = lambda a, f=np.maximum: f(a[:, NX:], a[:, :NX][:, ::-1]); ts, th, tL = ft_(t.solid), ft_(t.hit), (t.L[:, NX:]+t.L[:, :NX][:, ::-1])/2
win = next(c for c in label(ts & (t.A < -.6)[:, None]) if c[:, 1].min() < 5 and len(c) > 1500); wm = np.zeros_like(ts); wm[tuple(win.T)] = True; wy = np.array([t.A[np.where(wm[:, j])[0].max()] if wm[:, j].any() else -9 for j in range(NX)]); wy0 = float(np.median(wy[:20])); hw = float(FA[(wy > wy0-.12)].max())
def edge(ya, yb, keep=None):
    c = path(np.where(((t.A > ya) & (t.A < yb))[:, None] & (True if keep is None else keep), toll(tL, th & ~ts), np.inf), np.broadcast_to((FA < .006)[None], ts.shape), np.broadcast_to(((FA > hw-.02) & (FA < hw+.02))[None], ts.shape)); return (0, None) if c is None else (float((grow(tL, 1)[tuple(c.T)] > .10).mean()), c)
ahead, behind = edge(wy0-.1, wy0+.15, t.A[:, None] > np.maximum(wy, wy0-.1)[None]+.011), edge(Y0+.03, t.A[win[:, 0].min()]); boot = not GLASS_HATCH and not COVER and behind[0] > ahead[0]+.15 and t.A[win[:, 0].min()]-Y0 > .35; SURE["tailgate, upper edge"], c = behind if boot else ahead; note("rear: "+("black engine cover on top" if COVER else "boot lid below the window" if boot else "hatch with the window"))
if c is None: raise SystemExit("STOP: no upper edge of the tailgate found")
if SURE["tailgate, upper edge"] < .45: note("CHECK tailgate, upper edge: hardly a drawn line there")
tp = simple(np.stack([t.A[c[:, 0]], FA[c[:, 1]]], 1))[:, ::-1]; tp = tp[np.r_[True, np.diff(np.maximum.accumulate(tp[:, 0])) > 1e-4]]; tp[0, 0] = 0; TOP = np.r_[tp, [[tp[-1, 0]+.05, tp[-1, 1]+.03]]]
cap = max(hw+.02, WING["x"]-.04 if WING else 0); sd = [(y, min(cap, FA[np.where(wm[i])[0].max()]+.012)) for y in np.arange(Y0+.2, tp[-1, 1], .12) for i in [int((y-t.a0)/H)] if wm[i].any()] or [(tp[-1, 1]-.1, tp[-1, 0]+.01)]; SIDE = np.array([(-2.4, sd[0][1])]+sd+[(tp[-1, 1], tp[-1, 0]+.01)]); SIDE[:, 1] = np.maximum.accumulate(SIDE[::-1, 1])[::-1]
yl = max(float(np.nanmax(r.X[NX+np.clip(int(a/H), 0, NX-1), int((b-r.b0)/H), 1])) for a, b in lw); tail = float(np.nanmedian(r.X[NX-5:NX+5, int((split_z-r.b0)/H), 1])); lowz = min(p[1] for p in LOW)
TG = {"top": r3(TOP), "side": r3(SIDE), "split_z": round(split_z, 3), "low_y": round(yl+.06, 3), "low": r3(LOW), "paint": [round(float(TOP[:, 1].max()+.06), 3), round(lowz-.026, 3)], "window": [round(float(TOP[:, 1].max()+.01), 3), round(split_z+.004, 3), round(float(SIDE[:, 1].max()+.012), 3)],
      "centre": [0, round((TOP[0, 1]+tail)/2 if boot else TOP[0, 1]-.23, 3), round(split_z-.2, 3)], "ledge": [round(split_z+.009, 3), round(tail+.17, 3), .72]}
if COVER:                                                              # only the black panel on the deck opens: its rear edge is where the half width drops to nothing
    ry = float(t.A[win[:, 0].min()])-.012; q = [p for p in SIDE.tolist() if p[0] > ry+.03]; z = float(np.nanmin(t.X[win[:, 0], NX+win[:, 1], 2]))-.05; SIDE = np.array([[-9, -1.], [ry, 0.], [ry+.01, q[0][1]-.03], [ry+.03, q[0][1]]]+q)
    TG.update({"side": r3(SIDE), "split_z": round(z, 3), "low_y": -9, "paint": [TG["paint"][0], round(z, 3)], "window": [TG["window"][0], round(z, 3), TG["window"][2]], "centre": [0, round((ry+float(TOP[0, 1]))/2, 3), round(z-.2, 3)], "ledge": [round(z, 3), -9, .72]}); note("CHECK engine cover: do the feet of the wing stand on it? If not, move its rear edge (tailgate.side)")
# ---- badges, lettering, marks ----
BAD, SPK, SEEN = [], [], []
def marks(n, m, big=.6):
    q = O[n]
    for c in label(grow(m.astype(float), 2) > 0):
        c = c[m[tuple(c.T)]]
        if len(c) < 10: continue
        X = q.X[tuple(c.T)]; X = X[np.isfinite(X[:, 0])]; lo_, hi_ = np.percentile(X, 1, 0)-.012, np.percentile(X, 99, 0)+.012; e = hi_-lo_; u = 1 if n in ("left", "right") else 0
        if e[u] < big and .02 < e[2] < .25: yield lo_, hi_, e, float(q.solid[tuple(c.T)].mean()), float(q.im[tuple(c.T)].max(1).mean())
num = lambda a: [round(float(v), 3) for v in a]
for n, sg in (("front", 1), ("rear", -1)):
    q = O[n]; inl = (abs(q.A) < (.35 if sg > 0 else .78))[:, None]; far = np.ones_like(q.hit)
    if sg < 0: far = ~np.r_[lamp[::-1], lamp]
    on = q.hit & ~q.paint & inl & far & (abs(q.X[..., 1]) > 1.45) & (q.X[..., 2] > 0)
    for a, b, e, sol, br in list(marks(n, on))+(list(marks(n, q.hit & q.solid & inl & far & (q.im.max(2) > .3) & (q.im@PW < (9 if NEUTRAL else .15)) & (abs(q.X[..., 1]) > 1.9), .4)) if sg > 0 else []):
        cen = abs(a[0]+b[0])/2 < .06; plain = sol > .5 and br < .2
        if plain and not cen: SEEN.append((n, "black part", a, b)); continue                   # a vent or a tow cover, not a badge
        i0, i1, j0, j1 = [int(v) for v in ((a[0]-q.a0)/H, (b[0]-q.a0)/H, (a[2]-q.b0)/H, (b[2]-q.b0)/H)]; ring = np.r_[q.paint[i0-3:i1+4, j0-3:j0-1].ravel(), q.paint[i0-3:i1+4, j1+2:j1+4].ravel(), q.paint[i0-3:i0-1, j0:j1].ravel(), q.paint[i1+2:i1+4, j0:j1].ravel()].mean()
        if (.2 < ring < .7 and not cen) or (ring <= .7 and br < .4): SEEN.append((n, "edge, left alone", a, b)); continue
        l = LAMPS["head" if sg > 0 else "tail"]; q_ = (a+b)/2
        if abs(q_[0]) > l["x"][0] and l["z"][0] < q_[2] < l["z"][1]: SEEN.append((n, "beside the lamp, left alone", a, b)); continue
        fill = "paint" if ring >= .7 else "black"
        d = {"name": n+(" badge" if cen and e[0] < .35 else " strip (brake light or lettering?)" if cen else " lettering"), "box": num([a[0], b[0], *sorted([sg*9, min(a[1]*sg, b[1]*sg)*sg-.04*sg]), a[2], b[2]]), "fill": fill}
        if cen and e[0] < .35: d["flatten"] = {"mode": "grille", "x": num([-max(-a[0], b[0])-.01, max(-a[0], b[0])+.01]), "z": num([a[2]-.01, b[2]+.01]), "y": num([min(a[1], b[1])-.03])[0], "ring": .145} if fill == "black" else {"mode": "plate", "x": num([a[0]-.005, b[0]+.005]), "z": num([a[2]-.005, b[2]+.005]), "y": round(sg*float(min(abs(a[1]), abs(b[1]))-.04), 3), "ring": .03}
        BAD.append(d)
for n, s in (("left", "L"), ("right", "R")):
    q = O[n]; on = q.hit & ~q.paint & q.box(-1.3, 1.0, .02, zb-.03) & (np.hypot(abs(q.X[..., 1])-1.4, q.X[..., 2]) > .47); seam = np.zeros_like(on)
    for p in DOOR["front"][s], DOOR["mid"][s], *([DOOR["rear"][s]] if four else []):
        for a, b in zip(p[:-1], p[1:]):
            for f in np.linspace(0, 1, 60): i, j = ((a+(b-a)*f-[q.a0, q.b0])/H).astype(int); seam[max(i-3, 0):i+4, max(j-3, 0):j+4] = True
    for a, b, e, sol, br in marks(n, on & ~seam, .5):
        near = any(0 < (a[1]+b[1])/2-y < .45 for y in [DOOR["mid"][s][0][0]]+([DOOR["rear"][s][-1][0]] if four else [])) and (a[2]+b[2])/2 > zb-.28
        if near or sol > .7: SEEN.append((n, "handle, left alone" if near else "black part", a, b))
        else: SPK.append({"name": "mark "+n, "box": num([*sorted([a[0]-.05*(1 if a[0] > 0 else -1), b[0]+.2*(1 if a[0] > 0 else -1)]), a[1], b[1], a[2], b[2]])})
# ---- the rest follows from the belt, the tail and the glass ----
fp = fo.hit & ~fo.paint & (abs(fo.A) < .8)[:, None]; low_black = [fo.B[j[0]+np.argmin(fp[i][j[0]:])] for i in range(fp.shape[0]) for j in [np.where(fo.hit[i])[0]] if abs(fo.A[i]) < .8 and len(j) and fp[i][j[0]+1]]; fy = max(p[0] for s in "LR" for p in DOOR["front"][s]); roof = float(np.max(top[up]))
skin = lambda y, s: float(np.nanmax(abs(EX[s][0].X[int((y+2.4)/H)-6:int((y+2.4)/H)+3, int((.1-EX[s][0].b0)/H):int((zb-EX[s][0].b0)/H), 0]))); HG = {}
for s, sg in (("L", -1), ("R", 1)):
    for a, n in (("front", "F"), ("mid", "R")):
        if n == "F" or four: y = float(max(p[0] for p in DOOR[a][s])) if n == "F" else float(DOOR["mid"][s][DOOR["mid"][s][:, 1] < zb-.2][:, 0].max()); HG["Door_"+n+s] = [round(sg*(skin(y-.01, s)+.002), 4), round(y, 4), .3]
ty = float(TOP[:-1, 1].max()); l, *_ = bv.ray_cast((0, float(TOP[0, 1]), 3), (0, 0, -1)); HG["Tailgate"] = [0, round(ty if not boot else float(TOP[0, 1]), 4), round(float(l.z), 4)]
side_ = lambda d: {k: r3(v) for k, v in d.items()}
car = {"name": CAR.replace("_", " "), "file": CAR, "rarity": "to be decided by the owner", "approved": False, "source": {"triangles": int(S["triangles"]), "content_id": "", "front": S["front"]},
       "fit": {"x": round(FIT["x"], 4), "y": [[round(a, 6), round(float(b), 4)] for a, b in FIT["y"]], "z": [round(FIT["z"][0], 5), round(FIT["z"][1], 4)]},
       "paint": {"colour": num(PAINT), "weights": num(PW), "threshold": round(float(PT), 3)}, "black": num(BLACK), "badges": BAD, "specks": SPK, "smears": [{"wheel": 1, "radius": .6, "y": [1.4, 1.86], "z": .4}], "lamps": LAMPS, "wing": WING,
       "glass": {"tone": round(tone, 3), "z": round(zb-.1, 3), "y": round(float(o.A[ys.min()]-.1), 3), "mirror": [DOOR["mirror"]["x"]-.02 if "mirror" in DOOR else 9, .55], "rear": {"half_width": round(hw-.035, 3), "x": round(hw+.06, 3), "y": [round(tail, 3), round(wy0+.25, 3)], "z": round(split_z+.014, 3), "islands": [round(tail+.1, 3), round(wy0-.05, 3), round(split_z+.055, 3)]}},
       "doors": {k: side_(v) if k in ("front", "mid", "rear") else v if k == "mirror" else r3(v) for k, v in DOOR.items()}, "tailgate": TG,
       "cabin": {"belt": [round(zb-.047, 3), round(zb+.073, 3)], "inner_x": .62, "firewall": [round(fy-.08, 3), round(fy, 3), round(zb-.017, 3)], "boot": [round(tail+.33, 3), round(split_z-.04, 3)], "lining": [round(zb+.013, 3), -2.1, .95], "pillar_z": num([-.03, .2, .42, zb-.047, zb+.053, (zb+roof)/2, roof-.02])}, "hinges": HG}
car.update(MIRROR)
if gg < gt: car["glass"]["darker"] = True
if len(low_black) > 100 and np.percentile(low_black, 70) > -.2: car["splitter"] = [round(float(Y1-.46), 3), round(float(np.percentile(low_black, 70)), 3)]
xm = re_.group(1).decode() if (re_ := __import__("re").search(rb'ContentID[="> ]+([0-9a-f-]{36})', open(source("*_texture.png"), "rb").read())) else ""; car["source"]["content_id"] = xm
if not xm: note("CHECK no Meshy ContentID in the texture")
print("SEAM sure", {k: round(v, 2) for k, v in SURE.items()})
# ---- write ----
def dump(o, ind=0):
    """readable json: one entry per line, number lists in one line"""
    p = " "*ind
    if isinstance(o, dict) and ind < 4: return "{\n"+",\n".join(p+" "+json.dumps(k)+": "+dump(v, ind+1) for k, v in o.items())+"}"
    if isinstance(o, list) and o and isinstance(o[0], dict): return "[\n"+",\n".join(p+" "+json.dumps(v) for v in o)+"]"
    return json.dumps(o)
NEW = CFG if not C.get("approved") else os.path.join(ROOT, "car.proposed.json")
with open(NEW, "w", encoding="utf8", newline="\n") as f: f.write(dump(car)+"\n")
# ---- check sheet ----
import blf
OUT = os.path.abspath(ARG[1]); os.makedirs(OUT, exist_ok=True); K_ = {"front door": (1, .85, 0), "rear door": (1, .3, 1), "between": (1, 1, 1), "hatch": (.2, 1, .3), "badge": (1, .1, .1), "lamp": (1, .55, 0), "hinge": (0, 1, 1), "grey": (.75, .75, .75), "window": (.6, 1, .9)}
def sheet(n, flip, title, scale):
    """the view, enlarged, with its drawing functions: line(points in metres), box, text"""
    q = O[n]; im = np.where(q.hit[..., None], q.im*(.45+.55*abs(q.N[..., {"left": 0, "right": 0, "top": 2}.get(n, 1)])[..., None]), .93); i = np.where(q.hit.any(1))[0]; j = np.where(q.hit.any(0))[0]; a, b, c, d = max(i.min()-6, 0), i.max()+7, max(j.min()-6, 0), j.max()+7
    w, h = int((b-a)*scale), int((d-c)*scale); X, Y = np.arange(w), np.arange(h); ix, iy = (a+X/scale).astype(int).clip(0, q.im.shape[0]-1), (c+Y/scale).astype(int).clip(0, q.im.shape[1]-1); pic = np.ones((h+70, w, 4), np.float32); pic[40:40+h, :, :3] = im[ix][:, iy].transpose(1, 0, 2); txt = [(title, 10, h+46, (0, 0, 0), 18)]
    px = lambda p: np.stack([(np.asarray(p, float)[:, 0]-q.a0-a*H)/H*scale, (np.asarray(p, float)[:, 1]-q.b0-c*H)/H*scale+40], 1)
    def line(p, col, close=False):
        s = px(list(map(tuple, p))+([tuple(p[0])] if close else []))
        for u, v in zip(s[:-1], s[1:]):
            for t in np.linspace(0, 1, int(np.hypot(*(v-u)))*2+2): x, y = (u+(v-u)*t).astype(int); pic[max(y-1, 0):y+1, max(x-1, 0):x+1, :3] = col
        for x, y in s.astype(int): pic[max(y-2, 0):y+3, max(x-2, 0):x+3, :3] = col
    def text(t, at, col, size=13): x, y = px([at])[0]; txt.append((t, x, y, col, size))
    def box(x0, x1, z0, z1, col, t=None):
        x0, x1 = np.clip((x0, x1), q.a0+(a+3)*H, q.a0+(b-3)*H); line([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], col, True)
        if t: text(t, (x1 if flip else x0, z1+.012), col)
    def done():
        I = pic[:, ::-1].copy() if flip else pic; img = bpy.data.images.new(n, w, h+70); img.pixels.foreach_set(I.ravel()); fn = os.path.join(OUT, n+".png"); img.filepath_raw = fn; img.file_format = 'PNG'; img.save()
        import imbuf; ib = imbuf.load(fn)
        with blf.bind_imbuf(0, ib):
            for t, x, y, col, size in txt:
                blf.size(0, size); tw = blf.dimensions(0, t)[0]; x = (w-x if flip and y < h+46 else x); x = min(max(x, 4), w-tw-4)
                for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1), (0, 1), (0, -1), (1, 0), (-1, 0)): blf.color(0, *((1, 1, 1) if col == (0, 0, 0) else (0, 0, 0)), 1); blf.position(0, x+dx, y+dy, 0); blf.draw_buffer(0, t)
                blf.color(0, *col, 1); blf.position(0, x, y, 0); blf.draw_buffer(0, t)
        imbuf.write(ib, filepath=fn)
    return line, box, text, done
pc_ = lambda *k: "%.0f %%" % (100*np.mean([SURE[x] for x in k if x in SURE])); hs = [(b, *np.array(b["box"])) for b in BAD]
for n, s, flip in (("left", "L", True), ("right", "R", False)):
    line, box, text, done = sheet(n, flip, "%s - %s side. Percent = how much of the line lies on a drawn line. Red = will be repainted, grey = seen but left alone." % (car["name"], n), 1.68); d = car["doors"]
    line(d["front"][s], K_["front door"]); text("front door %s" % pc_("front door, front edge "+s), (d["front"][s][0][0]+(.25 if flip else .02), .12), K_["front door"]); line(d["mid"][s], K_["between"]); text("door edge %s" % pc_("between the doors "+s), (d["mid"][s][0][0]+(.0 if flip else .02), .2), K_["between"]); line([d["front"][s][-1], d["mid"][s][-1]], K_["front door"])
    if four: line(d["rear"][s], K_["rear door"]); line([d["mid"][s][-1], d["rear"][s][0]], K_["rear door"]); text("rear door %s" % pc_("rear door, back edge "+s), (d["rear"][s][-1][0]+(.35 if flip else .1), .34), K_["rear door"]); line([d["rear"][s][-1]]+d["window_rear"], K_["window"]); line([d["rear"][s][-1]]+d["belt_rear"], K_["window"])
    line([d["mid"][s][0]]+d["pillar"], K_["window"]); line([d["mid"][s][0]]+d["belt_front"]+[d["front"][s][0]]+d["window_front"][::-1], K_["window"]); text("window edges (light green)", (.1, zb+.2), K_["window"])
    for k, h_ in HG.items():
        if k[-1] == s: line([(h_[1], h_[2]-.06), (h_[1], h_[2]+.06)], K_["hinge"]); text("hinge "+k[-2:], (h_[1]+(0 if flip else .015), h_[2]+.07), K_["hinge"])
    if "mirror" in d: box(*d["mirror"]["y"], *d["mirror"]["z"], K_["grey"], "mirror")
    for k, l in LAMPS.items(): box(*l["y"], *l["z"], K_["lamp"], k+"lamp")
    if WING: line([(y, z+WING["clear"]) for y, z in WING["deck"]], K_["hatch"]); text("wing above this line", (WING["deck"][-1][0]+(.1 if flip else -.3), WING["deck"][-1][1]+.08), K_["hatch"])
    for b in SPK:
        if b["name"].endswith(n): box(*b["box"][2:], K_["badge"], b["name"])
    for v, t, a, b in SEEN:
        if v == n: box(a[1], b[1], a[2], b[2], K_["grey"], t)
    done()
mirrored = lambda p: [tuple(a) for a in p]+[(-a, b) for a, b in p[::-1]]
line, box, text, done = sheet("rear", False, "%s - rear" % car["name"], 3.0); line([p for p in mirrored(TG["low"]) if p[1] <= split_z+.005], K_["hatch"]); line([(-.75, split_z), (.75, split_z)], K_["grey"]); text("%s, lower edge %s" % ("boot lid" if boot else "tailgate", pc_("tailgate, lower edge")), (-.3, lowz-.04), K_["hatch"]); text("above this height the top view counts", (-.28, split_z+.065), K_["grey"])
for b, x0, x1, _, _, z0, z1 in hs:
    if b["name"].startswith("rear"): box(x0, x1, z0, z1, K_["badge"], b["name"]+" -> "+b["fill"])
l = LAMPS["tail"]; [box(*sorted((sg*l["x"][0], sg*1.0)), *l["z"], K_["lamp"], "taillamp" if sg < 0 else None) for sg in (-1, 1)]; [line([(sg*l["reverse_x"], l["z"][0]), (sg*l["reverse_x"], l["z"][1])], K_["lamp"]) for sg in (-1, 1)]; text("inside this line: reverse light", (l["reverse_x"]-.3, l["z"][0]-.04), K_["lamp"]); [line([(sg*a, b) for a, b in l["outline"]], K_["lamp"], True) for sg in (-1, 1) if "outline" in l]
for v, t, a, b in SEEN:
    if v == "rear": box(a[0], b[0], a[2], b[2], K_["grey"], t)
done()
line, box, text, done = sheet("front", True, "%s - front" % car["name"], 3.0)
for b, x0, x1, _, _, z0, z1 in hs:
    if b["name"].startswith("front"): box(x0, x1, z0, z1, K_["badge"], b["name"]+" -> "+b["fill"])
l = LAMPS["head"]; [box(*sorted((sg*l["x"][0], sg*1.0)), *l["z"], K_["lamp"], "headlamp" if sg > 0 else None) for sg in (-1, 1)]; [line([(sg*a, b) for a, b in l["strip"]], K_["lamp"]) for sg in (-1, 1)]; text("above this line: the glowing part", (.95, l["z"][0]-.04), K_["lamp"]); [line([(sg*a, b) for a, b in l["outline"]], K_["lamp"], True) for sg in (-1, 1) if "outline" in l]
if "splitter" in car: line([(-.9, car["splitter"][1]), (.9, car["splitter"][1])], K_["grey"]); text("black below this line", (.3, car["splitter"][1]+.012), K_["grey"])
for v, t, a, b in SEEN:
    if v == "front": box(a[0], b[0], a[2], b[2], K_["grey"], t)
done()
line, box, text, done = sheet("top", True, "%s - top (front on the left)" % car["name"], 1.68); e = [(y, x) for x, y in TG["top"]]+[(y, x) for y, x in TG["side"][::-1] if y < TG["top"][-1][1] and y > Y0]; line(e, K_["hatch"]); line([(y, -x) for y, x in e], K_["hatch"]); text("%s, upper edge %s" % ("boot lid" if boot else "tailgate", pc_("tailgate, upper edge")), (TG["top"][0][1]+.75, -.02), K_["hatch"])
h_ = HG["Tailgate"]; line([(h_[1], -.5), (h_[1], .5)], K_["hinge"]); text("hinge line", (h_[1]+.3, .4), K_["hinge"]); hwi = car["glass"]["rear"]; box(*hwi["y"], -hwi["half_width"], hwi["half_width"], K_["window"], "rear window"); done()
print("SEAM wrote", NEW, "and 5 pictures in", OUT)
