# Opt-in new top surfaces ("sheets" in car.json), called by split.py on the dense body and by lowpoly.py for the shading. Two smooth surfaces z(|x|, y), the same left and right:
# "inner" (roof, rear window, deck) up to the line, "outer" (side rails, fender tops) beyond it, a narrow wall between them where they differ in height.
# They replace Meshy's own shape there, so a car needs the owner's word for it.
import numpy as np
import rebuild, seams
from mathutils.geometry import delaunay_2d_cdt
unit = lambda v: v/(np.linalg.norm(v, axis=-1, keepdims=True)+1e-12)
def basis(t, at, d):
    """uniform cubic B-spline: the values (d=1: slopes) of the functions at t; at = [start, step, how many]"""
    s, h, n = at; u = (t-s)/h; i = np.clip(np.floor(u).astype(int), 0, n-4); f = u-i; B = np.zeros((len(u), n)); r = np.arange(len(u))
    w = [(1-f)**3/6, (3*f**3-6*f*f+4)/6, (-3*f**3+3*f*f+3*f+1)/6, f**3/6] if not d else [-(1-f)**2/2/h, (3*f*f-4*f)/2/h, (-3*f*f+2*f+1)/2/h, f*f/2/h]
    for k in range(4): B[r, i+k] = w[k]
    return B
class Sheets:
    def __init__(s, q): s.q = q; s.wall = q["wall"]
    def one(s, k, ax, y):
        """height and upward normal (for x > 0) of one of the two surfaces"""
        q = s.q[k]; c = np.array(q["c"]); f = lambda a, b: np.einsum('ni,ij,nj->n', basis(ax, q["x"], a), c, basis(y, q["y"], b)); return f(0, 0), unit(np.stack([-f(1, 0), -f(0, 1), 1+0*ax], 1))
    def line(s, y): return np.interp(y, *np.array(s.q["line"], float).T)
    def full(s, y): return np.interp(y, *np.array(s.q["side"], float)[:, :2].T)
    def at(s, X):
        """for points X: new height, normal, how much of it counts (1 = all), across the wall (0 = inner edge, 1 = outer edge)"""
        x, y = abs(X[:, 0]), X[:, 1]; (zi, ni), (zo, no) = s.one("inner", x, y), s.one("outer", x, y); t = (x-s.line(y))/s.wall; u = np.clip(t, 0, 1)
        q = np.array(s.q["side"], float); fade = lambda v, a, b: (lambda k: 1-k*k*(3-2*k))(np.clip((v-a)/(b-a), 0, 1)); (a, b), (c, d) = s.q["front"]
        n = np.where(u[:, None] < .5, ni, no)*np.where(X[:, :1] < 0, [-1, 1, 1], 1); return zi*(1-u)+zo*u, n, np.where(t <= 0, fade(y, a, b), fade(y, c, d)*fade(x, s.full(y), np.interp(y, q[:, 0], q[:, 2]))), t
    def place(s, P, N):
        """the first time: moves the skin onto the surfaces; -> P, N, 1 for every point that lies on them"""
        z, n, w, t = s.at(P); lo, hi = [f(s.one("inner", abs(P[:, 0]), P[:, 1])[0], s.one("outer", abs(P[:, 0]), P[:, 1])[0]) for f in (np.minimum, np.maximum)]; m, mo = s.q["reach"]
        near = np.where(abs(t-.5) < 2.5, (P[:, 2] > lo-m) & (P[:, 2] < hi+m), abs(z-P[:, 2]) < np.where(t < 0, m, mo)); k = (w > 0) & near & (N[:, 2] > -.3); P, N = P.copy(), N.copy()
        print("sheets: points", k.sum(), "moved mean %.1f mm, 99 %% under %.1f mm" % (1e3*abs(w*(z-P[:, 2]))[k].mean(), 1e3*np.quantile(abs(w*(z-P[:, 2]))[k], .99))); P[k, 2] += (w*(z-P[:, 2]))[k]; N[k] = unit(N[k]*(1-w[k, None])+n[k]*w[k, None]); return P, N, k.astype(float)
    def back(s, P, N, on, border):
        """after the border lines were smoothed: those points exactly onto the surfaces again, the two edges of the wall exactly onto their lines"""
        P, N = P.copy(), N.copy(); k = np.where(on > .999)[0]; l = s.line(P[k, 1])
        for e in (l, l+s.wall): j = border[k] & (abs(abs(P[k, 0])-e) < .3*s.wall); P[k[j], 0] = np.sign(P[k[j], 0])*e[j]
        z, n, w, _ = s.at(P[k]); j = w > .999; P[k[j], 2] = z[j]; N[k[j]] = n[j]; return P, N
    def grid(s, B, lock, name):
        """one part's piece of the surfaces (faces called <name>+), meshed again: its border points stay, even rows of points inside. "fill": top-view outlines that become new skin as a whole, whatever holes and flaps Meshy left there"""
        P, tri, uv, A, part = B; sel = part == name+"+"; st = s.q["step"].get(name, .08); fill = [rebuild.step(q+q[:1], st)[:-1]*[sg, 1] for q in [s.q.get("fill", {}).get(name)] if q for sg in (1, -1)]
        m = P[tri].mean(1); flap = np.isin(part, ("Paint", "Trim")) & np.any([seams.near(m[:, :2], q) > 0 for q in fill]+[0*m[:, 0] > 0], 0) & (abs(s.at(m)[0]-m[:, 2]) < s.q["reach"][0])
        e = np.sort(tri[sel][:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), 1); e, c = np.unique(e, axis=0, return_counts=True); e = e[c % 2 == 1]; ids = np.unique(e); e = np.searchsorted(ids, e); V = P[ids, :2]; a, b = V[e[:, 0]], V[e[:, 1]]
        def inside(X): return np.any([(((a[None, :, 1] > X[:, None, 1]) != (b[None, :, 1] > X[:, None, 1])) & (X[:, None, 0] < a[None, :, 0]+(X[:, None, 1]-a[None, :, 1])/np.where(b[:, 1] == a[:, 1], 1e-12, b[:, 1]-a[:, 1])*(b[None, :, 0]-a[None, :, 0]))).sum(1) % 2 == 1]+[seams.sdf(X, q) > 0 for q in fill], 0)
        def far(X, a, b): u = b-a; w = X[:, None]-a[None]; t = np.clip((w*u).sum(2)/((u*u).sum(1)+1e-15), 0, 1); return np.linalg.norm(w-t[..., None]*u, axis=2).min(1)
        gone = np.any([seams.sdf(V, q) > 1e-4 for q in fill]+[V[:, 0] > 9], 0); E = e[~gone[e].all(1)].tolist(); pts = V.tolist(); y = np.arange(P[ids, 1].min()-st, P[ids, 1].max()+st, st)
        for q in fill: n = len(pts); pts += q.tolist(); E += [[n+i, n+(i+1) % len(q)] for i in range(len(q))]
        a_, b_ = [np.array(pts)[[q[i] for q in E]] for i in (0, 1)]
        for sg in (-1, 1):                                                 # the two edges of the wall are edges of the mesh
            for o in (0, s.wall):
                L = np.c_[sg*(s.line(y)+o), y]; L = L[inside(L)]; L = L[far(L, a_, b_) > .4*s.wall] if len(L) else L; q = [(v[1], i) for i, v in enumerate(V) if v[0]*sg > 0 and abs(v[0]*sg-s.line(v[1])-o) < 5e-4 and not gone[i]]+[(v[1], len(pts)+i) for i, v in enumerate(L)]; q.sort(); pts += L.tolist()
                m = [(np.array(pts[i])+pts[j])/2 for (_, i), (_, j) in zip(q, q[1:])]; E += [[i, j] for (_, i), (_, j), k in zip(q, q[1:], inside(np.array(m)) if m else []) if k]
        X = np.array(pts); q = np.array(E); G = np.stack(np.meshgrid(np.r_[-np.arange(st/2, 1, st)[::-1], np.arange(st/2, 1, st)], y), -1).reshape(-1, 2); G = G[inside(G)]; G = G[far(G, X[q[:, 0]], X[q[:, 1]]) > .5*st]; pts += G.tolist()
        used = np.unique(np.r_[np.array(E).ravel(), np.arange(len(pts)-len(G), len(pts))]); new = -np.ones(len(pts), int); new[used] = np.arange(len(used)); E = new[np.array(E)].tolist()          # points inside the fill are gone
        v, _, F, ov, _, _ = delaunay_2d_cdt([tuple(pts[i]) for i in used], E, [], 0, 1e-6); v = np.array(v); F = np.array([f if np.cross(v[f[1]]-v[f[0]], v[f[2]]-v[f[0]]) > 0 else f[::-1] for f in F]); q = v[F]; F = F[inside(q.mean(1)) & (abs(np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0])) > 2e-4*np.linalg.norm(q-np.roll(q, 1, 1), axis=2).max(1))]          # needles along a straight border would fold its edge
        X = np.c_[v, np.zeros(len(v))]; X[:, 2], n = s.at(X)[:2]; idx = np.array([next((ids[used[i]] for i in o if used[i] < len(ids)), len(P)+j) for j, o in enumerate(ov)]); one = uv[sel][0]; sel |= flap
        print("sheets:", name, sel.sum(), "faces ->", len(F), "border points", len(ids), "flaps", flap.sum()); A = {k: np.r_[q, n if k == "N" else np.ones((len(v),)+q.shape[1:])] for k, q in A.items()}
        return (np.r_[P, X], np.r_[tri[~sel], idx[F]], np.r_[uv[~sel], np.repeat(one[None], len(F), 0)], A, np.r_[part[~sel], np.full(len(F), name, part.dtype)]), np.r_[lock, np.ones(len(v), bool)]
    def across(s, p, f):
        """the normal of the wall between the two surfaces at its point p, on the side of f: even along its length, however its triangles lie"""
        y = p[1]+np.array([-.01, .01]); l = s.line(y); a, b = s.one("inner", l, y)[0], s.one("outer", l+s.wall, y)[0]; n = unit(np.cross([s.wall, 0, (b-a).mean()], [l[1]-l[0], .02, ((a+b)/2)[1]-((a+b)/2)[0]]))*[-1 if p[0] < 0 else 1, 1, 1]; return n if n@f > 0 else -n
    def shade(s, me):
        """the surfaces' own normals on every corner of the reduced part that lies on them"""
        X = np.array([v.co for v in me.vertices]); z, _, w, _ = s.at(X); ok = (abs(z-X[:, 2]) < 2e-4) & (w > .999); n = np.array([c.vector for c in me.corner_normals]); m = 0
        C = np.array([p.center for p in me.polygons]); side = s.at(C)[3] < .5
        for p, i in zip(me.polygons, side):
            f = np.array(p.normal); wall = ok[list(p.vertices)].all()
            for l, j in zip(p.loop_indices, p.vertices):
                if ok[j]: q = s.one("inner" if i else "outer", abs(X[j:j+1, 0]), X[j:j+1, 1])[1][0]*[-1 if X[j, 0] < 0 else 1, 1, 1]; n[l] = q if q@f > .85 else s.across(X[j], f) if wall else n[l]; m += 1
        me.normals_split_custom_set(n.tolist()); me.update(); print("sheets: shaded", me.name, m, "corners")
