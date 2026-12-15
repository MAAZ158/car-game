# Step 1: blender -b Kaze_RS_Meshy_raw.blend --python split.py  -> Kaze_RS_Meshy_split.blend (high-poly parts, HP_*)
# Fits the Meshy body to the chassis, removes the badges (geometry + texture) and cuts it into parts along the
# texture's own colour borders (marching triangles, so the edges follow the colour and not the triangles).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
PAINT = np.array([.051, .541, 1.0]); BLACK = np.array([.105, .108, .112])
src = bpy.data.objects["HP_Body"]; co, tri, uv = arr(src.data); P = fit(co); T = load_tex(TEX).copy()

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
print("visible faces", vis.sum(), "of", len(tri)); tri, uv = tri[vis], uv[vis]
used = np.unique(tri); re_ = -np.ones(len(P), int); re_[used] = np.arange(len(used)); P, tri = P[used], re_[tri]

# ---- badges: flatten the raised plates (thin-plate surface through the ring around each box) ----
def vnormals(P, tri):
    n = np.cross(P[tri[:, 1]]-P[tri[:, 0]], P[tri[:, 2]]-P[tri[:, 0]]); v = np.zeros_like(P)
    for k in range(3): np.add.at(v, tri[:, k], n)
    return v/(np.linalg.norm(v, axis=1)[:, None]+1e-12)
def flatten(side, hx, z0, z1, ymin, pad=.03, top=.03):
    q = (P[:, 1]*side > ymin) & (abs(P[:, 0]) < hx+pad) & (P[:, 2] > z0-pad) & (P[:, 2] < z1+top)
    inner = q & (abs(P[:, 0]) < hx) & (P[:, 2] > z0) & (P[:, 2] < z1); ring = np.where(q & ~inner)[0]
    ring = ring[::max(1, len(ring)//700)]; X = P[ring][:, [0, 2]]; Y = P[ring, 1]
    phi = lambda a, b: (lambda r2: .5*r2*np.log(r2+1e-12))(((a[:, None]-b[None])**2).sum(2))
    n = len(X); L = np.zeros((n+3, n+3)); L[:n, :n] = phi(X, X)+np.eye(n)*1e-5; L[:n, n] = 1; L[:n, n+1:] = X; L[n, :n] = 1; L[n+1:, :n] = X.T
    w = np.linalg.solve(L, np.r_[Y, 0, 0, 0]); Q = P[inner][:, [0, 2]]
    new = phi(Q, X)@w[:n]+w[n]+Q@w[n+1:]; print("flatten", side, inner.sum(), "max move", abs(new-P[inner, 1]).max().round(4)); P[inner, 1] = new
q = (P[:, 1] > 2.15) & (abs(P[:, 0]) < .26) & (P[:, 2] > .22) & (P[:, 2] < .37); inner = q & (abs(P[:, 0]) < .115)   # grille: smooth parabola from both sides
F = lambda p: np.stack([np.ones(len(p)), p[:, 0]**2, p[:, 2], p[:, 2]**2], 1)
P[inner, 1] = F(P[inner])@np.linalg.lstsq(F(P[q & ~inner]), P[q & ~inner, 1], rcond=None)[0]; print("flatten front", inner.sum())
flatten(-1, .115, .425, .552, 2.05)

# ---- branding in the texture: repaint the texels of the faces in each box ----
c = P[tri].mean(1); H, W = T.shape[:2]
def repaint(sel, colour, only_dark=False, pad=1.5):
    n = 0
    for t in np.where(sel)[0]:
        a = uv[t]*[W, H]; lo = np.floor(a.min(0)-2).astype(int); hi = np.ceil(a.max(0)+2).astype(int)
        gx, gy = np.meshgrid(np.arange(max(lo[0], 0), min(hi[0], W)), np.arange(max(lo[1], 0), min(hi[1], H))); p = np.stack([gx+.5, gy+.5], -1)
        e1, e2 = a[1]-a[0], a[2]-a[0]; s = np.sign(e1[0]*e2[1]-e1[1]*e2[0]); ok = np.ones(gx.shape, bool)
        for k in range(3):
            d = a[(k+1) % 3]-a[k]; ok &= s*(d[0]*(p[..., 1]-a[k][1])-d[1]*(p[..., 0]-a[k][0]))/(np.hypot(*d)+1e-9) > -pad
        yy, xx = gy[ok], gx[ok]
        if only_dark: k = (T[yy, xx, 2]-T[yy, xx, 0]) < .5; yy, xx = yy[k], xx[k]
        T[yy, xx, :3] = colour; n += len(yy)
    print("repainted faces", sel.sum(), "texels", n)
box = lambda x0, x1, y0, y1, z0, z1: (c[:, 0] > x0) & (c[:, 0] < x1) & (c[:, 1] > y0) & (c[:, 1] < y1) & (c[:, 2] > z0) & (c[:, 2] < z1)
repaint(box(-.1, .1, 2.15, 2.4, .235, .36), BLACK)          # grille badge -> plain black grille
repaint(box(-.125, .125, -2.4, -2.05, .415, .565), PAINT)             # hatch badge -> paint
repaint(box(.27, .55, -2.4, -2.1, .33, .43), PAINT)                   # hatch lettering -> paint
for sy in (1, -1):                                                    # red brake smears inside the wheel wells
    repaint((np.hypot(c[:, 1]-1.4*sy, c[:, 2]) < .42) & (c[:, 2] < .37) & (abs(c[:, 0]) < .955), BLACK)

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
N = vnormals(P, tri)
dark = vc.copy(); dark[vc[:, 2]-vc[:, 0] > .2] = .105                       # glass test: paint must not bleed into it
A = {"N": N, "c": smooth(vc, 1), "p": smooth(vc, 3), "g": smooth(dark, 2)}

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

# paint field, with the wheel wells and the underside forced to black
def paintfield():
    f = A["p"][:, 2]-A["p"][:, 0]-.42
    under = (P[:, 2] < -.06) & (A["N"][:, 2] < -.55); f[under] = -abs(f[under])-.05
    lip = P[:, 1] > 1.85; f[lip] = np.minimum(f[lip], (P[lip, 2]+.085)*8)          # the splitter is black all the way round
    for sy in (1, -1):
        r = np.hypot(P[:, 1]-1.4*sy, P[:, 2]); ax = -(A["N"][:, 1]*(P[:, 1]-1.4*sy)+A["N"][:, 2]*P[:, 2])/(r+1e-9)
        w = (r < .43) & (abs(P[:, 0]) < .985) & ((ax > .5) | ((abs(P[:, 0]) < .9) & (ax > .1)) | (abs(P[:, 0]) < .72)); f[w] = -abs(f[w])-.05
    return f
cut(paintfield()); isp = face(paintfield()) > 0
for lim, val in ((.03, True), (.0025, False)):                       # tiny paint islands -> trim; tiny dark specks -> paint
    m = isp == val; lab = comps(m); ar = np.bincount(lab[m], area()[m], minlength=len(tri)); sm = m & (ar[np.where(lab < 0, 0, lab)] < lim); isp[sm] = not val; print("flipped", sm.sum())
part = np.where(isp, "Paint", "Trim").astype("U16")
DECK = lambda y: np.interp(y, [-2.25, -2.18, -2.0, -1.88, -1.76, -1.6], [.66, .715, .775, .825, .865, .945])
def resplit(f, sel, yes):
    """cut the faces in sel along f and give the positive side the name `yes`"""
    global part
    par = cut(f, sel); part = part[par]; sel = sel[par]; f2 = None
    return par, sel
def carve(fn, fsel, yes, minarea=0):
    global part
    par = cut(fn(), fsel()); part = part[par]; m = fsel() & (face(fn()) > 0)
    if minarea:
        lab = comps(m); ar = np.bincount(lab[m], area()[m], minlength=len(tri)); m &= ar[np.where(lab < 0, 0, lab)] >= minarea
    part[m] = yes; print(yes, m.sum(), "area", area()[m].sum().round(3))
cc = lambda: P[tri].mean(1)
trim = lambda: part == "Trim"
# wing: everything black above the hatch surface
carve(lambda: np.where(P[:, 1] < -1.70, P[:, 2]-DECK(P[:, 1])-.035, -.05), lambda: trim() & (cc()[:, 1] < -1.65) & (cc()[:, 2] > .7) & (abs(cc()[:, 0]) < .8), "Wing", .01)
# glass: windscreen and side windows by their lighter texture tone; the rear window is mostly shadow-dark, so by position
carve(lambda: A["g"][:, 1]-.125, lambda: trim() & (cc()[:, 2] > .55) & (cc()[:, 1] > -1.75) & (face(A["N"][:, 1]) > -.35) & ~((abs(cc()[:, 0]) > .86) & (cc()[:, 1] > .55)), "Glass", .02)
carve(lambda: np.minimum(.57-abs(P[:, 0]), .05), lambda: trim() & (cc()[:, 1] < -1.2) & (cc()[:, 1] > -2.15) & (cc()[:, 2] > .68) & (face(A["N"][:, 2]) > .3) & (abs(cc()[:, 0]) < .66), "Glass", .05)
# lights
for s, n in ((-1, "L"), (1, "R")):
    front = lambda: trim() & (cc()[:, 1] > 1.7) & (np.hypot(cc()[:, 1]-1.4, cc()[:, 2]) > .45) & (cc()[:, 2] > .17) & (cc()[:, 2] < .48) & (cc()[:, 0]*s > .36)
    carve(lambda: A["c"].mean(1)-.17, front, "Lens"+n, .03)
    carve(lambda: A["c"].mean(1)-.47, lambda: part == "Lens"+n, "Headlight"+n, .0008)
    rear = lambda: trim() & (cc()[:, 1] < -1.55) & (cc()[:, 2] > .42) & (cc()[:, 2] < .74) & (cc()[:, 0]*s > .3)
    carve(lambda: A["c"][:, 0]-A["c"][:, 1]-.28, rear, "Taillight"+n, .002)
    carve(lambda: .60-abs(P[:, 0]), lambda: part == "Taillight"+n, "Reverse"+n)

# dark smears Meshy painted on the fender edge in front of the front arches -> clean paint
c = P[tri].mean(1); rr = np.hypot(c[:, 1]-1.4, c[:, 2]); repaint((part == "Paint") & (rr < .60) & (c[:, 1] > 1.4) & (c[:, 1] < 1.86) & (c[:, 2] < .40) & (abs(A["N"][tri].mean(1)[:, 0]) > .3), PAINT, pad=.5)

# ---- smooth the cut lines: relax every border vertex along its border curve ----
e = np.sort(np.r_[tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]], 1); o3 = np.tile(np.arange(len(tri)), 3); od = np.lexsort((e[:, 1], e[:, 0])); e, o3 = e[od], o3[od]
same = np.where((e[1:] == e[:-1]).all(1))[0]; bd = e[same[part[o3[same]] != part[o3[same+1]]]]
bn = np.bincount(bd.ravel(), minlength=len(P)); ok = bn == 2
for _ in range(5):
    s = np.zeros_like(P); np.add.at(s, bd[:, 0], P[bd[:, 1]]); np.add.at(s, bd[:, 1], P[bd[:, 0]]); P[ok] = .5*P[ok]+.5*s[ok]/2
print("border edges", len(bd), "junctions", (bn > 2).sum())

# ---- write the parts ----
img = bpy.data.images.new("Meshy_clean", W, H); img.pixels.foreach_set(T.reshape(-1)); img.filepath_raw = ROOT+r"\Textures\meshy_clean_2048.png"; img.file_format = 'PNG'; img.save()
for o in [o for o in bpy.data.objects]: bpy.data.objects.remove(o)
mat = bpy.data.materials.new("HP"); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = img; em = nt.nodes.new("ShaderNodeEmission"); ou = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(tx.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], ou.inputs[0])
N = vnormals(P, tri)
def mk(name, sel):
    ids = np.unique(tri[sel]); re = -np.ones(len(P), int); re[ids] = np.arange(len(ids)); m = bpy.data.meshes.new(name)
    m.from_pydata(P[ids].tolist(), [], re[tri[sel]].tolist()); l = m.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", uv[sel].reshape(-1)); m.materials.append(mat)
    m.polygons.foreach_set("use_smooth", np.ones(len(m.polygons), bool)); a = m.attributes.new("hpn", 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set("vector", N[ids].reshape(-1)); m.validate()
    o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o); return o
for p in np.unique(part): o = mk("HP_"+p, part == p); print(o.name, len(o.data.polygons), "area", area()[part == p].sum().round(3))
mk("HP_All", np.ones(len(tri), bool)).hide_render = True
bpy.ops.wm.save_as_mainfile(filepath=ROOT+r"\Blender\Kaze_RS_Meshy_split.blend")
