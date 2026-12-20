# Opt-in body smoothing ("smooth_body" in car.json), called by split.py on the dense body, before it is reduced.
# Every free point moves along its normal towards a curved patch fitted through its surroundings: bumps and waves go, the car's own curves stay.
# Part borders, arch edges and creases stay exactly where they are.
import numpy as np
from mathutils.kdtree import KDTree
SIZE, EDGE, GRID, SHADE = .10, .03, .02, .03                           # metres: patch, how far around a fixed point the rest is held back, sample spacing, shading radius
LIKE = np.cos(np.radians(35))                                          # surfaces that count as one
unit = lambda v: v/(np.linalg.norm(v, axis=-1, keepdims=True)+1e-12)
def tree(X):
    t = KDTree(len(X)); [t.insert(x, i) for i, x in enumerate(X)]; t.balance(); return t
def samples(P, tri):
    """the faces averaged on a grid, so dense spots do not count more: places, normals, areas"""
    c = .5*np.cross(P[tri[:, 1]]-P[tri[:, 0]], P[tri[:, 2]]-P[tri[:, 0]]); a = np.linalg.norm(c, axis=1); m = P[tri].mean(1); ok = a > 1e-10; c, a, m = c[ok], a[ok], m[ok]
    _, k = np.unique(np.c_[np.floor(m/GRID), np.round(unit(c))].astype(int), axis=0, return_inverse=True); k = k.ravel(); s = lambda v: np.bincount(k, v)
    A = s(a); return np.stack([s(a*m[:, i]) for i in range(3)], 1)/A[:, None], unit(np.stack([s(c[:, i]) for i in range(3)], 1)), A
def smooth(P, tri, N, fixed, strength, max_move_cm, crease_deg=25):
    """P points, tri the faces of the shop-coloured parts, N normals, fixed = mask of points that may not move -> points, normals, largest move in cm; a bend sharper than crease_deg within 12 mm is a crease"""
    use = np.unique(tri); N = unit(N); X, XN, A = samples(P, tri); kx, kp = tree(X), tree(P[use]); m = max_move_cm/100; Q = P.copy()
    sharp = np.cos(np.radians(crease_deg)); crease = np.array([v for v in use if any(N[use[i]]@N[v] < sharp for _, i, _ in kp.find_range(P[v], .012))], int); hold = np.unique(np.r_[use[fixed[use]], crease]); far = tree(P[hold])
    for v in use:
        w = min(far.find(P[v])[2]/EDGE, 1) if len(hold) else 1
        if w <= 0: continue
        n = N[v]; q = np.array([i for _, i, _ in kx.find_range(P[v], 2*SIZE)], int); q = q[XN[q]@n > LIKE]; d = X[q]-P[v]; h = d@n
        e = unit(np.cross(n, [1, 0, 0] if abs(n[0]) < .8 else [0, 1, 0])); x, y = d@e/SIZE, d@np.cross(n, e)/SIZE
        g = np.sqrt(A[q]*np.exp(-2*(x*x+y*y)))*(abs(h) < .08); F = np.c_[np.ones_like(x), x, y, x*x, x*y, y*y]
        if (g > 0).sum() < 12: continue
        s = strength*np.linalg.lstsq(F*g[:, None], h*g, rcond=1e-3)[0][0]; Q[v] = P[v]+n*m*np.tanh(s/m)*w*w*(3-2*w)      # tanh: the limit is reached softly, without a step
    X, XN, A = samples(Q, tri); kx = tree(X); out = N.copy()
    for v in use:                                                      # clean shading: area-weighted average of what looks the same way
        q = [(i, r) for _, i, r in kx.find_range(Q[v], 2*SHADE) if XN[i]@N[v] > LIKE]
        if q: i, r = np.array(q).T; i = i.astype(int); out[v] = unit((XN[i]*(A[i]*np.exp(-2*(r/SHADE)**2))[:, None]).sum(0)+1e-12*N[v])
    mv = np.linalg.norm(Q-P, axis=1)[use]*100; assert mv.max() <= max_move_cm and (Q[fixed] == P[fixed]).all()
    print("SMOOTH", len(use), "points,", len(crease), "on creases,", "moved mean %.2f cm, 95 %% under %.2f cm, max %.2f cm" % (mv.mean(), np.percentile(mv, 95), mv.max())); return Q, out, float(mv.max())
