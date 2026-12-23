# Opt-in new geometry ("rebuild" in car.json), called by split.py. It replaces Meshy's own shapes, so a car needs the owner's word for it.
# Everything is the same left and right. New black faces become the part "New", which lowpoly.py adds to the trim untouched: exact edges, flat black, no bake.
import numpy as np
import seams
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
YELLOW = (-1., -1.)                                                    # the uv that marks the stripes until lowpoly.py gives them their colour
DEEP = (-2., -1.)                                                      # and the floor of the vent, darker than the panel
unit = lambda v: v/(np.linalg.norm(v, axis=-1, keepdims=True)+1e-12)
both = lambda q: np.r_[np.array(q, float), [[-x, y] for x, y in q[::-1] if x > 1e-6]]          # half an outline [[|x|, y], ...] from the middle outwards (and back) -> the whole one
def plate(X, z, lam=1e-6):
    """the smoothest surface z(x, y) through scattered points (thin plate); lam > 0 lets it miss noise a little"""
    X = np.array(X, float); r = lambda A: np.linalg.norm(A[:, None]-X, axis=2); K = lambda d: np.where(d > 1e-9, d*d*np.log(d+1e-12), 0); n = len(X); Q = np.c_[np.ones(n), X]
    w = np.linalg.solve(np.r_[np.c_[K(r(X))+lam*np.eye(n), Q], np.c_[Q.T, np.zeros((3, 3))]], np.r_[z, np.zeros(3)]); return lambda A: K(r(np.array(A, float)))@w[:n]+np.c_[np.ones(len(A)), A]@w[n:]
def mesh(pts, lines, outline):
    """Delaunay triangles inside the outline (indices into pts), with every line (indices) kept as an edge -> points, faces, the old index of every point"""
    e = [(a, b) for l in [outline+outline[:1]]+lines for a, b in zip(l[:-1], l[1:])]; v, _, f, own, _, _ = delaunay_2d_cdt([Vector(p) for p in np.array(pts).tolist()], e, [], 1, 1e-6)
    return np.array([p[:] for p in v]), np.array([t for q in f for t in ([q[0], q[i], q[i+1]] for i in range(1, len(q)-1))]), [o[0] if o else -1 for o in own]
def step(L, d):
    """points along a line, at most d apart, its corners kept"""
    L = np.array(L, float); return np.concatenate([a+(b-a)*np.linspace(0, 1, max(1, int(np.ceil(np.linalg.norm(b-a)/d))), endpoint=False)[:, None] for a, b in zip(L[:-1], L[1:])]+[L[-1:]])
def border(tri, part, a, b):
    """points on the line between the parts a and b"""
    es = lambda p: np.unique(np.sort(tri[part == p][:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), 1), axis=0); A, B = es(a), es(b); return np.unique(np.array(sorted({tuple(e) for e in A.tolist()} & {tuple(e) for e in B.tolist()}), int))
def add(B, V, F, n, uv, name, lock=0.):
    """new points V with normals n and faces F turned to face along n; uv: one point of the texture, or one for every face"""
    P, tri, tuv, A, part = B; F = np.array(F); c = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); k = np.linalg.norm(c, axis=1) > 1e-10; F, c = F[k], c[k]; uv = np.broadcast_to(uv, (len(k), 2))[k]; back = (c*n[F].mean(1)).sum(1) < 0; F[back] = F[back][:, ::-1]
    A = {k: np.r_[v, n if k == "N" else np.full((len(V),)+v.shape[1:], lock if k == "lock" else 0.)] for k, v in A.items()}
    return np.r_[P, V], np.r_[tri, F+len(P)], np.r_[tuv, np.repeat(uv[:, None], 3, 1)], A, np.r_[part, np.full(len(F), name, part.dtype)]
def up(S, X, h=1e-3):
    """the normals of a surface z = S(x, y)"""
    d = lambda i: (S(X+h*np.eye(2)[i])-S(X-h*np.eye(2)[i]))/2/h; return unit(np.stack([-d(0), -d(1), np.ones(len(X))], 1))
def poly(P, w=None, cut=.7, floor=.002):
    """z = f(x, y), even in x, fitted to points without their outliers"""
    Q = lambda x, y: np.stack([0*x+1, y, y*y, x*x, x*x*y, x**4], 1); ok = np.ones(len(P), bool)
    for _ in range(8): a = np.linalg.lstsq(Q(P[ok, 0], P[ok, 1]), P[ok, 2], rcond=None)[0]; r = abs(Q(P[:, 0], P[:, 1])@a-P[:, 2]); ok = r <= max(floor, np.quantile(r, cut))
    return lambda X: Q(X[:, 0], X[:, 1])@a

# ---- the bonnet's black panel and the windscreen ----
def ways(q, CG):
    """outlines (|x|, y): the panel up to the glass line, and the glass"""
    o = np.array(CG["top"][0], float); o[:, 0] = np.maximum(o[:, 0], 0); g = np.array(q["glass_line"], float); front = o[:next(i for i in range(len(o)) if o[i, 1] < g[-1, 1])]
    return both(np.r_[front, g[::-1]].tolist()), both(g.tolist()+q["glass_back"])
def bonnet(B, q, CG, black):
    P, tri, uv, A, part = B; pan, scr = ways(q, CG); c = P[tri].mean(1); g = c[(part == "OldGlass") & (abs(A["N"][tri].mean(1)[:, 2]) > .2)]; G = poly(g[seams.sdf(g[:, :2], scr) > .03], cut=.6)
    e = P[border(tri, part, "OldPanel", "Paint")]; e = e[np.argsort(np.arctan2(e[:, 1]-1.4, abs(e[:, 0])))]; e = np.array([np.r_[abs(k[:, 0]).mean(), k[:, 1:].mean(0)] for k in np.array_split(e, max(8, len(e)//3))])          # the paint's edge, averaged over both sides
    line = step(q["glass_line"], .06); line = line[line[:, 0] < q["glass_line"][-1][0]-.03]; ends = np.r_[e, np.c_[line, G(line)-.006]]; ends = np.r_[ends, ends*[-1, 1, 1]]; S = plate(ends[:, :2], ends[:, 2], 2e-5)
    print("rebuild bonnet: paint edge points", len(e), "largest miss %.1f mm" % (1000*abs(S(e[:, :2])-e[:, 2]).max()), "glass misses Meshy's by %.1f mm (median)" % (1000*np.median(abs(G(g)-g[:, 2]))))
    # the glass: one smooth sheet that reaches a little under its frame
    r = seams.rounded(scr, 2); m = r.mean(0); big = [m+(p-m)*(1+.008/np.linalg.norm(p-m)) for p in r]; big = step(np.r_[big, big[:1]], .07)[:-1]; gx, gy = np.meshgrid(np.linspace(-.72, .72, 13), np.linspace(.3, 1.12, 9)); f = np.c_[gx.ravel(), gy.ravel()]; f = f[seams.sdf(f, scr) > .03]
    V, F, _ = mesh(np.r_[big, f], [], list(range(len(big)))); B = add(B, np.c_[V, G(V)-.0025], F, up(G, V), black, "Glass", 1.)
    # the panel: a grid of rows (from the glass to the front) and columns (two of them pairs of straight ribs), a flat sunk vent across the front and a rim around it
    dp, w, (r0, r1), wide, base, (vc, vs) = q["vent_depth"], q["rim"], q["rib"], q["stripe"]/2, q["rib_base"], q["vent_edge"]; o = seams.rounded(pan, 2); o = o[o[:, 0] >= 0]; o = o[np.argsort(np.arctan2(o[:, 1]-1.4, o[:, 0]))]; tip = o[:, 1].argmin()
    xc = lambda y: np.interp(y, [r0[1], r1[1]], [r0[0], r1[0]]); yf = q["corner"]; sd = o[(o[:, 1] < yf) & (o[:, 0] > .3)]; hull = np.array(q["glass_line"], float); sd = sd[sd[:, 0] > np.interp(sd[:, 1], hull[::-1, 1], hull[::-1, 0])+.004]; sd = sd[np.argsort(sd[:, 1])]; fr = o[o[:, 1] >= yf]; fr = fr[np.argsort(fr[:, 0])]
    yr, yv, y1 = hull[0, 1], vc, fr[0, 1]; rows = np.r_[np.linspace(yr, vc, 8), vc+np.array([.012, .03, .05]), np.linspace(vc+.05, y1, 4)[1:]]; tv = (vc-yr)/(y1-yr); T = (rows-yr)/(y1-yr)          # a row is named by its y in the middle
    ys = np.interp(T, [0, tv, 1], [hull[-1, 1], vs, yf]); X = np.interp(ys, sd[:, 1], sd[:, 0]); X[0] = hull[-1, 0]; n = 6; G2 = []
    for t, y, y_, x_ in zip(T, rows, ys, X):
        back = lambda s: (np.interp(s*hull[-1, 0], hull[:, 0], hull[:, 1])-yr)/(hull[-1, 1]-yr); ahead = lambda s: (np.interp(s*X[-1], fr[:, 0], fr[:, 1])-y1)/(yf-y1); m = xc(y); u = np.r_[0, m-base, m-wide, m+wide, m+base, np.linspace(m+base, x_, n+1)[1:]]
        for _ in range(3): yy = y+(y_-y)*((1-t)*back(u/x_)+t*ahead(u/x_)); m = xc(yy[1:5]); u[1:5] = m+[-base, -wide, wide, base]
        G2.append(np.r_[np.c_[-u[:0:-1], yy[:0:-1]], np.c_[u, yy]])
    G2 = np.array(G2); R, K = G2.shape[:2]; I = np.arange(R*K).reshape(R, K); loop = np.r_[I[0], I[1:, -1], I[-1, -2::-1], I[-2:0:-1, 0]]; edge = G2.reshape(-1, 2)[loop]; tt = np.roll(edge, -1, 0)-np.roll(edge, 1, 0); nn = unit(np.c_[-tt[:, 1], tt[:, 0]])          # nn points inwards
    m = np.clip((edge[:, 1]-yr)/.15, 0, 1); m[:K] = 0; push = np.zeros((R*K, 2)); push[loop] = nn*(m*(w+.004))[:, None]; push = push.reshape(R, K, 2); s, t = np.linspace(0, 1, K)[None, :, None], T[:, None, None]; D = (1-s)*push[:, :1]+s*push[:, -1:]+t*(push[-1:]-(1-s)*push[-1:, :1]-s*push[-1:, -1:]); D[[0, -1]] = push[[0, -1]]; D[:, K//2-3:K//2+4, 0] = 0          # the ribs stay straight
    low = -dp*np.clip((rows-vc)/.05, 0, 1)**1.6; crest = np.interp(rows, *np.array(q["rib_height"], float).T); Z = np.repeat(low[:, None], K, 1); c = K//2
    for j in (c-3, c-2, c+2, c+3): Z[:, j] = np.maximum(low, crest)
    F = lambda a: [t for i, j in zip(*[k.ravel() for k in np.meshgrid(np.arange(R-1), np.arange(K-1), indexing="ij")]) for t in ((a[i, j], a[i, j+1], a[i+1, j+1]), (a[i, j], a[i+1, j+1], a[i+1, j]))]
    V = (G2+D).reshape(-1, 2); V = np.c_[V, S(V)-.0025+Z.ravel()]; rib = np.isin(np.tile(np.arange(K-1), R-1), (c-3, c+2)) & (np.repeat(rows[1:], K-1) < r1[1]+.01); vent = np.repeat(rows[:-1] >= vc+.049, K-1) & ~rib; col = np.where(rib[:, None], YELLOW, np.where(vent[:, None], DEEP, black)); B = add(B, V, F(I), np.tile([0, 0, 1.], (len(V), 1)), np.repeat(col, 2, 0), "New")
    L = [np.r_[edge-nn*.010], edge+nn*.002*m[:, None], edge+nn*w*m[:, None]]; L = [np.c_[l, S(l)-h] for l, h in zip(L, (.012, .0025, .0025))]+[V[loop]]; n = len(loop); i = np.arange(n); j = (i+1) % n
    for a, b in zip(L[:-1], L[1:]): B = add(B, np.r_[a, b], np.r_[np.c_[i, j, j+n], np.c_[i, j+n, i+n]], np.tile(np.c_[nn*.3, np.ones(n)], (2, 1)), black, "New")
    print("rebuild bonnet: grid", R, "x", K); return B

# ---- the diffuser ----
def rear(B, q, black):
    P, tri, uv, A, part = B; e = P[border(tri, part, "OldRear", "Paint")]; e = e[e[:, 2] > -.17]; o = np.array(q["outline"], float); o = step(seams.rounded(both(o.tolist()), 2), .05); o = o[o[:, 1] > -.2]; o = o[np.argsort(np.arctan2(o[:, 1]+.6, o[:, 0]))]
    th = lambda x, z: np.arctan2(z+.6, abs(x)); te = th(e[:, 0], e[:, 2]); t = th(o[:, 0], o[:, 1]); W = np.exp(-.5*((t[:, None]-te)/.04)**2); y = W@e[:, 1]/W.sum(1)          # how far back the bumper's edge is, the same on both sides
    a = np.linalg.lstsq(np.c_[np.ones(len(o)), o[:, 0]**2], y, rcond=None)[0]; Y = lambda x: a[0]+a[1]*np.array(x)**2; m = np.array([0, -.05]); out = o+unit(o-m)*.003; wall = q["wall"]; n = len(o); print("rebuild rear: bumper edge y %.3f in the middle, %.3f at the ends" % (Y(0), Y(.7)))
    r = [np.c_[out[:, 0], y+.002, out[:, 1]], np.c_[out[:, 0], Y(out[:, 0])+wall, out[:, 1]]]; V = np.concatenate(r); i = np.arange(n-1); F = np.r_[np.c_[i, i+1, i+n], np.c_[i+1, i+n+1, i+n]]; nn = unit(np.c_[m[0]-V[:, 0], 0*V[:, 0], m[1]-V[:, 2]]); B = add(B, V, F, nn, black, "New")          # the inside of the opening
    V = np.r_[r[1], [[0, Y(0)+wall, -.19]]]; F = [(j, j+1, n) for j in range(n-1)]; B = add(B, V, F, np.tile([0, -1., 0], (len(V), 1)), black, "New")                          # its back
    x = np.linspace(-q["tray"]["x"], q["tray"]["x"], 9); zt, zf, yf = q["tray"]["z"], q["tray"]["front"][1], q["tray"]["front"][0]; back = Y(x)+q["tray"]["inset"]; T = .012; k = np.arange(8)
    for za, ya, zb, yb, nr in ((zt, back, zf, 0*x+yf, (0, 0, 1.)), (zt-T, back, zf-T, 0*x+yf, (0, 0, -1.)), (zt, back, zt-T, back, (0, -1., 0))):                              # a flat tray: top, underside and rear edge
        V = np.r_[np.c_[x, ya, 0*x+za], np.c_[x, yb, 0*x+zb]]; B = add(B, V, np.r_[np.c_[k, k+1, k+9], np.c_[k+1, k+10, k+9]], np.tile(nr, (18, 1)), black, "New")
    for xf in [s*v for v in q["fins"]["x"] for s in (-1, 1)]:                                          # straight upright fins
        f = np.array(q["fins"]["side"], float)+[Y(xf), 0]; j = len(f); L, R = np.c_[np.full(j, xf-T/2), f], np.c_[np.full(j, xf+T/2), f]; fan = [(0, i, i+1) for i in range(1, j-1)]
        for V, s in ((L, -1.), (R, 1.)): B = add(B, V, fan, np.tile([s, 0, 0], (j, 1)), black, "New")
        for i in range(j): d = f[(i+1) % j]-f[i]; nr = np.array([0, d[1], -d[0]]); nr *= np.sign(nr[1:]@(f[[i, (i+1) % j]].mean(0)-f.mean(0))); V = np.array([L[i], L[(i+1) % j], R[(i+1) % j], R[i]]); B = add(B, V, [(0, 1, 2), (0, 2, 3)], np.tile(unit(nr), (4, 1)), black, "New")
    return B

# ---- the black panel between the tail and the diffuser ----
def panel(B, q, black):
    """one even surface from the bumper's painted edge down to the underside: a sunk floor with straight folds, an upright wall around it, a straight edge below it and the diffuser under that edge; q: half shapes, points [|x|, z, y]"""
    P, tri, uv, A, part = B; P = P.copy(); skin = lambda x: np.interp(abs(x), *np.array(q["skin"], float).T); whole = lambda L: np.r_[(np.array(L)*[-1, 1, 1])[:0:-1], L]
    e = P[np.unique(np.r_[border(tri, part, "OldRear", "Paint"), border(tri, part, "OldRear", "Tailgate")])]; e = e[np.argsort(e[:, 0])][:, [0, 2, 1]]          # the painted edge itself: no gap, no overlap
    if len(e) < 10: raise SystemExit("STOP: rebuild.panel in car.json finds no painted edge above the black panel")
    v = np.unique(tri[np.isin(part, ("TaillightL", "TaillightR"))]); v = v[P[v, 2] < q["below"]]; x = P[v, 0]; P[v, 1] = skin(x)-.006; N = A["N"].copy(); N[v] = unit(np.stack([(skin(x+.01)-skin(x-.01))/.02, 0*x-1, 0*x], 1)); A = {**A, "N": N}          # the small lamps lie on the new surface
    f = np.array(q["floor"], float); lip = step(np.array(q["lip"], float), .05); k = q["corner"]; up_ = step(f[:k+1], .05); low = step(f[k:], .05); t = np.gradient(up_[:, :2], axis=0); o = up_[:, :2]+unit(np.c_[-t[:, 1], t[:, 0]])*q["wall"]; o[0, 0] = 0; o = np.c_[o, skin(o[:, 0])]
    o[-1] = lip[np.argmin(abs(lip[:, 0]-o[-1, 0]))]; pts = []
    def put(L): i = sum(map(len, pts)); pts.append(np.array(L, float)); return list(range(i, i+len(L)))
    L = [put(whole(l)) for l in (o, up_, low[::-1], lip)]+[put([f[a]*m, f[b]*m]) for a, b in q["folds"] for m in ([1, 1, 1], [-1, 1, 1])]; top = put(e); put(np.c_[x, P[v, 2], skin(x)][np.isin(v, border(tri, part, "OldRear", "TaillightL")) | np.isin(v, border(tri, part, "OldRear", "TaillightR"))]); X = np.concatenate(pts)
    V, F, own = mesh(X[:, :2], L, top+L[3][::-1]); V = np.array([[X[i, 0], X[i, 2], X[i, 1]] for i in own]); B = add((P, tri, uv, A, part), V, F, np.tile([0, -1., 0], (len(V), 1)), black, "New")
    w = whole(lip); end = np.interp(abs(w[:, 0]), *np.array(q["under"], float).T); r = [w[:, [0, 2, 1]], w[:, [0, 2, 1]]+[0, .004, -.010]]; r += [np.c_[w[:, 0], r[1][:, 1]*(1-s)+(np.interp(abs(w[:, 0]), *np.array(q["old"], float).T)+.015)*s, end+(r[1][:, 2]-end)*(1-s)**2] for s in np.linspace(0, 1, 7)[1:]]
    n = len(w); i = (np.arange(len(r)-1)[:, None]*n+np.arange(n-1)).ravel(); V = np.concatenate(r); print("rebuild panel: painted edge", len(e), "points, new points", len(X)+len(V)); return add(B, V, np.r_[np.c_[i, i+1, i+n], np.c_[i+1, i+n+1, i+n]], np.tile([0, -.6, -.8], (len(V), 1)), black, "New")
