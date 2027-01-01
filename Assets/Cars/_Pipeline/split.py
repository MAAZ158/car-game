# Step 1: blender -b <Car>_raw.blend --python split.py -- <car folder> -> <Car>_split.blend (high-poly parts, HP_*). All positions come from car.json.
# Fits the Meshy body to the chassis, removes the badges (geometry + texture) and cuts it into parts along the
# texture's own colour borders (marching triangles, so the edges follow the colour and not the triangles).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import seams
PAINT, BLACK = np.array(C["paint"]["colour"]), np.array(C["black"]); PW = np.array(C["paint"]["weights"], float); PT = C["paint"]["threshold"]      # paint = where colour . PW > PT
FILL = {"paint": PAINT, "black": BLACK}; LAMP = C["lamps"]; NEUTRAL = abs(PW.sum()) > 1e-6                      # white, grey or black paint has no hue to go by
src = bpy.data.objects["HP_Body"]; co, tri, uv = arr(src.data); P = fit(co); T = load_tex(source("*_texture.png")).copy()

for q in C.get("remove", []):                                          # loose pieces Meshy added, like a plate in front of the grille; what lies behind them shows again
    b = np.array(q["box"]).reshape(3, 2); c = P[tri].mean(1); k = ((c > b[:, 0]) & (c < b[:, 1])).all(1); print("removed", q["name"], k.sum(), "faces"); tri, uv = tri[~k], uv[~k]
    if not k.any(): raise SystemExit("STOP: remove %r in car.json touches nothing" % q["name"])
if C.get("hidden"):                                                    # opt-in, for a Meshy body with thick double walls: faces that nobody can see from outside go, or they eat the triangles of the parts
    from mathutils.bvhtree import BVHTree
    h_ = BVHTree.FromPolygons(P.tolist(), tri.tolist()); g_ = np.arange(C["hidden"])+.5; ph = g_*np.pi*(3-5**.5); u_ = 1-2*g_/C["hidden"]; D_ = np.c_[np.sqrt(1-u_*u_)*np.cos(ph), np.sqrt(1-u_*u_)*np.sin(ph), u_]
    n_ = np.cross(P[tri[:, 1]]-P[tri[:, 0]], P[tri[:, 2]]-P[tri[:, 0]]); n_ /= np.linalg.norm(n_, axis=1)[:, None]+1e-12; c_ = P[tri].mean(1)+n_*.0015; keep = np.zeros(len(tri), bool)
    for i in range(len(tri)):
        o_ = c_[i].tolist()
        for d_ in D_[D_@n_[i] > .05]:
            if h_.ray_cast(o_, d_.tolist(), 9)[0] is None: keep[i] = True; break
    for _ in range(2): v_ = np.zeros(len(P), bool); v_[tri[keep]] = True; keep |= v_[tri].all(1)      # no pinholes
    keep |= (uv == uv[:, :1]).all((1, 2))                             # the new liner of a wheel arch stays
    print("hidden faces off", (~keep).sum(), "of", len(tri)); tri, uv = tri[keep], uv[keep]

# ---- drop the hidden inner walls (Meshy makes a thick shell): keep faces from which some ray reaches the open ----
from mathutils.bvhtree import BVHTree
bv = BVHTree.FromPolygons(P.tolist(), tri.tolist()); n0 = np.cross(P[tri[:, 1]]-P[tri[:, 0]], P[tri[:, 2]]-P[tri[:, 0]]); n0 /= np.linalg.norm(n0, axis=1)[:, None]+1e-12
K = 56; k = np.arange(K)+.5; ph = np.arccos(1-2*k/K); th = np.pi*(1+5**.5)*k; DIR = np.stack([np.cos(th)*np.sin(ph), np.sin(th)*np.sin(ph), np.cos(ph)], 1)
DIR = DIR[np.random.default_rng(1).permutation(K)]; C0 = P[tri].mean(1)+n0*2e-4; vis = np.zeros(len(tri), bool); dots = n0@DIR.T
for i in range(len(tri)):
    h = 0; c_ = C0[i].tolist()
    for j in np.where(dots[i] > .08)[0]:
        if bv.ray_cast(c_, DIR[j].tolist())[0] is None:
            h += 1
            if h == 2: vis[i] = True; break
def vote(vis):
    cnt = np.zeros(len(P)); s = np.zeros(len(P))
    for q in range(3): np.add.at(cnt, tri[:, q], 1); np.add.at(s, tri[:, q], vis)
    return (s/cnt)[tri].mean(1) > .5
for _ in range(4): vis = vote(vis)
if "clean_arch" in C or "arch_lip" in C: vis |= (uv == uv[:, :1]).all((1, 2))             # the new arch liner (one texture point per face) stays whole
print("visible faces", vis.sum(), "of", len(tri)); tri, uv = tri[vis], uv[vis]
used = np.unique(tri); re_ = -np.ones(len(P), int); re_[used] = np.arange(len(used)); P, tri = P[used], re_[tri]

# ---- badges: flatten the raised plates (thin-plate surface through the ring around each box) ----
def vnormals(P, tri):
    n = np.cross(P[tri[:, 1]]-P[tri[:, 0]], P[tri[:, 2]]-P[tri[:, 0]]); v = np.zeros_like(P)
    for k in range(3): np.add.at(v, tri[:, k], n)
    return v/(np.linalg.norm(v, axis=1)[:, None]+1e-12)
SKIN = []                                                              # open_below: points on the new skin and its normals
def plate(f):
    side, ymin, pad = np.sign(f["y"]), abs(f["y"]), f["ring"]; (x0, x1), (z0, z1) = f["x"], f["z"]; hx, ax = (x1-x0)/2, abs(P[:, 0]-(x0+x1)/2)
    q = (P[:, 1]*side > ymin) & (ax < hx+pad) & (P[:, 2] > z0-pad) & (P[:, 2] < z1+pad)
    inner = q & (ax < hx) & (P[:, 2] > z0) & (P[:, 2] < z1); ring = np.where(q & ~inner & ((P[:, 2] > z0) | (not f.get("open_below"))))[0]          # open_below: an opening right under the plate says nothing about the skin
    ring = ring[::max(1, len(ring)//700)]; X = P[ring][:, [0, 2]]; Y = P[ring, 1]
    phi = lambda a, b: (lambda r2: .5*r2*np.log(r2+1e-12))(((a[:, None]-b[None])**2).sum(2))
    n = len(X); L = np.zeros((n+3, n+3)); L[:n, :n] = phi(X, X)+np.eye(n)*1e-5; L[:n, n] = 1; L[:n, n+1:] = X; L[n, :n] = 1; L[n+1:, :n] = X.T
    w = np.linalg.solve(L, np.r_[Y, 0, 0, 0]); Q = P[inner][:, [0, 2]]
    new = phi(Q, X)@w[:n]+w[n]+Q@w[n+1:]; print("flatten plate", inner.sum(), "max move", abs(new-P[inner, 1]).max().round(4)); P[inner, 1] = new
    if f.get("open_below"): S = lambda d: phi(Q+d, X)@w[:n]+(Q+d)@w[n+1:]; g = [(S(d)-S(-d))/.004 for d in np.array([[.002, 0], [0, .002]])]; q = np.stack([-g[0], 0*g[0]+1, -g[1]], 1)*side; SKIN.append((np.where(inner)[0], q/np.linalg.norm(q, axis=1)[:, None]))
def grille(f):                                                          # badge over a grille: smooth parabola from both sides
    hx = f["x"][1]; q = (P[:, 1] > f["y"]) & (abs(P[:, 0]) < hx+f["ring"]) & (P[:, 2] > f["z"][0]) & (P[:, 2] < f["z"][1]); inner = q & (abs(P[:, 0]) < hx)
    F = lambda p: np.stack([np.ones(len(p)), p[:, 0]**2, p[:, 2], p[:, 2]**2], 1)
    P[inner, 1] = F(P[inner])@np.linalg.lstsq(F(P[q & ~inner]), P[q & ~inner, 1], rcond=None)[0]; print("flatten grille", inner.sum())
for b in C["badges"]:
    if "flatten" in b: {"grille": grille, "plate": plate}[b["flatten"]["mode"]](b["flatten"])

VIEW = {"outline": (0, 2), "side": (1, 2), "top": (0, 1)}               # the two coordinates a polygon in car.json is drawn in; x counts as |x|
def drawn(q, X):
    """the points as that polygon sees them, and the polygon"""
    k = next(k for k in VIEW if k in q); a, b = VIEW[k]; return np.c_[abs(X[:, a]) if a == 0 else X[:, a], X[:, b]], q[k]
def patch(q):
    """opt-in: cuts the outline out of the body and fills it with one smooth surface through the skin around it; no trace of a badge is left. "skip": a polygon whose points say nothing about the surface (a ragged edge); "through": points it goes through, given for the right side"""
    global P, tri, uv
    import doors, rebuild
    a, b = next(VIEW[k] for k in VIEW if k in q); k = 3-a-b; bx = np.array(q["box"]).reshape(3, 2); m = P[tri].mean(1); x, o = drawn(q, m); d = seams.near(x, seams.rounded(o)); near = ((m > bx[:, 0]) & (m < bx[:, 1])).all(1); sel = near & (d > 0)
    if not sel.any(): raise SystemExit("STOP: patch %r in car.json touches nothing" % q["name"])
    _, e = np.unique(np.sort(tri[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), 1), axis=0, return_inverse=True); e = e.reshape(-1, 3)
    for _ in range(5): sel |= (np.bincount(e[sel].ravel(), minlength=e.max()+1) > 0)[e].sum(1) > 1          # no notches in the edge, they would stay as loose flaps
    lp = max(doors.loops(tri[sel].tolist()), key=lambda l: doors.length(P, l)); L = P[lp][:, [a, b]]; ring = np.unique(np.r_[lp, tri[near & (d <= 0) & (d > -.02)].ravel()]); ring = ring if "skip" not in q else ring[seams.sdf(drawn({**q, next(v for v in VIEW if v in q): q["skip"]}, P[ring])[0], np.array(q["skip"], float)) < 0]; ring = ring[::max(1, len(ring)//500)]; fix = np.array(q.get("through", []), float).reshape(-1, 3); X = np.r_[P[ring], fix, fix*[-1, 1, 1]]; S = rebuild.plate(X[:, [a, b]], X[:, k], 1e-4)
    st = .018; g = np.stack(np.meshgrid(*[np.arange(l+st/2, h, st) for l, h in zip(L.min(0), L.max(0))]), -1).reshape(-1, 2); g = g[seams.sdf(g, L) > .4*st]; V, F, own = rebuild.mesh(np.r_[L, g], [], list(range(len(lp))))
    n = len(P); idx = np.array([lp[i] if 0 <= i < len(lp) else n+j for j, i in enumerate(own)]); X = np.empty((len(V), 3)); X[:, a], X[:, b], X[:, k] = V[:, 0], V[:, 1], S(V); c = np.cross(X[F[:, 1]]-X[F[:, 0]], X[F[:, 2]]-X[F[:, 0]]).sum(0)[k]; t = P[tri[sel]]; F = F if c*q.get("faces", np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]).sum(0)[k]) > 0 else F[:, ::-1]
    print("patch", q["name"], sel.sum(), "faces ->", len(F)); one = uv[sel][np.argmax(np.linalg.norm(uv[sel][:, 1]-uv[sel][:, 0], axis=1))]; P = np.r_[P, X]; tri = np.r_[tri[~sel], idx[F]]; uv = np.r_[uv[~sel], np.repeat(one[None], len(F), 0)]; PATCHED.append(one)
PATCHED = []
for q in C.get("patches", []): patch(q)

# ---- branding in the texture: repaint the texels of the faces in each box ----
c = P[tri].mean(1); H, W = T.shape[:2]
def texels(t, pad):
    a = uv[t]*[W, H]; lo = np.floor(a.min(0)-2).astype(int); hi = np.ceil(a.max(0)+2).astype(int)
    gx, gy = np.meshgrid(np.arange(max(lo[0], 0), min(hi[0], W)), np.arange(max(lo[1], 0), min(hi[1], H))); p = np.stack([gx+.5, gy+.5], -1)
    e1, e2 = a[1]-a[0], a[2]-a[0]; s = np.sign(e1[0]*e2[1]-e1[1]*e2[0]); ok = np.ones(gx.shape, bool)
    for k in range(3):
        d = a[(k+1) % 3]-a[k]; ok &= s*(d[0]*(p[..., 1]-a[k][1])-d[1]*(p[..., 0]-a[k][0]))/(np.hypot(*d)+1e-9) > -pad
    return gy[ok], gx[ok]
def repaint(sel, colour, pad=1.5):
    n = 0
    for t in np.where(sel)[0]: yy, xx = texels(t, pad); T[yy, xx, :3] = colour; n += len(yy)
    print("repainted faces", sel.sum(), "texels", n)
def places(ids):
    """all texels of the faces and the point on the body that each of them colours"""
    px, X = [], []
    for t in ids:
        yy, xx = texels(t, 1.5); a = uv[t]*[W, H]; w = (np.c_[xx+.5, yy+.5]-a[0])@np.linalg.pinv(np.array([a[1]-a[0], a[2]-a[0]])); px.append(np.c_[yy, xx]); X.append(P[tri[t, 0]]+w@(P[tri[t, 1:]]-P[tri[t, 0]]))
    return np.concatenate(px), np.concatenate(X)
def repaint_exact(b, colour, q={}, band=0):
    """only the texels inside the box, so the edge is straight even where the triangles are big; with a polygon in q (VIEW) only inside that too"""
    b = np.array(b).reshape(3, 2); ids = np.where((P[tri].max(1) > b[:, 0]).all(1) & (P[tri].min(1) < b[:, 1]).all(1))[0]
    if C["paint"].get("plain") and any(v in q for v in VIEW): x, o = drawn(q, P[tri[ids]].mean(1)); ids = ids[(abs(seams.near(x, seams.rounded(o))) < .05) & ~np.any([(uv[ids] == p).all((1, 2)) for p in PATCHED]+[np.zeros(len(ids), bool)], 0)]          # plain paint: only the triangles on the line need it, so they are split there; a patch has one triangle of the picture for all its faces and is cut by its shape alone
    if not len(ids): raise SystemExit("STOP: an exact box in car.json touches nothing on the body: %s" % b.tolist())
    px, X = places(ids); k = ((X > b[:, 0]) & (X < b[:, 1])).all(1)
    if any(v in q for v in VIEW):
        x, o = drawn(q, X); d = seams.sdf(x, seams.rounded(o)); j = k & (d > -band) & (d < .002)*(band > 0); T[px[j, 0], px[j, 1], :3] = PAINT; k &= d > .002*(band > 0)          # band: the parts are cut along the outline, so the paint beside it is clean and no black reaches it
    T[px[k, 0], px[k, 1], :3] = colour; print("repainted exactly, texels", k.sum())
box = lambda x0, x1, y0, y1, z0, z1: (c[:, 0] > x0) & (c[:, 0] < x1) & (c[:, 1] > y0) & (c[:, 1] < y1) & (c[:, 2] > z0) & (c[:, 2] < z1)
def mirror(X):
    """+ inside the mirrors: farther out than the line x over z, in the box y, z"""
    m = C["mirrors"]; return np.minimum.reduce([abs(X[:, 0])-np.interp(X[:, 2], *np.array(m["x"], float).T), X[:, 1]-m["y"][0], m["y"][1]-X[:, 1], X[:, 2]-m["z"][0], m["z"][1]-X[:, 2]])
if "even" in C["paint"]:                                               # Meshy painted the body in two colours: every texel brighter than this is the one paint (not on the lamps)
    k = T[..., :3]@PW > C["paint"]["even"]
    for l in LAMP.values():
        for t in np.where(box(-9, 9, *l["y"], *l["z"]) & (abs(c[:, 0]) > l["x"][0]))[0]: k[texels(t, 1.5)] = False
    T[k, :3] = PAINT; print("even paint, texels", k.sum())
if C["paint"].get("plain"): T[..., :3] = PAINT                         # opt-in: nothing of Meshy's painting stays; black comes only from the specks below
if "mirrors" in C: print("mirrors", end=": "); repaint(mirror(c) > 0, PAINT)      # owner rule: always the body colour, whatever Meshy painted there
for b in C["badges"]: print(b["name"], end=": "); repaint(box(*b["box"]), FILL[b["fill"]])
for sy in (1, -1) if not bpy.context.scene.get("fused") else ():      # red brake smears inside the wheel wells (cut-out wheels: the wells are already black, the arch is narrower)
    repaint((np.hypot(c[:, 1]-1.4*sy, c[:, 2]) < .42) & (c[:, 2] < .37) & (abs(c[:, 0]) < .955), BLACK)
for b in C["specks"]:
    print(b["name"], end=": "); colour = b.get("fill", "paint"); colour = FILL[colour] if isinstance(colour, str) else np.array(colour)
    if b.get("exact"): repaint_exact(b["box"], colour, b, b.get("cut", 0))
    else: repaint(box(*b["box"]), colour)
SIDE = C.get("side_lamps", [])                                         # small lamps on both flanks: trim with a colour of its own (lowpoly.py)
for l in SIDE:
    for s in (-1, 1): print(l["name"], end=": "); repaint_exact([*sorted((.55*s, 9*s)), -9, 9, -9, 9], l["colour"], {"side": l["outline"]})

# ---- refine: split triangles (conforming) where the texture changes inside them, so the colour borders are cut at about 8 mm, not 3 cm ----
RB = C.get("rebuild", {})                                              # opt-in new shapes (rebuild.py)
if RB: import rebuild
N = vnormals(P, tri); e_ = np.unique(np.sort(np.r_[tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]], 1), axis=0)
for _ in range(4):                                                     # calm Meshy's small surface wobbles (shading only)
    q = N.copy(); np.add.at(q, e_[:, 0], N[e_[:, 1]]); np.add.at(q, e_[:, 1], N[e_[:, 0]]); N = q/(np.linalg.norm(q, axis=1)[:, None]+1e-9)
if "even_bonnet" in C:                                                 # opt-in: one smooth surface over the bonnet (reshape.py)
    import reshape
    P, N, dome = reshape.even_bonnet(P, N, tri, C["even_bonnet"]); bpy.context.scene["even_bonnet"] = json.dumps(dome)
for i, n in SKIN: N[i] = n                                            # the plate's own sides, now folded flat into the skin, must not shade it
if C["glass"].get("flat"):                                             # windscreen: a wiper or other bumps in the glass go down onto one smooth surface
    q = C["clean_glass_edges"]; X = np.c_[abs(P[:, 0]), P[:, 1]]; k = np.where((seams.near(X, np.array(q["top"][0], float)) > 0) & (P[:, 2] > C["glass"]["z"]) & (np.max([seams.near(X, np.array(b, float)) for b in q["bars"]["top"]], 0) < 0))[0]; F = lambda x, z: np.stack([0*x+1, z, z*z, x*x, x*x*z, x**4], 1); x, y, z = P[k].T; ok = np.ones(len(k), bool)
    for _ in range(8): a = np.linalg.lstsq(F(x, z)[ok], y[ok], rcond=None)[0]; d = F(x, z)@a-y; ok = abs(d) <= max(.004, np.quantile(abs(d), .8))
    j = abs(d) < C["glass"]["flat"]; k, x, z = k[j], x[j], z[j]; P[k, 1] += d[j]; n = np.stack([-(2*a[3]*x+2*a[4]*x*z+4*a[5]*x**3), 0*x+1, -(a[1]+2*a[2]*z+a[4]*x*x)], 1); N[k] = n/np.linalg.norm(n, axis=1)[:, None]; print("flat windscreen, points", len(k), "moved at most %.1f cm" % (100*abs(d[j]).max()), "left alone", (~j).sum())
# ---- clean edges (opt-in, car.json): the colour border follows a smooth line instead of Meshy's ragged texture ----
CG, CS = C.get("clean_glass_edges"), C.get("clean_sill_edge"); INNER, LEAN = (CG or {}).get("inner", .55), (CG or {}).get("lean", .5)      # opt-in: side windows that lean far in reach closer to the middle than .55 m and face more upwards
def zones(X, n):
    """for points X with normals n: [(distance to the line, + on the black side; the points it is about; width of the clean paint next to it)], windows first"""
    out = []; ax = abs(X[:, 0])
    if CG:
        q = C["doors"].get("mirror"); foot = np.zeros(len(X), bool) if not q else (X[:, 1] > q["y"][0]-.02) & (X[:, 1] < q["y"][1]+.04) & (X[:, 2] < q["z"][1]+.02) & ((ax > q["x"]-.02) | (X[:, 1] > q["y"][1]-.04))
        for o in CG["side"]: out.append((seams.near(X[:, 1:], seams.rounded(o)), (ax > INNER) & (X[:, 2] > C["glass"]["z"]) & (abs(n[:, 0]) > LEAN) & ~foot, .03))
        for o in CG["top"]: out.append((seams.near(X[:, :2], seams.rounded(o+[[-x, y] for x, y in o[::-1] if x])), (X[:, 2] > C["glass"]["z"]) & (n[:, 2] > .3) & (abs(n[:, 0]) < .8), .03))
    if CS: out.append((CS["z"]-X[:, 2], (ax > .55) & (X[:, 1] > CS["y"][0]) & (X[:, 1] < CS["y"][1]) & (X[:, 2] > -.25) & (X[:, 2] < .1), CS["paint"]))
    return out
def clean():
    """the texture on both sides of those lines, texel by texel"""
    for i, (d, ok, band) in enumerate(zones(P[tri].mean(1), N[tri].mean(1))):
        ids = np.where(ok & (d > -band-.04))[0]
        if not len(ids): raise SystemExit("STOP: clean edge %d in car.json touches nothing on the body" % i)
        px, X = places(ids); d = zones(X, np.zeros_like(X))[i][0]; k = d > -band; T[px[k, 0], px[k, 1], :3] = np.where(d[k, None] > 0, BLACK, PAINT); print("clean edge", i, "faces", len(ids), "texels", k.sum())
clean()
for b in C["specks"]:                                                  # opt-in "last": painted once more, over what clean() put beside the windows
    if b.get("last"): print(b["name"], end=": "); repaint_exact(b["box"], FILL[b["fill"]], b, b.get("cut", 0))
BARY = np.array([[a, b, 6-a-b] for a in range(7) for b in range(7-a)])/6
for rnd in range(3):
    col = np.stack([sample(T, np.einsum('k,nkj->nj', w, uv)) for w in BARY], 1)
    br = col@PW; rg = col[..., 0]-col[..., 1]; need = (np.ptp(br, 1) > .25) | (np.ptp(rg, 1) > .2) | ((np.ptp(col[..., 1], 1) > .07) & (br.max(1) < .25))
    ed = np.sort(tri[:, [[0, 1], [1, 2], [2, 0]]], 2); ln = np.linalg.norm(P[ed[..., 0]]-P[ed[..., 1]], axis=2)
    need &= ln.max(1) > .010; ue, inv = np.unique(ed.reshape(-1, 2), axis=0, return_inverse=True); inv = inv.reshape(-1, 3)
    mark = np.zeros(len(ue), bool); mark[inv[need][ln[need] > .008]] = True
    new = np.cumsum(mark)-1+len(P); P = np.r_[P, P[ue[mark]].mean(1)]; N = np.r_[N, N[ue[mark]].mean(1)]; m3 = mark[inv]; cnt = m3.sum(1)
    Ts, Us = [tri[cnt == 0]], [uv[cnt == 0]]
    for k, pat in ((1, [(0, 3, 2), (3, 1, 2)]), (2, [(3, 1, 4), (0, 3, 4), (0, 4, 2)]), (3, [(0, 3, 5), (3, 1, 4), (5, 4, 2), (3, 4, 5)])):
        w = np.where(cnt == k)[0]; rot = {1: lambda m: m.argmax(1), 2: lambda m: (np.argmin(m, 1)+1) % 3, 3: lambda m: np.zeros(len(m), int)}[k](m3[w])
        o = (rot[:, None]+np.arange(3)) % 3; r_ = np.arange(len(w))[:, None]; t6 = np.c_[tri[w][r_, o], new[inv[w][r_, o]]]; u3 = uv[w][r_, o]
        u6 = np.concatenate([u3, (u3+u3[:, [1, 2, 0]])/2], 1)
        for q in pat: Ts.append(t6[:, q]); Us.append(u6[:, q])
    tri, uv = np.concatenate(Ts), np.concatenate(Us); print("refine", rnd, "faces", len(tri))

# ---- per-vertex smooth colour ----
nv = len(P); cnt = np.zeros(nv); vc = np.zeros((nv, 3))
for wts in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6)):
    col = sample(T, (uv*np.array(wts)[None, :, None]).sum(1)); k = int(np.argmax(wts)); np.add.at(vc, tri[:, k], col); np.add.at(cnt, tri[:, k], 1)
vc /= cnt[:, None]
E = np.unique(np.sort(np.r_[tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]], 1), axis=0); deg = np.bincount(E.ravel(), minlength=nv)
def smooth(f, n):
    for _ in range(n):
        s = np.zeros_like(f); np.add.at(s, E[:, 0], f[E[:, 1]]); np.add.at(s, E[:, 1], f[E[:, 0]]); f = .5*f+.5*s/(deg if f.ndim == 1 else deg[:, None])
    return f
dark = vc.copy(); dark[vc@PW > .2] = .105                       # glass test: paint must not bleed into it
A = {"N": N, "c": smooth(vc, 4), "p": smooth(vc, 8), "g": smooth(dark, 8)}
SHEETS = None
if "sheets" in C:                                                      # opt-in: one smooth surface each for roof, rear window and deck and for the fender tops (sheet.py)
    import sheet
    SHEETS = sheet.Sheets(C["sheets"]); P, A["N"], A["on"] = SHEETS.place(P, A["N"])

# ---- cut helper: splits every triangle that a vertex field f crosses at f = 0 ----
def cut(f, sel=None):
    global P, tri, uv, A
    f = np.where(abs(f) < 1e-6, 1e-6, f); s = f[tri] > 0; mix = s.any(1) & ~s.all(1)
    if sel is not None: mix &= sel
    newP, newA, idx, base = [], {k: [] for k in A}, {}, len(P); T2, U2 = [], []
    def mid(a, b):
        key = (min(a, b), max(a, b)); a, b = key; t = f[a]/(f[a]-f[b])
        if key not in idx:
            idx[key] = base+len(newP); newP.append(P[a]*(1-t)+P[b]*t)
            for k in A: newA[k].append(A[k][a]*(1-t)+A[k][b]*t)
        return idx[key]
    for t in np.where(mix)[0]:
        v, u, ss = tri[t], uv[t], s[t]; k = int(np.where(ss == (ss.sum() == 1))[0][0])      # k = the lone corner
        a, b, d = v[k], v[(k+1) % 3], v[(k+2) % 3]; ua, ub, ud = u[k], u[(k+1) % 3], u[(k+2) % 3]
        m, n = mid(a, b), mid(a, d); tb, td = f[a]/(f[a]-f[b]), f[a]/(f[a]-f[d]); um, un = ua+(ub-ua)*tb, ua+(ud-ua)*td
        T2 += [[a, m, n], [m, b, d], [m, d, n]]; U2 += [[ua, um, un], [um, ub, ud], [um, ud, un]]
    org = np.where(~mix)[0]; par = np.r_[org, np.repeat(np.where(mix)[0], 3)]
    tri = np.r_[tri[org], np.array(T2, int).reshape(-1, 3)]; uv = np.r_[uv[org], np.array(U2).reshape(-1, 3, 2)]
    if newP:
        P = np.r_[P, np.array(newP)]
        for k in A: A[k] = np.r_[A[k], np.array(newA[k])]
    return par
def face(f): return f[tri].mean(1)
def comps(mask):
    """connected components of the masked faces (shared edge); returns label per face (-1 outside)"""
    ids = np.where(mask)[0]; lab = -np.ones(len(tri), int); e = np.sort(np.r_[tri[ids][:, [0, 1]], tri[ids][:, [1, 2]], tri[ids][:, [2, 0]]], 1); o = np.tile(ids, 3)
    od = np.lexsort((e[:, 1], e[:, 0])); e, o = e[od], o[od]; same = (e[1:] == e[:-1]).all(1); par = np.arange(len(tri))
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for a, b in zip(o[:-1][same], o[1:][same]):
        a, b = find(a), find(b)
        if a != b: par[a] = b
    for i in ids: lab[i] = find(i)
    return lab
def area(): return .5*np.linalg.norm(np.cross(P[tri[:, 1]]-P[tri[:, 0]], P[tri[:, 2]]-P[tri[:, 0]]), axis=1)

CHROME = [lambda X, l=l: np.minimum(seams.sdf(np.c_[abs(X[:, 0]), X[:, 2]], l["outline"]), np.minimum(X[:, 1]-l["y"][0], l["y"][1]-X[:, 1])) for l in C.get("chrome", [])]
lamp = lambda p, o: np.max([seams.sdf(p, q) for q in (o if np.ndim(o[0]) == 2 else [o])], 0)      # one outline, or a list of them for separate lamps
# paint field, with the wheel wells and the underside forced to black
def paintfield():
    f = A["p"]@PW-PT
    if C["paint"].get("exact"):                                        # opt-in, with "plain" and a "cut" on every speck: black only inside the specks, whatever the size of the triangles; no blurred colour
        far = np.full(len(P), -.05)
        for b in C["specks"]:
            if "cut" in b and b.get("fill", "paint") != "paint": q = np.array(b["box"]).reshape(3, 2); X, o = drawn(b, P); far = np.maximum(far, np.minimum(seams.near(X, seams.rounded(o)), np.minimum(P-q[:, 0], q[:, 1]-P).min(1)))
        f = -8*far
    for l in LAMP.values():                                            # lamps the paint colour can't be told from: car.json gives their outline
        if "outline" in l: k = (P[:, 1] > l["y"][0]) & (P[:, 1] < l["y"][1]); f[k] = np.minimum(f[k], -8*lamp(np.c_[abs(P[k, 0]), P[k, 2]], l["outline"]))
    for l in SIDE: k = abs(P[:, 0]) > .55; f[k] = np.minimum(f[k], -8*seams.sdf(P[k, 1:], seams.rounded(l["outline"])))
    under = (P[:, 2] < -.06) & (A["N"][:, 2] < -.55); f[under] = -abs(f[under])-.05
    if "splitter" in C: lip = P[:, 1] > C["splitter"][0]; f[lip] = np.minimum(f[lip], (P[lip, 2]-C["splitter"][1])*8)          # black all the way round
    for sy in (1, -1):
        r = np.hypot(P[:, 1]-1.4*sy, P[:, 2]); ax = -(A["N"][:, 1]*(P[:, 1]-1.4*sy)+A["N"][:, 2]*P[:, 2])/(r+1e-9)
        if "arch_lip" in C: k = (r < C.get("arch_reach", .43)) & (abs(P[:, 0]) > C.get("arch_inner", 0)); f[k] = np.minimum(f[k], np.minimum(.5-ax[k], 8*(abs(P[k, 0])-C["arch_lip"]))); continue          # no steps in the field: a smooth edge where the fender turns inwards
        w = (r < .43) & (abs(P[:, 0]) < .985) & ((ax > .5) | ((abs(P[:, 0]) < .9) & (ax > .1)) | (abs(P[:, 0]) < .72)); f[w] = -abs(f[w])-.05
    for d, ok, band in zones(P, A["N"]): k = ok & (d > -band); f[k] = -8*d[k] if not C["paint"].get("exact") else np.minimum(f[k], -8*d[k])
    for b in C["specks"]:
        if "cut" not in b or C["paint"].get("exact"): continue                                    # the parts are cut along this outline, not where the blurred colour changes
        q = np.array(b["box"]).reshape(3, 2); X, o = drawn(b, P); d = seams.near(X, seams.rounded(o)); k = ((P > q[:, 0]) & (P < q[:, 1])).all(1) & (d > -b["cut"]); f[k] = 8*d[k]*(1 if b.get("fill", "paint") == "paint" else -1)
    for q in CHROME: k = q(P) > -.004; f[k] = abs(f[k])+.05                # cut out of the paint below
    return f
ARCH = [(lambda X, sy=1.4*(1 if k == "F" else -1), g=g: np.hypot(X[:, 1]-sy, X[:, 2])-g["radius"]) for k, g in C.get("clean_arch", {}).items()]
for q in ARCH:                                                         # the fender ends in a clean circle around the wheel (wheels.py put the liner just behind it)
    s_ = lambda: (abs(P[tri].mean(1)[:, 0]) > .7) & (q(P[tri].mean(1)) < .1); cut(q(P), s_()); k = ~(s_() & (face(q(P)) < 0)); k |= (uv == uv[:, :1]).all((1, 2)) if C.get("hidden") else False; tri, uv = tri[k], uv[k]
cut(paintfield()); isp = face(paintfield()) > 0
if ARCH: isp &= ~(uv == uv[:, :1]).all((1, 2))                        # the arch liner is never paint
for lim, val in ((.03, True), (.0025, False)):                       # tiny paint islands -> trim; tiny dark specks -> paint
    m = isp == val; lab = comps(m); ar = np.bincount(lab[m], area()[m], minlength=len(tri)); sm = m & (ar[np.where(lab < 0, 0, lab)] < lim); isp[sm] = not val; print("flipped", sm.sum())
part = np.where(isp, "Paint", "Trim").astype("U16")
def carve(fn, fsel, yes, minarea=0):
    global part
    par = cut(fn(), fsel()); part = part[par]; m = fsel() & (face(fn()) > 0)
    if minarea:
        lab = comps(m); ar = np.bincount(lab[m], area()[m], minlength=len(tri)); m &= ar[np.where(lab < 0, 0, lab)] >= minarea
    part[m] = yes; print(yes, m.sum(), "area", area()[m].sum().round(3))
cc = lambda: P[tri].mean(1)
trim = lambda: part == "Trim"
if "mirrors" in C:                                                     # body colour; lowpoly.py reduces them on their own and joins them to the doors' paint
    for s, n in ((-1, "L"), (1, "R")): carve(lambda: mirror(P)*(P[:, 0]*s > 0), lambda: np.isin(part, ("Paint", "Trim")) & (cc()[:, 0]*s > .7), "Mirror"+n, .002)
# wing: everything black above the hatch surface
W_ = C.get("wing")
if W_:
    DECK = lambda y: np.interp(y, *np.array(W_["deck"], float).T)
    carve(lambda: np.where(P[:, 1] < W_["cut_y"], P[:, 2]-DECK(P[:, 1])-W_["clear"], -.05), lambda: trim() & (cc()[:, 1] < W_["y"]) & (cc()[:, 2] > W_["z"]) & (abs(cc()[:, 0]) < W_["x"]), "Wing", .01)
# glass: windscreen and side windows by their lighter texture tone; the rear window is mostly shadow-dark, so by position
G = C["glass"]; GR = G["rear"]
for i in range(len(CG["side"]+CG["top"]) if CG else 0): carve(lambda: np.minimum.reduce([zones(P, A["N"])[i][0]-CG["frame"]]+[-seams.sdf(P[:, 1:] if i < len(CG["side"]) else np.c_[abs(P[:, 0]), P[:, 1]], q) for q in CG.get("bars", {}).get("side" if i < len(CG["side"]) else "top", [])]), lambda: trim() & zones(cc(), A["N"][tri].mean(1))[i][1], "Glass")      # a black frame of even width around it
if not CG: carve(lambda: A["g"][:, 1]-G["tone"], lambda: trim() & (cc()[:, 2] > G["z"]) & (cc()[:, 1] > G["y"]) & (face(A["N"][:, 1]) > -.35) & ~((abs(cc()[:, 0]) > G["mirror"][0]) & (cc()[:, 1] > G["mirror"][1])), "Glass", .02)
if not CG or "outline" in GR: carve(lambda: seams.sdf(np.c_[abs(P[:, 0]), P[:, 1]], GR["outline"]) if "outline" in GR else np.minimum(GR["half_width"]-abs(P[:, 0]), .05), lambda: trim() & (cc()[:, 1] < GR["y"][1]) & (cc()[:, 1] > GR["y"][0]) & (cc()[:, 2] > GR["z"]) & (face(A["N"][:, 2]) > .3) & (abs(cc()[:, 0]) < GR["x"]), "Glass", .05)
# lights
for s, n in ((-1, "L"), (1, "R")):
    inbox = lambda l: (cc()[:, 0]*s > l["x"][0]) & (cc()[:, 0]*s < l["x"][1]) & (cc()[:, 1] > l["y"][0]) & (cc()[:, 1] < l["y"][1]) & (cc()[:, 2] > l["z"][0]) & (cc()[:, 2] < l["z"][1])
    shape = lambda l: lamp(np.c_[P[:, 0]*s, P[:, 2]], l["outline"])
    h, t = LAMP["head"], LAMP["tail"]; front = lambda: trim() & inbox(h) & (np.hypot(cc()[:, 1]-1.4, cc()[:, 2]) > .45)
    carve((lambda: shape(h)) if "outline" in h else lambda: np.minimum(A["c"].mean(1)-.17, .12-A["c"]@PW), front, "Lens"+n, .004)        # grey or white, not the blue fringe
    carve((lambda: lamp(np.c_[P[:, 0]*s, P[:, 2]], h["inner"])) if "inner" in h else lambda: P[:, 2]-np.interp(abs(P[:, 0]), *np.array(h["strip"], float).T), lambda: part == "Lens"+n, "Headlight"+n)   # light strip along the top + outer block
    rear = lambda: trim() & inbox(t)
    carve((lambda: shape(t)) if "outline" in t else lambda: A["c"][:, 0]-A["c"][:, 1]-.28, rear, "Taillight"+n, .002)
    carve((lambda: lamp(np.c_[P[:, 0]*s, P[:, 2]], t["inner"])) if "inner" in t else lambda: t["reverse_x"]-abs(P[:, 0]), lambda: part == "Taillight"+n, "Reverse"+n)

for q in CHROME: carve(lambda: q(P), lambda: (part == "Paint") & (q(cc()) > -.1), "Chrome")      # bumpers: bright metal, a part of its own, never in the shop's colour

# dark smears Meshy painted on the paint next to the arches -> clean paint
for q in C["smears"]:
    c = P[tri].mean(1); rr = np.hypot(c[:, 1]-1.4*q["wheel"], c[:, 2]); repaint((part == "Paint") & (rr < q["radius"]) & (c[:, 1] > q["y"][0]) & (c[:, 1] < q["y"][1]) & (c[:, 2] < q["z"]) & (abs(A["N"][tri].mean(1)[:, 0]) > .3), PAINT, pad=.5)

# ---- doors and tailgate, cut along the panel lines (car.json, seams.py): paint = <name>, glass = <name>_G, black = <name>_T ----
NX = lambda: A["N"][tri].mean(1)[:, 0]
for s in (-1, 1):
    for nm, (low, full) in seams.doors(s).items():
        side = lambda: (cc()[:, 0]*s > INNER)
        carve(lambda: seams.sdf(P[:, 1:], low), lambda: (part == "Paint") & side(), nm, .02)
        fs = lambda: np.isin(part, ("Trim", "Glass")) & side() & (cc()[:, 2] > G["z"])
        part = part[cut(seams.sdf(P[:, 1:], full), fs())]; m = fs() & (face(seams.sdf(P[:, 1:], full)) > 0); lab = comps(m); ar = area()
        for l in np.unique(lab[m]):                                    # keep the pieces that hold a side window (the windscreen faces forward)
            k = lab == l; g = k & (part == "Glass")
            if ar[g].sum() > .05 and (ar[g]*abs(NX()[g])).sum()/ar[g].sum() > .5: part[g] = nm+"_G"; part[k & ~g] = nm+"_T"; print(nm, "window", ar[g].sum().round(3), "trim", ar[k & ~g].sum().round(3))
        if "black" in C["doors"]:                                      # black parts on the door's skin below the window, like a side blade, swing with it
            q = C["doors"]["black"]; bs = lambda: (part == "Trim") & (cc()[:, 0]*s > q["x"]) & (cc()[:, 1] > q["y"][0]) & (cc()[:, 1] < q["y"][1]) & (cc()[:, 2] > q["z"][0]) & (cc()[:, 2] < q["z"][1])
            part = part[cut(seams.sdf(P[:, 1:], low), bs())]; k = bs() & (face(seams.sdf(P[:, 1:], low)) > 0); part[k] = nm+"_T"; print(nm, "black on the skin", area()[k].sum().round(3))
i_ = GR["islands"]; rw = (part == "Trim") & (abs(cc()[:, 0]) < GR["half_width"]) & (cc()[:, 1] < i_[1]) & (cc()[:, 1] > i_[0]) & (cc()[:, 2] > i_[2]) & (A["N"][tri].mean(1)[:, 2] > .3); part[rw & (not CG and "outline" not in GR)] = "Glass"   # stray islands in the rear window
TG = seams.T
carve(lambda: seams.hatch(P), lambda: (part == "Paint") & (cc()[:, 1] < TG["paint"][0]) & (cc()[:, 2] > TG["paint"][1]), "Tailgate", 0 if TG.get("black") else .02)
for src, yes in (("Glass", "Tailgate_G"), ("Trim", "Tailgate" if TG.get("black") else "Tailgate_T")):      # black: the whole lid is one black panel (lowpoly.py covers the shop colour there)
    carve(lambda: seams.hatch(P), lambda: (part == src) & (cc()[:, 1] < TG["window"][0]) & (cc()[:, 2] > TG["window"][1]) & (abs(cc()[:, 0]) < TG["window"][2]), yes)
if "bonnet" in RB:                                                     # what the new shapes replace; it goes after the border lines are smoothed
    PAN, SCR = rebuild.ways(RB["bonnet"], CG); carve(lambda: seams.sdf(P[:, :2], SCR), lambda: np.isin(part, ("Trim", "Glass")) & (cc()[:, 2] > .45) & (cc()[:, 1] > .2), "OldGlass"); carve(lambda: seams.sdf(P[:, :2], PAN), lambda: np.isin(part, ("Trim", "Glass", "Paint")) & (cc()[:, 2] > .2) & (cc()[:, 1] > .6), "OldPanel")
if "rear" in RB: q = RB["rear"]["old"]; carve(lambda: np.minimum(q["x"]-abs(P[:, 0]), q["y"]-P[:, 1]), lambda: trim() & (cc()[:, 2] < q["z"]) & (cc()[:, 1] < -1.4) & ~(uv == uv[:, :1]).all((1, 2)), "OldRear")
if "panel" in RB: q = RB["panel"]; carve(lambda: np.interp(abs(P[:, 0]), *np.array(q["old"], float).T)-P[:, 1], lambda: trim() & (cc()[:, 2] < q["below"]) & (cc()[:, 1] < -1.4), "OldRear")
for q in C.get("cutaway", []):                                         # opt-in: Meshy's shape goes, modelled.py puts a new one there. Faces that look down below z = -.1 are the car's floor and stay, except with "floor": true
    b = np.array(q["box"]).reshape(3, 2); inside = lambda: ((cc() > b[:, 0]) & (cc() < b[:, 1])).all(1) & ~np.char.startswith(part, "Old") & ~((cc()[:, 2] < -.1) & (face(A["N"])[:, 2] < -.3) & (not q.get("floor"))); was = (part == "Old").sum()
    carve(lambda: (lambda X, o: seams.near(X, seams.rounded(o)))(*drawn(q, P)), inside, "Old", 0)
    if (part == "Old").sum() == was: raise SystemExit("STOP: cutaway %r in car.json touches nothing" % q["name"])
for a in np.unique(part):                                              # crumbs smaller than 12 cm2 join the neighbour they touch most
    if a == "Old": continue                                            # crumbs of what was cut away go too
    m = part == a; lab = comps(m); ar = np.bincount(lab[m], area()[m], minlength=len(tri)); cr = m & (ar[np.where(lab < 0, 0, lab)] < .0012)
    if cr.any():
        ee = np.sort(tri[:, [[0, 1], [1, 2], [2, 0]]], 2).reshape(-1, 2); own = np.repeat(np.arange(len(tri)), 3); od = np.lexsort((ee[:, 1], ee[:, 0])); ee, own = ee[od], own[od]; sm = np.where((ee[1:] == ee[:-1]).all(1))[0]
        votes = {}
        for i, j in zip(np.r_[own[sm], own[sm+1]], np.r_[own[sm+1], own[sm]]):
            if cr[i] and part[j] != a: votes.setdefault(lab[i], []).append(part[j])
        for l, v in votes.items(): part[(lab == l) & cr] = max(sorted(set(v)), key=v.count)          # sorted: Python shuffles sets of names on every start, so a tie was decided by chance

# ---- single spots with a new shape (opt-in, car.json, reshape.py) ----
NEW = len(P)
if "bonnet_edge" in C or "flat_panels" in C: import reshape
if "bonnet_edge" in C:
    q = C["bonnet_edge"]; part = part[cut(reshape.tail(P, q), np.isin(part, ("Paint", "Trim")) & (abs(cc()[:, 0]) < q["edge"][-1][0]) & (cc()[:, 2] > .55) & (cc()[:, 1] > .6))]; NEW = len(P)
    P, tri, uv, A, part = reshape.bonnet((P, tri, uv, A, part), q)
EDGE = np.unique(tri[(tri >= NEW).any(1)]) if "bonnet_edge" in C else []; LOOK = []
if len(EDGE): EDGE = EDGE[P[EDGE, 1] < reshape.soft(P[EDGE, 0], q["edge"])+.021]          # the edge, its underside and the strip behind it: not reduced
for q in C.get("flat_panels", []): (P, tri, uv, A, part), look = reshape.panel((P, tri, uv, A, part), q); LOOK.append(look)
bpy.context.scene["flat_panels"] = json.dumps(LOOK)
if SHEETS:                                                             # what lies on the new surfaces counts as parts of its own (<name>+) until it has its new mesh
    on = lambda: (A["on"][tri] > .999).all(1)
    for f in (lambda: SHEETS.full(P[:, 1])-abs(P[:, 0]), lambda: abs(P[:, 0])-SHEETS.line(P[:, 1])-SHEETS.wall): part = part[cut(f(), on())]
    k = on() & (SHEETS.at(P)[2][tri].min(1) > .999) & np.isin(part, C["sheets"]["parts"]); part[k] = np.char.add(part[k], "+")
# ---- border lines between the parts ----
e = np.sort(np.r_[tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]], 1); o3 = np.tile(np.arange(len(tri)), 3); od = np.lexsort((e[:, 1], e[:, 0])); e, o3 = e[od], o3[od]
same = np.where((e[1:] == e[:-1]).all(1))[0]; bd = e[same[part[o3[same]] != part[o3[same+1]]]]
adj = {}
for a, b in bd.tolist(): adj.setdefault(a, set()).add(b); adj.setdefault(b, set()).add(a)
keep = {v for v, q in adj.items() if len(q) != 2}; done = set(); CH = []
def walk(a, b):
    ch = [a, b]
    while ch[-1] not in keep and ch[-1] != a: ch.append(next(q for q in adj[ch[-1]] if q != ch[-2]))
    done.update(zip(ch[:-1], ch[1:])); done.update(zip(ch[1:], ch[:-1])); CH.append(ch)
for a in keep:
    for b in adj[a]:
        if (a, b) not in done: walk(a, b)
for a in adj:                                                          # closed loops
    if a not in keep and not any((a, b) in done for b in adj[a]): walk(a, next(iter(adj[a])))
# smooth every line over about 3.5 cm; the surface and the texture next to it move along (no folds, the colour edge stays on the line)
Dm = np.zeros_like(P); isb = np.zeros(len(P), bool); isb[np.unique(bd)] = True
for ch in CH:
    X = P[ch]; sl = np.r_[0, np.linalg.norm(np.diff(X, axis=0), axis=1).cumsum()]; L = sl[-1]; sg = min(.035, L/25); n_ = len(ch)
    if n_ < 4 or L < .02: continue
    closed = ch[0] == ch[-1]; w0 = np.gradient(sl)
    if closed: X3 = np.r_[X[:-1], X[:-1], X]; S3 = np.r_[sl[:-1]-L, sl[:-1], sl+L]; W3 = np.tile(w0[:-1], 3); W3 = np.r_[W3, w0[-1]]
    else: X3 = np.r_[2*X[0]-X[:0:-1], X, 2*X[-1]-X[-2::-1]]; S3 = np.r_[-sl[:0:-1], sl, 2*L-sl[-2::-1]]; W3 = np.r_[w0[:0:-1], w0, w0[-2::-1]]
    for i in range(n_):
        a, b = np.searchsorted(S3, (sl[i]-3*sg, sl[i]+3*sg)); g = np.exp(-.5*((S3[a:b]-sl[i])/sg)**2)*W3[a:b]; Dm[ch[i]] = (g[:, None]*X3[a:b]).sum(0)/g.sum()-X[i]
nn = A["N"]/(np.linalg.norm(A["N"], axis=1)[:, None]+1e-9); Dm -= (Dm*nn).sum(1)[:, None]*nn; print("border smoothing: mean", np.linalg.norm(Dm[isb], axis=1).mean().round(4), "max", np.linalg.norm(Dm[isb], axis=1).max().round(4))
ue = np.unique(e, axis=0); dg = np.maximum(np.bincount(ue.ravel(), minlength=len(P)), 1)[:, None]; fix = Dm[isb].copy()
for _ in range(30):
    q = np.zeros_like(Dm); np.add.at(q, ue[:, 0], Dm[ue[:, 1]]); np.add.at(q, ue[:, 1], Dm[ue[:, 0]]); Dm = .97*q/dg; Dm[isb] = fix
P = P+Dm
if SHEETS: P, A["N"] = SHEETS.back(P, A["N"], A["on"], isb)
if "smooth_body" in C:                                                 # fewer bumps on the shop-coloured parts (smooth.py)
    import smooth
    body = tri[np.isin(part, ("Paint", "DoorFL", "DoorFR", "DoorRL", "DoorRR", "Tailgate"))]; fixed = isb.copy(); fixed[NEW:] = True
    for q in ARCH: fixed |= (abs(q(P)) < .002) & (abs(P[:, 0]) > .7)
    P, A["N"], bpy.context.scene["smooth_max_cm"] = smooth.smooth(P, body, A["N"], fixed, **C["smooth_body"])

# ---- coarsen the border lines once, for both neighbours: same vertices on both sides, so the reduced parts still meet exactly ----
remap = np.arange(len(P))
def rdp(ch):
    """indices to keep: 1.5 mm tolerance, at most 9 cm apart"""
    out, st = {0, len(ch)-1}, [(0, len(ch)-1)]; X = P[ch]
    while st:
        i, j = st.pop()
        if j-i < 2: continue
        d = X[j]-X[i]; L2 = d@d; w = X[i+1:j]-X[i]; t = np.clip(w@d/L2, 0, 1) if L2 > 0 else np.zeros(len(w)); e = np.linalg.norm(w-t[:, None]*d, axis=1); k = int(e.argmax())
        if e[k] < .0015: 
            if L2 < .09**2: continue
            k = (j-i)//2-1
        out.add(i+1+k); st += [(i, i+1+k), (i+1+k, j)]
    return sorted(out)
for ch in CH:
    if ch[0] == ch[-1]: h = len(ch)//2; kp = [k for k in rdp(ch[:h+1])]+[h+k for k in rdp(ch[h:])[1:]]
    else: kp = rdp(ch)
    sl = np.r_[0, np.linalg.norm(np.diff(P[ch], axis=0), axis=1).cumsum()]
    for i in range(1, len(ch)-1):
        if i not in kp: k = min(kp, key=lambda k: abs(sl[k]-sl[i])); remap[ch[i]] = ch[k]
tri = remap[tri]; ok = (tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 2] != tri[:, 0]); tri, uv, part = tri[ok], uv[ok], part[ok]
lock = np.zeros(len(P), bool); lock[remap[np.unique(bd)]] = True
for q in ARCH: lock |= (abs(q(P)) < .002) & (abs(P[:, 0]) > .7)
if len(EDGE): lock[EDGE] = True
fn = np.cross(P[tri[:, 1]]-P[tri[:, 0]], P[tri[:, 2]]-P[tri[:, 0]]); print("border vertices", len(np.unique(bd)), "->", lock.sum(), "flipped faces", ((fn*A["N"][tri].mean(1)).sum(1) < -1e-7).sum())

for a in [str(a)[:-1] for a in np.unique(part) if a.endswith("+")]: (P, tri, uv, A, part), lock = SHEETS.grid((P, tri, uv, A, part), lock, a)
if RB:
    A["lock"] = lock.astype(float); B = P, tri, uv, A, part; k = np.where((abs(T[..., :3]-BLACK) < 1e-4).all(2)); dark = np.array([(k[1][len(k[0])//2]+.5)/W, (k[0][len(k[0])//2]+.5)/H])
    if "bonnet" in RB: B = rebuild.bonnet(B, RB["bonnet"], CG, dark)
    if "rear" in RB: B = rebuild.rear(B, RB["rear"], dark)
    if "panel" in RB: B = rebuild.panel(B, RB["panel"], dark)
    P, tri, uv, A, part = B; k = ~np.char.startswith(part, "Old"); tri, uv, part, lock = tri[k], uv[k], part[k], A.pop("lock") > .5
k = part != "Old"; tri, uv, part = tri[k], uv[k], part[k]
if "pull" in C.get("mirrors", {}): a, f = C["mirrors"]["pull"]; k = (mirror(P) > 0) & (abs(P[:, 0]) > a); P[k, 0] = np.sign(P[k, 0])*(a+(abs(P[k, 0])-a)*f); print("mirrors pulled in, points", k.sum(), "now", abs(P[k, 0]).max().round(3))          # opt-in: a too wide car keeps its body width
# ---- write the parts ----
img = bpy.data.images.new("Meshy_clean", W, H); img.pixels.foreach_set(T.reshape(-1)); img.filepath_raw = os.path.join(TEXDIR, "meshy_clean_2048.png"); img.file_format = 'PNG'; img.save()
for o in [o for o in bpy.data.objects]: bpy.data.objects.remove(o)
mat = bpy.data.materials.new("HP"); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = img; em = nt.nodes.new("ShaderNodeEmission"); ou = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(tx.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], ou.inputs[0])
N = A["N"]/(np.linalg.norm(A["N"], axis=1)[:, None]+1e-9)
def mk(name, sel):
    ids = np.unique(tri[sel]); re = -np.ones(len(P), int); re[ids] = np.arange(len(ids)); m = bpy.data.meshes.new(name)
    m.from_pydata(P[ids].tolist(), [], re[tri[sel]].tolist()); l = m.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", uv[sel].reshape(-1)); m.materials.append(mat)
    m.polygons.foreach_set("use_smooth", np.ones(len(m.polygons), bool)); a = m.attributes.new("hpn", 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set("vector", N[ids].reshape(-1))
    a = m.attributes.new("lock", 'FLOAT', 'POINT'); a.data.foreach_set("value", lock[ids].astype(float)); m.validate()
    o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o); return o
for p in np.unique(part): o = mk("HP_"+p, part == p); print(o.name, len(o.data.polygons), "area", area()[part == p].sum().round(3))
mk("HP_All", np.ones(len(tri), bool)).hide_render = True
bpy.ops.wm.save_as_mainfile(filepath=blend("split"))
