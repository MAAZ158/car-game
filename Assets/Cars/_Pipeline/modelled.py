# Opt-in new parts ("modelled" in car.json), called by lowpoly.py: grilles, lamps, trims, windscreen, wheels and an open cabin made from outlines instead of Meshy's shapes.
# One side is given and mirrored, so left and right are identical. Every face gets one flat colour from the strip at the top of Trim_Color. Needs the owner's word for that car.
import bpy, numpy as np
import seams, rebuild
from common import C
from mathutils import Matrix
from math import radians
unit = rebuild.unit
Q = C["modelled"]; SLOT = {k: ((i*36+18)/1024, .996) for i, k in enumerate(Q["colours"])}              # colour name -> its 36 texels in the strip (lowpoly.py paints them)
if len(SLOT) > 12: raise SystemExit("STOP: modelled.colours: the strip has room for 12")
class Mesh:
    """collects faces for one part"""
    def __init__(s): s.v, s.f, s.uv = [], [], []
    def add(s, V, F, colour):
        """colour: one name, or one for every face"""
        s.v.append(np.array(V, float)); s.f.append(np.array(F, int).reshape(-1, 3)); s.uv.append(np.array([SLOT[c] for c in ([colour]*len(F) if isinstance(colour, str) else colour)], float).reshape(-1, 2))
def write(o, m, crease=40):
    """the faces go into the object o, next to what it has"""
    V, F, uv = np.concatenate(m.v)-np.array(o.location), np.concatenate([f+n for f, n in zip(m.f, np.cumsum([0]+[len(v) for v in m.v]))]), np.concatenate(m.uv); k = np.linalg.norm(np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]), axis=1) > 1e-9; F, uv = F[k], uv[k]
    me = bpy.data.meshes.new(o.name); me.from_pydata(V.tolist(), [], F.tolist()); me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.repeat(uv, 3, 0).ravel()); me.shade_smooth(); me.set_sharp_from_angle(angle=radians(crease)); me.validate()
    if not len(o.data.polygons): o.data = me; return
    n = bpy.data.objects.new("new", me); n.location = o.location; bpy.context.scene.collection.objects.link(n); bpy.ops.object.select_all(action='DESELECT'); o.hide_set(False); n.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.context.view_layer.update(); bpy.ops.object.join()
def grid(R, closed):
    """faces between rows of equally many points -> faces, the row of each"""
    r, k = np.shape(R)[:2]; i, j = [a.ravel() for a in np.meshgrid(np.arange(r-1), np.arange(k if closed else k-1), indexing="ij")]; q = (j+1) % k; a, b, c, d = i*k+j, i*k+q, (i+1)*k+q, (i+1)*k+j; return np.r_[np.c_[a, b, c], np.c_[a, c, d]], np.r_[i, i]

# ---- wheels: wheel space like the library's, axle = X, outside = +X ----
def wheel(q):
    """V-shaped double spokes with one thin spoke between: one silver band runs round the wheel, down one bar, round its root, up the next and along the rim over the thin spoke -> (silver, black) meshes"""
    S, B = Mesh(), Mesh(); at = lambda r, t, x: np.stack([np.broadcast_to(x, np.shape(r)), r*np.cos(t), r*np.sin(t)], -1); face = lambda r: np.interp(r, *np.array(q["face"], float).T); k = q["segments"]
    def turned(m, prof, colour, seg=k, cap=False):
        """a profile [[radius, x], ...] turned round the axle; it faces outwards where the radius gets smaller"""
        t = np.arange(seg)*2*np.pi/seg; R = np.array([at(np.full(seg, r), t, x) for r, x in prof]); F, _ = grid(R, True); V = R.reshape(-1, 3); m.add(np.r_[V, [[prof[-1][1], 0, 0]]], np.r_[F, [(len(V)-seg+i, len(V)-seg+(i+1) % seg, len(V)) for i in range(seg)]] if cap else F, colour)
    def band(line, w, closed, colour):
        """a flat silver band along points (y, z) of the wheel's plane, with mitred corners, and black sides `deep` metres down"""
        L = np.array(line, float); d = unit(np.roll(L, -1, 0)-L); e = np.roll(d, 1, 0)
        if not closed: d[-1] = e[-1]; e[0] = d[0]
        n = lambda v: np.c_[-v[:, 1], v[:, 0]]; m = unit(n(d)+n(e)); m *= np.minimum(1/np.maximum((m*n(d)).sum(1), .45), 2.2)[:, None]*np.array(w)[:, None]/2; a, b = L+m, L-m; X = lambda p, dx: np.c_[face(np.linalg.norm(p, axis=1))-dx, p]
        for m_, c, R in ((S, "silver", [X(b, 0), X(a, 0)]), (B, "black", [X(b, q["deep"]), X(b, 0)]), (B, "black", [X(a, 0), X(a, q["deep"])])): F, _ = grid(np.array(R), closed); m_.add(np.concatenate(R), F, c)
        return a, b
    n = q["spokes"]; loop, wid = [], []; turn = lambda p, a: np.c_[p[:, 0]*np.cos(a)-p[:, 1]*np.sin(a), p[:, 0]*np.sin(a)+p[:, 1]*np.cos(a)]
    b = np.array(q["bar"], float); up = b[::-1]; one = np.r_[up[:, :2]*[1, -1], b[:, :2]]; w1 = np.r_[up[:, 2], b[:, 2]]           # [[radius, offset from the pair's middle, width], ...] from the root outwards
    R0 = np.hypot(*b[-1, :2]); t0 = np.arctan2(b[-1, 1], b[-1, 0]); arc = np.linspace(t0, 2*np.pi/n-t0, q["arc"][1]+2)[1:-1]; over = np.c_[R0*np.cos(arc), R0*np.sin(arc)]
    for i in range(n):
        a = 2*np.pi*i/n; loop += [turn(one, a), turn(over, a)]; wid += [w1, np.full(len(over), q["arc"][0])]
        V = np.c_[face(np.linalg.norm(one, axis=1))-q["gap"], turn(one, a)]; j = len(V); B.add(V, [t for s in range(j//2-1) for t in ((s, j-1-s, j-2-s), (s, j-2-s, s+1))], "black")              # the narrow gap inside a pair has a floor
        s = np.array(q["thin"], float); band(turn(np.c_[s[:, 0], 0*s[:, 0]], a+np.pi/n), s[:, 1], False, "silver")
    band(np.concatenate(loop)[::-1], np.concatenate(wid)[::-1], True, "silver")
    turned(S, q["cap"], "silver", 20, True); turned(B, q["hub"], "black", 16); turned(B, q["barrel"], "black", cap=True); turned(B, q["tyre"], "black")
    if "lip" in q: turned(S, q["lip"], "silver")                       # opt-in: a silver ring round the spokes
    for m, name in ((S, "silver"), (B, "black")):
        print("modelled wheel,", name, sum(map(len, m.f)), "triangles")
    return S, B
def wheels(q):
    S, B = wheel(q)
    for k in ("FL", "FR", "RL", "RR"):
        for name, m in (("Rim_", S), ("Tyre_", B)):
            o = bpy.data.objects[name+k]; mat = o.data.materials[0]; at = o.location.copy(); o.location = (0, 0, 0); o.data = bpy.data.meshes.new(o.name); write(o, m, 30); o.location = at
            if k[1] == "L": o.data.transform(Matrix.Diagonal((-1, 1, 1, 1))); o.data.flip_normals()
            o.data.materials.clear(); o.data.materials.append(mat)

# ---- parts laid on a surface. An outline is a list of [a, b] in the surface's view (front: |x|, z; side: y, z; top: |x|, y), always for the right side ----
AXES = {"front": (0, 2, 1), "side": (1, 2, 0), "top": (0, 1, 2)}
def surface(q, hp):
    """the smoothest surface through points -> place(outline points, depth) in metres along its normal. "points": given in car.json; else the car's body just outside "around" (out: from, to in metres), and inside it with "inside"; drop: metres, points farther off than this do not count"""
    a, b, k = AXES[q["view"]]; s = q.get("faces", 1)
    if "points" in q: X = np.array(q["points"], float)[:, [a, b, k]]
    else:
        P, N = hp; X = P[:, [a, b, k]].copy(); X[:, 0] = abs(X[:, 0]) if a == 0 else X[:, 0]; X[:, 2] = abs(X[:, 2]) if k == 0 else X[:, 2]; d = seams.near(X[:, :2], seams.rounded(q["around"])); lo, hi = q["out"]; n = abs(N[:, k]) if k == 0 else N[:, k]*s; j = (((d < -lo) & (d > -hi)) | (q.get("inside", False) & (d > 0))) & (n > q.get("steep", .25)) & (X[:, 2]*s > q.get("beyond", 0)); X = X[j]
        if len(X) < 30: raise SystemExit("STOP: modelled.surfaces: the body has only %d points around %r" % (len(X), q["around"][:3]))
        _, g = np.unique(np.floor(X[:, :2]/q.get("grid", .02)).astype(int), axis=0, return_inverse=True); g = g.ravel(); c = np.bincount(g); X = np.stack([np.bincount(g, X[:, i])/c for i in range(3)], 1)
    if a == 0: X = np.r_[X, X*[-1, 1, 1]]
    for _ in range(4 if "drop" in q else 0): X = X[abs(rebuild.plate(X[:, :2], X[:, 2], 1e-2)(X[:, :2])-X[:, 2]) < q["drop"]]          # points that jump off the surface say nothing about it
    S = rebuild.plate(X[:, :2], X[:, 2], q.get("lam", 1e-5)); print("modelled surface: %d points, largest miss %.1f mm" % (len(X), 1000*abs(S(X[:, :2])-X[:, 2]).max()))
    def place(p, d):
        p = np.array(p, float); g = [(S(p+h)-S(p-h))/.004 for h in ([.002, 0], [0, .002])]; n = unit(np.stack([-g[0], -g[1], np.ones(len(p))], 1))*s; r = np.empty((len(p), 3)); r[:, [a, b, k]] = np.c_[p, S(p)]+n*np.broadcast_to(d, len(p))[:, None]; return r
    place.look = np.eye(3)[k]*s; return place
def curve(q, n=2):
    """a line with its corners cut n times, the ends stay"""
    v = np.array(q, float)
    for _ in range(n): v = np.r_[v[:1], np.stack([.75*v[:-1]+.25*v[1:], .25*v[:-1]+.75*v[1:]], 1).reshape(-1, 2)[1:-1], v[-1:]]
    return v
def shape(q, key):
    """one outline of a piece: rounded, closed unless "open"; "whole": given from the middle outwards and back, the other half is added"""
    v = q[key]; v = rebuild.both(v).tolist() if q.get("whole") else v; n = q.get("round", 2); return curve(v, n) if q.get("open") else seams.rounded(v, n)
def cap(m, on, edge, d, colour, holes=(), step=.05):
    """fills an outline, following the surface, except for the holes"""
    lo, hi = edge.min(0), edge.max(0); g = np.stack(np.meshgrid(*[np.linspace(l, h, max(2, int(np.ceil((h-l)/step)))+1)[1:-1] for l, h in zip(lo, hi)]), -1).reshape(-1, 2); k = seams.sdf(g, edge) > step*.35
    for h in holes: k &= seams.sdf(g, h) < -step*.35
    pts, lines = [edge, g[k]], []
    for h in holes: i = sum(map(len, pts)); lines.append(list(range(i, i+len(h)))+[i]); pts.append(h)
    V, F, _ = rebuild.mesh(np.concatenate(pts), lines, list(range(len(edge)))); c = V[F].mean(1)
    for h in holes: k = seams.sdf(c, h) < 0; F, c = F[k], c[k]
    m.add(*facing(on(V, d), F, on.look), colour)
def facing(V, F, look):
    """turns a patch as a whole so that it looks along `look`"""
    V, F = np.array(V, float), np.array(F, int); n = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]).sum(0); return V, F if n@look >= 0 else F[:, ::-1]
def loft(M, q, on):
    """rings (or open lines) from the outline "from" to the outline "to" of equally many points, or shrunk by metres without it: profile [[share or metres, depth], ...]; bands: [part, colour] of every step, and of the lid with "cap" """
    A = shape(q, "from"); r = []
    if "to" in q: B = shape(q, "to"); at = lambda t: A+(B-A)*t
    else: e = unit(np.roll(A, -1, 0)-np.roll(A, 1, 0)); n = np.c_[-e[:, 1], e[:, 0]]; n *= 1 if seams.sdf(A[:1]+n[:1]*1e-4, A)[0] > 0 else -1; at = lambda t: A+n*t
    R = np.array([on(at(t), d) for t, d in q["profile"]]); closed = not q.get("open"); F, row = grid(R, closed); V = R.reshape(-1, 3); _, F = facing(V, F, on.look); bands = q["bands"]
    for i in range(len(R)-1): b = bands[min(i, len(bands)-1)]; M(b[0]).add(V, F[row == i], b[1])
    if q.get("cap"): t, d = q["profile"][-1]; cap(M(bands[-1][0]), on, at(t), d, bands[-1][1], [seams.rounded(h, 2) for h in holes(q)], q.get("step", .05))
def holes(q): return [[[x*s, y] for x, y in h] for h in q.get("holes", []) for s in ((1, -1) if q.get("whole") else (1,))]
def ribbon(M, q, on):
    """a raised strip along a line: section [[across, depth], ...] in half widths"""
    L = curve(q["line"], q.get("round", 2)); t = unit(np.gradient(L, axis=0)); w = np.interp(np.linspace(0, 1, len(L)), np.linspace(0, 1, np.size(q["width"])), np.ravel(q["width"])); n = np.c_[-t[:, 1], t[:, 0]]*w[:, None]/2; R = np.array([on(L+n*u, d) for u, d in q["section"]]); F, _ = grid(R, False); V = R.reshape(-1, 3); _, F = facing(V, F, on.look); part, colour = q["bands"][0]; M(part).add(V, F, colour)
    for i in (0, len(L)-1): e = R[:, i]; out = (e.mean(0)-R[:, 1 if i == 0 else i-1].mean(0)); M(part).add(*facing(e, [(0, j, j+1) for j in range(1, len(e)-1)], out), colour)
def solid(M, q):
    """free shapes: rows of 3D points; "closed" rows make a tube (seen from "inside" it if set), "cap" [part, colour] closes its ends; bands by column; "look": the way an open sheet faces"""
    R = np.array(q["rows"], float); closed = q.get("closed", False); F, _ = grid(R, closed); V = R.reshape(-1, 3); k = R.shape[1]; col = np.tile(np.arange(k if closed else k-1), 2*(len(R)-1)); bands = q["bands"]; tri = V[F]; n = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0])
    out = (n*(tri.mean(1)-np.repeat(R.mean(1), k if closed else k-1, 0).reshape(-1, 3)[np.r_[np.arange(len(F)//2), np.arange(len(F)//2)]])).sum() if closed else n.sum(0)@np.array(q["look"], float)
    F = F if (out > 0) != q.get("inside", False) else F[:, ::-1]
    for i, b in enumerate(bands): M(b[0]).add(V, F[np.minimum(col, len(bands)-1) == i], b[1])
    for i, j in ((0, 1), (-1, -2)) if q.get("cap") else (): c = R[i].mean(0); M(q["cap"][0]).add(*facing(np.r_[R[i], [c]], [(a, (a+1) % k, k) for a in range(k)], (c-R[j].mean(0))*(-1 if q.get("inside") else 1)), q["cap"][1])
def pieces(hp):
    """every piece of car.json -> {part: Mesh}. Part names with * become R and, mirrored, L"""
    on = {k: surface(q, hp) for k, q in Q.get("surfaces", {}).items()}; new = {}
    for q in Q.get("pieces", []):
        got = {}; M = lambda name: got.setdefault(name, Mesh())
        (solid(M, q) if "rows" in q else (ribbon if "line" in q else loft)(M, q, on[q["on"]]))
        for name, m in got.items():
            for s, side in ((1, "R"), (-1, "L")) if not (q.get("whole") or q.get("one")) else ((1, "R"),):
                t = new.setdefault(name.replace("*", side), Mesh())
                for V, F, uv in zip(m.v, m.f, m.uv): t.v.append(V*[s, 1, 1]); t.f.append(F[:, ::s]); t.uv.append(uv)
    return new
def body():
    """points and normals of the whole cut body"""
    me = bpy.data.objects["HP_All"].data; n = len(me.vertices); P, N = np.empty(n*3), np.empty(n*3); me.vertices.foreach_get("co", P); me.attributes["hpn"].data.foreach_get("vector", N); return P.reshape(-1, 3), N.reshape(-1, 3)
def put(new):
    """into the car: a part that exists gets the faces added (doors keep their hinge), the others are new"""
    for name, m in new.items():
        o = bpy.data.objects.get(name)
        if not o: o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); bpy.context.scene.collection.objects.link(o)
        if name in Q.get("replace", []): o.data = bpy.data.meshes.new(name)     # the new shape takes the old one's place; hinge and name stay
        write(o, m); print("LP modelled", name, sum(map(len, m.f)))
def cabin():
    """empties the shared interior, only its steering wheel with the column stays; the seats are new"""
    from interior import pieces as loose
    import bmesh
    me = bpy.data.objects["Interior"].data; co = np.array([v.co for v in me.vertices]); keep = {i for q in loose(me) if len(q) > 4 and co[q, 1].min() > .3 and co[q, 0].max() < -.1 for i in q}
    if not keep: raise SystemExit("STOP: no steering wheel found in the shared interior")
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in range(len(co)) if i not in keep], context='VERTS'); bmesh.ops.translate(bm, vec=(0, 0, -C["cabin"].get("wheel_drop", 0)), verts=bm.verts) if "wheel_drop" in C["cabin"] else None; bm.to_mesh(me); bm.free(); o = bpy.data.objects["Interior_Seats"]; m = o.data.materials[0]; o.data = bpy.data.meshes.new("Interior_Seats"); o.data.materials.append(m)
