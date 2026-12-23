# Opt-in reshaping of single spots ("bonnet_edge", "flat_panels" and "even_bonnet" in car.json), called by split.py on the dense, already cut body.
# The only step that replaces Meshy's own shape, so a car needs the owner's word for it.
import heapq
import numpy as np
import seams
from mathutils.kdtree import KDTree
unit = lambda v: v/(np.linalg.norm(v, axis=-1, keepdims=True)+1e-12)
line = lambda x, q: np.interp(abs(x), *np.array(q, float).T)            # a line [[|x|, value], ...], the same left and right
def soft(x, q): return np.mean([line(abs(x)+d, q) for d in np.linspace(-.05, .05, 11)], 0)      # the same without its corners
def add(B, V, F, n, uv, name):
    """new points V with normals n and faces F, turned to face along n; uv = one point of the texture = one flat colour"""
    P, tri, tuv, A, part = B; F = np.array(F); c = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); back = (c*n[F].mean(1)).sum(1) < 0; F[back] = F[back][:, ::-1]; F = F[np.linalg.norm(c, axis=1) > 1e-9]
    A = {k: np.r_[v, n if k == "N" else np.zeros((len(V),)+v.shape[1:])] for k, v in A.items()}
    return np.r_[P, V], np.r_[tri, F+len(P)], np.r_[tuv, np.tile(uv, (len(F), 3, 1))], A, np.r_[part, np.full(len(F), name, part.dtype)]
def loft(rows):
    """rows of equally many points -> points, faces, normals (up)"""
    V = np.array(rows); r, c = V.shape[:2]; i = (np.arange(r-1)[:, None]*c+np.arange(c-1)).ravel(); F = np.r_[np.c_[i, i+1, i+c], np.c_[i+1, i+c+1, i+c]]
    n = unit(np.cross(np.gradient(V, axis=1), np.gradient(V, axis=0))); return V.reshape(-1, 3), F, (n*np.where(n[..., 2:] < 0, -1, 1)).reshape(-1, 3)
def plain(B, k, dark):
    """the texture point of the most (or least) common tone among the faces k"""
    return B[2][np.where(k)[0]].mean(1)[np.argsort(B[3]["c"][B[1][k]].mean((1, 2)))[0 if dark else k.sum()//2]]
def face(f, tri): return f[tri].mean(1)
def tail(P, E):
    """+ behind the line where the new rear strip of the bonnet starts"""
    return np.where(abs(P[:, 0]) < E["edge"][-1][0], soft(P[:, 0], E["edge"])+E["depth"]*(1-(P[:, 0]/E["edge"][-1][0])**4)-P[:, 1], -.05)
def back(x, E):
    """where the black strip behind the edge ends, 2 cm under the glass; at both ends it runs out into the edge"""
    e = soft(x, E["edge"]); return e+(line(x, E["glass"])-.02-e)*np.clip((E["edge"][-1][0]-abs(x))/.03, 0, 1)
def bonnet(B, E):
    """the bonnet drops evenly from from_y back to the line edge (|x|, y) at the height z (|x|, z); the last "depth" metres are new, and a black strip closes the gap to the glass (glass: |x|, y where that starts)"""
    P, tri, uv, A, part = B; P = P.copy(); X = E["edge"][-1][0]; c = P[tri].mean(1); pn = unit(np.cross(P[tri[:, 1]]-P[tri[:, 0]], P[tri[:, 2]]-P[tri[:, 0]])); f = tail(P, E); up = pn[:, 2] > .5; near = (abs(c[:, 0]) < X) & (c[:, 2] > .55)
    g = P[np.unique(tri[(part == "Glass") & (c[:, 1] > .55)])]; Q = lambda x, y: np.stack([0*x+1, y, x*x, y*y, x*x*y, x**4], 1); G = np.linalg.lstsq(Q(g[:, 0], g[:, 1]), g[:, 2], rcond=None)[0]; glass = lambda x, y: Q(x, y)@G
    paint, black = plain(B, (part == "Paint") & near & up & (c[:, 1] > 1), 0), plain(B, (part == "Trim") & near & (c[:, 1] < 1), 1)
    gone = near & (face(f, tri) > 0) & (c[:, 1] > back(c[:, 0], E)) & np.isin(part, ("Paint", "Trim"))
    es = lambda k: {tuple(sorted(e)) for t in tri[k].tolist() for e in (t[:2], t[1:], t[::2])}; to = {}
    for a, b in sorted(es(~gone & near & (part == "Paint")) & es(gone)):                                  # the line between the old bonnet and what goes, walked from left to right
        if (abs(P[[a, b], 0]) < X-.004).any(): to.setdefault(a, []).append(b); to.setdefault(b, []).append(a)
    if not to: raise SystemExit("STOP: bonnet_edge: the line edge + depth does not cross the bonnet")
    mid = min(to, key=lambda v: abs(P[v, 0])); todo, came = [(0, mid, mid)], {}
    while todo:                                                        # the shortest ways from the middle, so no side branches
        d, v, o = heapq.heappop(todo)
        if v not in came: came[v] = o; [heapq.heappush(todo, (d+np.linalg.norm(P[v]-P[q]), q, v)) for q in to.get(v, []) if q not in came]
    def way(v): return [v] if came[v] == v else [v]+way(came[v])
    rim = way(min(came, key=lambda v: P[v, 0]))+way(max(came, key=lambda v: P[v, 0]))[-2::-1]
    low = lambda v: P[v, 2] < soft(P[v, 0], E["z"])-.006               # the ends must not run down the folded side of the bonnet
    while rim and low(rim[0]): rim = rim[1:]
    while rim and low(rim[-1]): rim = rim[:-1]
    if len(rim) < 20 or P[rim[0], 0] > .04-X or P[rim[-1], 0] < X-.04: raise SystemExit("STOP: bonnet_edge: no clean line across the bonnet, %s" % P[rim, 0].round(2).tolist())
    tri, uv, part = tri[~gone], uv[~gone], part[~gone]; full = [rim[0]]                                # wide steps in that line get points in between, and the triangle ahead of each a fan to them
    for a, b in zip(rim[:-1], rim[1:]):
        r = int(np.ceil(np.linalg.norm(P[a]-P[b])/.04)); own = np.where((tri == a).any(1) & (tri == b).any(1))[0]
        if r > 1 and len(own) == 1:
            i = own[0]; u = uv[i][list(tri[i]).index(a)]; q = [a, *range(len(P), len(P)+r-1), b]; w = np.arange(1, r)[:, None]/r; o = next(v for v in tri[i] if v not in (a, b)); turn = list(tri[i]).index(b) == (list(tri[i]).index(a)+1) % 3
            P = np.r_[P, P[a]*(1-w)+P[b]*w]; A = {j: np.r_[v, v[a]*(1-w)+v[b]*w if v.ndim > 1 else v[a]*(1-w[:, 0])+v[b]*w[:, 0]] for j, v in A.items()}; new = np.array([[g, h, o] if turn else [h, g, o] for g, h in zip(q[:-1], q[1:])])
            tri = np.r_[np.delete(tri, i, 0), new]; part = np.r_[np.delete(part, i), np.full(r, "Paint", part.dtype)]; uv = np.r_[np.delete(uv, i, 0), np.tile(u, (r, 3, 1))]; full += q[1:-1]
        full.append(b)
    rim = np.array(full); c = P[tri].mean(1); near = (abs(c[:, 0]) < X) & (c[:, 2] > .55); pn = unit(np.cross(P[tri[:, 1]]-P[tri[:, 0]], P[tri[:, 2]]-P[tri[:, 0]])); up = pn[:, 2] > .5; f = tail(P, E)
    x, y0, z0 = P[rim].T; e = soft(x, E["edge"]); ref = P[np.unique(tri[(part == "Paint") & up & near])]; ref = ref[tail(ref, E) < 0]; g_ = np.linspace(0, X, 200); o_ = np.argsort(x)
    even = lambda v: (lambda k: k@((np.interp(g_, x[o_], v[o_])+np.interp(-g_, x[o_], v[o_]))/2)/k.sum(1))(np.exp(-.5*((g_[:, None]-g_)/.02)**2)); ev = lambda q, x: np.interp(abs(x), g_, q)      # the same left and right, smooth over 2 cm
    m = []
    for a, b in zip(x, y0): q = ref[(abs(ref[:, 0]-a) < .06) & (ref[:, 1] < b+.15) & (ref[:, 1] >= b-1e-3)]; m.append(np.linalg.lstsq(np.c_[np.ones(len(q)), q[:, 0]-a, q[:, 1]-b], q[:, 2], rcond=None)[0][2])
    m = ev(even(np.array(m)), x); want = soft(x, E["z"]); D = even(z0+m*(e-y0)-want); fy = E["from_y"]
    t = lambda x, y: np.clip((fy-y)/(fy-soft(x, E["edge"])), 0, 1.2)
    drop = lambda x, y: ev(D, x)*t(x, y)**2*(abs(x) < X)*(y < fy); k = np.unique(tri[near & (c[:, 1] < fy+.05) & (c[:, 1] > .8) & np.isin(part, ("Paint", "Trim"))]); k = k[(P[k, 1] < fy) & (abs(P[k, 0]) < X) & (P[k, 1] > soft(P[k, 0], E["edge"])) & (f[k] < .02)]
    h = 1e-3; a, b = P[k, 0], P[k, 1]; n = A["N"][k]; gx, gy = (drop(a+h, b)-drop(a-h, b))/2/h, (drop(a, b+h)-drop(a, b-h))/2/h
    N = A["N"].copy(); N[k] = unit(n+n[:, 2:]*np.stack([gx, gy, 0*gx], 1)); P[k, 2] -= drop(a, b); A = {**A, "N": N}
    rest = z0+m*(e-y0)-ev(D, x)-want; rows = [np.stack([x, y0+(e-y0)*s, z0+m*(e-y0)*s-drop(x, y0+(e-y0)*s)-rest*s*s], 1) for s in np.linspace(0, 1, 7)]
    print("bonnet edge: columns", len(x), "lowered at most %.1f cm" % (100*ev(D, x).max()), "largest uneven rest %.1f mm" % (1000*abs(rest).max()))
    V, F, n = loft(rows); w = len(x); o = len(P); P = np.r_[P, V[w:]]; A = {j: np.r_[v, n[w:] if j == "N" else np.zeros((len(V)-w,)+v.shape[1:])] for j, v in A.items()}
    ids = np.r_[rim, np.arange(o, len(P))]; F = ids[F]; tri = np.r_[tri, F]; uv = np.r_[uv, np.tile(paint, (len(F), 3, 1))]; part = np.r_[part, np.full(len(F), "Paint", part.dtype)]; B = P, tri, uv, A, part      # welded to the old bonnet
    s = np.linspace(-X, X, 31); e, z, q = soft(s, E["edge"]), soft(s, E["z"]), back(s, E)-.002
    lip = np.stack([s, e, z], 1); low = lip-[0, 0, .010]; V, F, _ = loft([lip, low]); B = add(B, V, F, np.tile([0, -1., 0], (len(V), 1)), paint, "Paint")      # the bonnet's own edge, 1 cm thick
    V, F, n = loft([low+[0, .02, 0], low]+[np.stack([s, e+(q-e)*r, (z-.010)*(1-r)+np.minimum(glass(s, q)-.003, z+.03)*r], 1) for r in (.5, 1)]); return add(B, V, F, n, black, "Trim")
def surface(a, s):
    """y and the normal on a panel's surface: even left and right, straight up and down"""
    return lambda x, z: a[0]+a[1]*x*x+a[2]*z+a[3]*x**4, lambda x, z: unit(np.stack([-s*(2*a[1]*x+4*a[3]*x**3), 0*x+s, 0*x-s*a[2]], 1))
def panel(B, q):
    """a smooth, even surface inside an outline (|x|, z): Meshy's points are moved onto it, or with "new" its faces are replaced (honeycomb holes, a raised plate) by one that reaches "grow" farther, behind the edges of the opening -> the body, the surface for shade()"""
    P, tri, uv, A, part = B; P = P.copy(); c = P[tri].mean(1); s = np.sign(q["y"][0]); cr = np.cross(P[tri[:, 1]]-P[tri[:, 0]], P[tri[:, 2]]-P[tri[:, 0]]); o = np.array(q["outline"], float)
    mine = np.isin(part, ("Trim", "Tailgate_T")); k = mine & (seams.sdf(np.c_[abs(c[:, 0]), c[:, 2]], o) > 0) & (c[:, 1] > q["y"][0]) & (c[:, 1] < q["y"][1])
    F = lambda x, z: np.stack([0*x+1, x*x, z, x**4], 1); i = np.where(k & (unit(cr)[:, 1]*s > .6))[0]; w = np.sqrt(np.linalg.norm(cr[i], axis=1)); ok = np.ones(len(i), bool)
    if len(i) < 10: raise SystemExit("STOP: flat panel %r in car.json is not on the body" % q["name"])
    for _ in range(6): a = np.linalg.lstsq(F(c[i, 0], c[i, 2])[ok]*w[ok, None], c[i, 1][ok]*w[ok], rcond=None)[0]; r = abs(F(c[i, 0], c[i, 2])@a-c[i, 1]); ok = r <= max(.003, np.quantile(r, .7))
    a[0] -= s*q.get("recess", 0); Y, nrm = surface(a, s); look = {"outline": q["outline"], "a": a.tolist(), "s": float(s)}
    if q.get("new"):
        g = q.get("grow", 0); lo, hi = o.min(0), o.max(0); z = np.linspace(lo[1], hi[1], 6); xs = np.linspace(0, hi[0], 400); half = np.array([xs[seams.sdf(np.c_[xs, 0*xs+np.clip(v, lo[1]+1e-4, hi[1]-1e-4)], o) > -1e-3].max() for v in z])+g
        z[0] -= g; z[-1] += g; x = np.linspace(-1, 1, 25); V, f, _ = loft([np.stack([x*h, Y(x*h, 0*x+v), 0*x+v], 1) for h, v in zip(half, z)]); print("flat panel", q["name"], "replaced faces", k.sum())
        return add((P, tri[~k], uv[~k], A, part[~k]), V, f, nrm(V[:, 0], V[:, 2]), plain(B, k, 1), "Trim"), look
    v = np.unique(tri[k]); v = v[~np.isin(v, tri[~mine])]; v = v[seams.sdf(np.c_[abs(P[v, 0]), P[v, 2]], o) > 0]; d = Y(P[v, 0], P[v, 2])-P[v, 1]; v, d = v[abs(d) < .02], d[abs(d) < .02]; P[v, 1] += d; N = A["N"].copy(); N[v] = nrm(P[v, 0], P[v, 2])
    print("flat panel", q["name"], "points", len(v), "moved at most %.1f mm" % (1000*abs(d).max())); return (P, tri, uv, {**A, "N": N}, part), look
def shade(me, looks):
    """after the reduction (lowpoly.py): the panels' exact normals on the few big triangles that are left"""
    cor = np.array([n.vector for n in me.corner_normals]); co = np.array([v.co for v in me.vertices]); C = np.array([p.center for p in me.polygons]); M = np.array([p.normal for p in me.polygons])
    for q in looks:
        Y, nrm = surface(q["a"], q["s"]); k = (seams.sdf(np.c_[abs(C[:, 0]), C[:, 2]], q["outline"]) > -.015) & (abs(Y(C[:, 0], C[:, 2])-C[:, 1]) < .008) & (M[:, 1]*q["s"] > .8)
        for i in np.where(k)[0]: p = me.polygons[i]; v = co[list(p.vertices)]; cor[list(p.loop_indices)] = nrm(v[:, 0], v[:, 2])
    me.normals_split_custom_set(cor.tolist()); me.update()
def dome(x, y): return np.stack([(x/.5)**(2*i)*((y-1.5)/.5)**j for i in range(3) for j in range(6) if 2*i+j < 7], 1)          # the same left and right
def dome_in(x, y, q): w = np.clip(np.minimum(np.interp(y, *np.array(q["half"], float).T)-abs(x), np.minimum(y-q["y"][0], q["y"][1]-y))/q["blend"], 0, 1); return w*w*(3-2*w)
def dome_at(a, x, y, q):
    """height and normal of the even bonnet, and how much it counts: 1 inside, softly 0 at its border"""
    h = 1e-3; z = dome(x, y)@a; n = unit(np.stack([-(dome(x+h, y)-dome(x-h, y))@a/2/h, -(dome(x, y+h)-dome(x, y-h))@a/2/h, 0*x+1], 1)); return z, n, dome_in(x, y, q)
def even_bonnet(P, N, tri, q):
    """one smooth surface, even left and right, over the whole bonnet; it is fitted to what lies outside "recess" [|x|, y from, y to], so that sunk field is filled -> points, normals, the surface"""
    c = np.cross(P[tri[:, 1]]-P[tri[:, 0]], P[tri[:, 2]]-P[tri[:, 0]]); area = np.linalg.norm(c, axis=1); x, y, z = P[tri].mean(1).T; k = np.where((c[:, 2] > .6*area) & (dome_in(x, y, q) > 0) & (z > np.interp(y, *np.array(q["above"], float).T)))[0]
    B = np.array([(i, j, 5-i-j) for i in range(6) for j in range(6-i)])/5; X = np.einsum('bk,nkj->nbj', B, P[tri[k]]).reshape(-1, 3); W = np.repeat(np.sqrt(area[k]), len(B)); r = q["recess"]; ok = ~((abs(X[:, 0]) < r[0]) & (X[:, 1] > r[1]) & (X[:, 1] < r[2])) & (dome_in(X[:, 0], X[:, 1], q) > 0); X, W = X[ok], W[ok]; ok = np.ones(len(X), bool)
    for _ in range(8): a = np.linalg.lstsq(dome(X[ok, 0], X[ok, 1])*W[ok, None], X[ok, 2]*W[ok], rcond=None)[0]; d = abs(dome(X[:, 0], X[:, 1])@a-X[:, 2]); ok = d <= max(.003, np.quantile(d, .85))
    r = d; z, n, w = dome_at(a, P[:, 0], P[:, 1], q); d = z-P[:, 2]; k = (w > 0) & (abs(d) < .09) & (P[:, 2] > np.interp(P[:, 1], *np.array(q["above"], float).T)); P, N = P.copy(), N.copy(); P[k, 2] += (w*d)[k]; N[k] = unit(N[k]*(1-w[k, None])+n[k]*w[k, None])
    print("even bonnet: points", k.sum(), "raised at most %.1f cm, lowered at most %.1f cm" % (100*(w*d)[k].max(), -100*(w*d)[k].min()), "fit outside the recess: half within %.1f mm" % (1000*np.median(r))); return P, N, a.tolist()
def shade_bonnet(me, a, q):
    """after the reduction (lowpoly.py): that surface's exact normals on the big triangles"""
    cor = np.array([n.vector for n in me.corner_normals]); co = np.array([v.co for v in me.vertices]); z, n, w = dome_at(a, co[:, 0], co[:, 1], q); on = (w > 0) & (abs(z-co[:, 2]) < .006)
    for p in me.polygons:
        if p.normal[2] > .5:
            for l, v in zip(p.loop_indices, p.vertices):
                if on[v]: cor[l] = unit(cor[l]*(1-w[v])+n[v]*w[v])
    me.normals_split_custom_set(cor.tolist()); me.update()
def clean(low, high, size=.015, bend=.8):
    """after the reduction: around every point the faces that bend less than about 37 degrees share one normal, the dense surface's average within some 2 size that looks the same way"""
    X, N, A = [], [], []
    for m in high: t = np.array([p.vertices[:] for p in m.polygons]); h = np.empty(len(m.vertices)*3); m.attributes["hpn"].data.foreach_get("vector", h); X.append(np.array([p.center for p in m.polygons])); N.append(unit(h.reshape(-1, 3)[t].mean(1))); A.append(np.array([p.area for p in m.polygons]))
    X, N, A = np.concatenate(X), np.concatenate(N), np.concatenate(A); kd = KDTree(len(X)); [kd.insert(x, i) for i, x in enumerate(X)]; kd.balance(); at = {}; key = lambda c: tuple(round(v, 5) for v in c)
    for a, m in enumerate(low):
        for p in m.polygons:
            for l, v in zip(p.loop_indices, p.vertices): at.setdefault(key(m.vertices[v].co), []).append((a, l, p.area, np.array(p.normal)))
    cor = [np.array([n.vector for n in m.corner_normals]) for m in low]
    for c, q in at.items():
        q.sort(key=lambda r: -r[2]); left = q; near = np.array([(i, d) for _, i, d in kd.find_range(c, 3*size)]).reshape(-1, 2); i = near[:, 0].astype(int); w = A[i]*np.exp(-.5*(near[:, 1]/size)**2)
        while left:                                                    # groups, the biggest face first
            g = left[0][3]
            for _ in range(3): own = [r for r in left if r[3]@g > bend] or left[:1]; g = unit(sum(r[3]*r[2] for r in own)+1e-12*own[0][3])
            k = N[i]@g > bend; n = unit((N[i[k]]*w[k, None]).sum(0)) if w[k].sum() > 1e-7 else g; ids = {(r[0], r[1]) for r in own}; left = [r for r in left if (r[0], r[1]) not in ids]
            for a, l in ids: cor[a][l] = n
    for m, n in zip(low, cor): m.normals_split_custom_set(n.tolist()); m.update()
