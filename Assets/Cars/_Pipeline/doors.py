# Makes the cut doors and tailgate openable (called by lowpoly.py): inner panels + rims, body-side jambs, B-pillars, cabin closures, hinge origins.
# One-sided on purpose (Roblox culls back faces): everything visible with a door open has its own face.
import bpy, bmesh, numpy as np, seams
from common import C
from interior import pieces
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SWATCH = (.5, .996)                                                    # plain dark strip at the top of Trim_Color
V = lambda v: np.array(v, float)
def union(objs):
    """welds the parts by position -> verts, faces, class of each face (index into objs)"""
    idx, vs, fs, cl = {}, [], [], []
    for k, o in enumerate(objs):
        m = []
        for v in o.data.vertices:
            key = tuple(round(c, 5) for c in v.co)
            if key not in idx: idx[key] = len(vs); vs.append(V(v.co))
            m.append(idx[key])
        for p in o.data.polygons:
            f = [m[i] for i in p.vertices]
            if len(set(f)) == 3: fs.append(f); cl.append(k)
    return np.array(vs), np.array(fs), np.array(cl)
def loops(fs, vs=None):
    """boundary loops, in face winding order; with vs, pieces of a loop that a folded sliver on the border broke apart (gap under 3 cm) are joined again"""
    e = {}
    for f in fs:
        for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])): e[(a, b)] = e.get((a, b), 0)+1
    nx = {}
    for a, b in e:
        if (b, a) not in e: nx.setdefault(a, []).append(b)
    out, cut = [], []
    while nx:
        a = next(iter(nx)); lp = [a]; closed = False
        while lp[-1] in nx and not closed:
            q = nx[lp[-1]]; b = q.pop()
            if not q: del nx[lp[-1]]
            closed = b == a
            if not closed: lp.append(b)
        (out if closed or vs is None else cut).append(lp)
    gap = lambda a, b: float(np.linalg.norm(vs[a[-1]]-vs[b[0]]))
    while cut:
        a = cut.pop(); d, k = min([(gap(a, b), k) for k, b in enumerate(cut)], default=(9, 0))
        if d > .03 or d > gap(a, a): out.append(a)
        else: b = cut.pop(k); cut.append(a+b[int(a[-1] == b[0]):])
    return out
def length(vs, lp): X = vs[lp]; return np.linalg.norm(X-np.roll(X, -1, 0), axis=1).sum()
def vnorm(vs, fs):
    n = np.cross(vs[fs[:, 1]]-vs[fs[:, 0]], vs[fs[:, 2]]-vs[fs[:, 0]]); o = np.zeros_like(vs)
    for k in range(3): np.add.at(o, fs[:, k], n)
    return o/(np.linalg.norm(o, axis=1)[:, None]+1e-12)
def inward(vs, lp, N):
    """per loop vertex: unit vector along the surface, into the panel (the faces lie left of the winding)"""
    X = vs[lp]; t = np.roll(X, -1, 0)-np.roll(X, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]+1e-12; i = np.cross(N[lp], t); i /= np.linalg.norm(i, axis=1)[:, None]+1e-12
    g = np.linalg.norm(np.roll(X, -1, 0)-X, axis=1); a = np.cumsum(g)-g; d = abs(a[:, None]-a); d = np.minimum(d, g.sum()-d); wide = np.exp(-(d/.1)**2)*(g+np.roll(g, 1))@i; i = np.exp(-(d/.03)**2)*(g+np.roll(g, 1))@i   # averaged along 3 cm: small nicks must not turn the rim outwards
    if "swing_gap" in C: bad = (i*wide).sum(1) < .5*np.linalg.norm(i, axis=1)*np.linalg.norm(wide, axis=1); i[bad] = wide[bad]          # a folded spot longer than that: what the edge does over 10 cm
    return i/(np.linalg.norm(i, axis=1)[:, None]+1e-12)
def edge_pull(vs, lp, inn, R=.04):
    """`inn` for every vertex: whole on the edge, fading to nothing R metres away from it, so points close to the edge do not stay behind outside it"""
    A, d = vs[lp], np.roll(vs[lp], -1, 0)-vs[lp]; w = vs[:, None]-A; t = np.clip((w*d).sum(2)/((d*d).sum(1)+1e-12), 0, 1); q = np.linalg.norm(w-t[..., None]*d, axis=2); k = q.argmin(1); r = np.arange(len(vs)); t = t[r, k][:, None]
    o = (inn[k]*(1-t)+np.roll(inn, -1, 0)[k]*t)*np.clip(1-q[r, k]/R, 0, 1)[:, None]; o[lp] = inn; return o
def add(o, vs, fs, uv=SWATCH, crease=None):
    """appends flat faces to a part (its own custom normals stay); uv: one point, or one for every face; crease: smooth faces with sharp edges from that angle on"""
    bm = bmesh.new(); bm.from_mesh(o.data); ul = bm.loops.layers.uv.verify(); nv = [bm.verts.new(v) for v in vs]
    uv = np.broadcast_to(uv, (len(fs), 2)); made = set()
    for f, u in zip(fs, uv.tolist()):
        if len(set(f)) < 3 or bm.faces.get([nv[i] for i in f]): continue          # decimation can leave a folded pair on the same three points
        g = bm.faces.new([nv[i] for i in f]); g.smooth = crease is not None; made.add(g)
        for l in g.loops: l[ul].uv = u
    if "panel" in C.get("rebuild", {}): bm.normal_update()             # new faces have no normal yet, so no edge would count as sharp; only here, because approved cars were built without it
    for e in {e for g in made for e in g.edges} if crease is not None else (): e.smooth = len(e.link_faces) == 2 and e.calc_face_angle() < crease
    for v in nv:
        if not v.link_faces: bm.verts.remove(v)
    bm.to_mesh(o.data); bm.free()
def strip(A, Bq, want):
    """quads (as triangles) between two closed rings; `want` = per-vertex direction the faces must look to"""
    n = len(A); vs = np.r_[A, Bq]; fs = []
    for i in range(n):
        j = (i+1) % n
        for t in ((i, j, n+j), (i, n+j, n+i)):
            q = np.cross(vs[t[1]]-vs[t[0]], vs[t[2]]-vs[t[0]]); fs.append(t if q@(want[i]+want[j]) >= 0 else t[::-1])
    return vs, fs
def snap(ev, src):
    """decimation can throw a vertex far off the sheet: back to the nearest original one"""
    kd = KDTree(len(src)); [kd.insert(c, i) for i, c in enumerate(src)]; kd.balance(); return [src[kd.find(v.co)[1]] for v in ev.vertices]
def shell(objs, trim, glass, depth, skip=None, target=260, inset=.012):
    """inner side of an opening panel: a reduced, flipped copy moved inwards, plus the rim that closes its edge"""
    vs, fs, cl = union(objs); N = vnorm(vs, fs); lp = max(loops(fs, vs), key=lambda l: length(vs, l)); inn = inward(vs, lp, N)
    off = vs+depth(vs, N)
    if "swing_gap" in C: pull = edge_pull(vs, lp, inn)*inset; pull[lp] = 0; off += pull
    off[lp] += inn*inset; off[lp, 2] += inset*np.maximum(inn[:, 2], 0)
    if skip is not None: k = ~skip(vs[fs].mean(1)); fs, cl = fs[k], cl[k]
    extra, kind = [], []
    for h in loops(fs):                                                # where the mirror or the wing stands sit on the panel
        if set(h) & set(lp): continue
        c = len(off); off = np.r_[off, off[h].mean(0)[None]]; extra += [(h[(i+1) % len(h)], h[i], c) for i in range(len(h))]; kind += [2 if any(v in set(fs[cl == 2].flat) for v in h) else 0]*len(h)
    fs = np.r_[fs, np.array(extra, int).reshape(-1, 3)]; cl = np.r_[cl, np.array(kind, int)]
    gl = np.zeros(len(off), bool); gl[fs[cl == 2]] = True; ng = np.zeros(len(off), bool); ng[fs[cl != 2]] = True
    me = bpy.data.meshes.new("in"); me.from_pydata(off.tolist(), [], fs[:, ::-1].tolist()); me.polygons.foreach_set("material_index", (cl == 2).astype(int))
    o = bpy.data.objects.new("in", me); bpy.context.scene.collection.objects.link(o); g = o.vertex_groups.new(name="f"); lock = gl & ng; lock[lp] = True
    g.add(np.where(~lock)[0].tolist(), 1, 'REPLACE'); g.add(np.where(lock)[0].tolist(), 0, 'REPLACE')
    m = o.modifiers.new("d", 'DECIMATE'); m.ratio = min(1, target/len(fs)); m.vertex_group = "f"; m.use_collapse_triangulate = True
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; W = snap(ev, off)
    pol = [(tuple(p.vertices), p.material_index) for p in ev.polygons]; bpy.data.objects.remove(o)
    add(trim, W, [p for p, k in pol if k == 0]); add(glass, W, [p for p, k in pol if k == 1]); add(trim, *strip(vs[lp], off[lp], -inn))
    return vs, lp, inn
def gap(objs):
    """swing_gap (car.json): takes the panel's edge back by that much, so it stands clear of the body from the first degree -> the old edge, inward directions"""
    vs, fs, _ = union(objs); lp = max(loops(fs, vs), key=lambda l: length(vs, l)); inn = inward(vs, lp, vnorm(vs, fs)); new = vs+edge_pull(vs, lp, inn)*C["swing_gap"]; to = {tuple(round(c, 5) for c in a): b for a, b in zip(vs, new)}
    for o in objs:
        for v in o.data.vertices: v.co = to[tuple(round(c, 5) for c in v.co)]
        o.data.update()
    return vs[lp], inn
def settle():
    """swing_gap: the last corners that still touch in the first degrees give way, 2 mm at a time towards the middle of their panel"""
    from checks import OPEN, group, pose, tree
    bpy.context.view_layer.update(); mv = {o for k in OPEN for o in group(k)}; fixed = tree([o for o in bpy.data.objects if o.type == 'MESH' and o not in mv])[0]
    for k in OPEN:
        objs = group(k); mid = sum((v.co for v in objs[0].data.vertices), Vector())/len(objs[0].data.vertices)
        for n in range(16):
            hit = set()
            for deg in (0, .1, .25, .5, 1, 1.5, 2, 3):
                a, _, v, f = tree(objs, pose(k, deg/abs(OPEN[k][1]))); rest = tree(objs)[2] if deg else v; hit |= {tuple(round(c, 5) for c in rest[i]-objs[0].location) for q, _ in a.overlap(fixed) for i in f[q]}
            if not hit: break
            for o in objs:
                for v in o.data.vertices:
                    if tuple(round(c, 5) for c in v.co) in hit: v.co += (mid-v.co).normalized()*.002
                o.data.update()
        print("SETTLED", k, "after", n, "rounds,", len(hit), "points still touch")
def face_out(o):
    """turns the few slivers that the border smoothing folded over, else they are holes in Roblox"""
    me = o.data; c = np.array([n.vector for n in me.corner_normals]).reshape(-1, 3, 3); g = np.array([p.normal for p in me.polygons]); bad = np.where((c.mean(1)*g).sum(1) < 0)[0]
    for i in bad:
        p = me.polygons[i]; nv = dict(zip(p.vertices, c[i].copy())); p.flip(); c[i] = [nv[v] for v in p.vertices]
    me.update(); me.normals_split_custom_set(c.reshape(-1, 3).tolist()); return len(bad)
def liner(src, dst, cut, off, target):
    """inner side of the roof and window frames: a reduced, flipped copy"""
    vs, fs, _ = union([src]); N = vnorm(vs, fs); fs = fs[cut(vs[fs]).all(1)]; me = bpy.data.meshes.new("l"); me.from_pydata((vs-N*off).tolist(), [], fs[:, ::-1].tolist()); o = bpy.data.objects.new("l", me); bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new("d", 'DECIMATE'); m.ratio = min(1, target/len(fs)); m.use_collapse_triangulate = True; ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    add(dst, snap(ev, vs-N*off), [tuple(p.vertices) for p in ev.polygons]); bpy.data.objects.remove(o)
def origin(objs, h):
    for o in objs: o.data.transform(Matrix.Translation(-Vector(h))); o.location = h
def box(lo, hi):
    c = [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    q = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; return c, [t for a, b, d, e in q for t in ((a, b, d), (a, d, e))]
def cards(interior):
    """removes the shared interior's door cards (our doors bring their own inner panels): for every Door_* hinge the thin upright piece beside that door"""
    me = interior.data; co = np.array([v.co for v in me.vertices]); kill = set()
    for name, h in C["hinges"].items():
        if not name.startswith("Door_"): continue
        s = -1 if name[-1] == "L" else 1; back = seams.mid(s)[0][0] if name[5] == "F" else seams.D["rear"][name[-1]][0][0]; p = np.array([(h[1]+back)/2, h[2]])     # the middle of the door, (y, z)
        hit = [q for q in pieces(me) for lo, hi in [(co[q].min(0), co[q].max(0))] if hi[0]-lo[0] < .1 and abs((lo[0]+hi[0])/2-h[0]) < .25 and (lo[1:] < p).all() and (hi[1:] > p).all()]
        if len(hit) != 1: raise SystemExit("STOP: %d door cards found beside %s in the shared interior, expected 1" % (len(hit), name))
        kill |= set(hit[0])
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in sorted(kill)], context='VERTS'); bm.to_mesh(me); bm.free()
def exhaust(out):
    """round or oval tips (car.json; radius: one number or [across, up]): bright metal (part Chrome), black inside"""
    n = 24; a = np.arange(n)*2*np.pi/n
    if "Chrome" not in out:
        me = bpy.data.meshes.new("Chrome"); me.uv_layers.new(name="UVMap"); o = out["Chrome"] = bpy.data.objects.new("Chrome", me); bpy.context.scene.collection.objects.link(o)
    for q in C["exhaust"]:
        rx, rz = np.broadcast_to(q["radius"], 2); ring = lambda d, y: np.c_[q["x"]+(rx-d)*np.cos(a), np.full(n, y), q["z"]+(rz-d)*np.sin(a)]; axis = V([q["x"], 0, q["z"]]); y0, y1 = q["y"]; rad = np.c_[np.cos(a), 0*a, np.sin(a)]; back = np.tile([0, -1., 0], (n, 1))
        for A, B, want in ((ring(0, y1), ring(0, y0), rad), (ring(0, y0), ring(.006, y0), back)): add(out["Chrome"], *strip(A, B, want))
        add(out["Trim"], *strip(ring(.006, y0), ring(.006, y0+.05), -rad)); add(out["Trim"], np.r_[ring(.006, y0+.05), [axis+[0, y0+.05, 0]]], [(i, (i+1) % n, n) for i in range(n)])
def build(out, interior):
    body = out["Trim"]; hinges = C["hinges"]; CB = C["cabin"]; b0, b1 = CB["belt"]; fw, bt, ln = CB["firewall"], CB["boot"], CB["lining"]
    # ---- cabin closures: firewall and boot side walls come ----
    for v in interior.data.vertices if "back_wall" in CB else ():      # the shared boot's back wall is too tall for a low deck
        if v.co.y < bt[0] and v.co.z > CB["back_wall"]: v.co.z = CB["back_wall"]
    for v in interior.data.vertices if "inside" in CB else ():         # the shared floor and boot are too wide or too long for this body: [half width, rear end]
        v.co.x = min(max(v.co.x, -CB["inside"][0]), CB["inside"][0]); v.co.y = max(v.co.y, CB["inside"][1])
    OPEN = "open" in CB                                                # a roadster whose cabin comes from modelled.py: no shared firewall, boot or roof lining
    if not OPEN: add(interior, *box((-.72, fw[0], -.12), (.72, fw[1], fw[2])))
    for s in (-1, 1) if not OPEN else ():
        for lo, hi in (((.630, bt[0], -.07), (.640, -1.05, bt[1])), ((.630, bt[0], bt[1]-.015), (.78, -1.28, bt[1]))):
            add(interior, *box((min(lo[0]*s, hi[0]*s), lo[1], lo[2]), (max(lo[0]*s, hi[0]*s), hi[1], hi[2])))
    for q in C.get("panels", []): add(body, q["points"], [(0, 1, 2), (0, 2, 3)])          # plain black faces that close an opening (car.json), seen from the side where the points run counter-clockwise
    up = lambda t: (t[..., 2] > ln[0]) & (t[..., 1] < ln[2]) & (t[..., 1] > ln[1])
    if not OPEN: liner(out["Paint"], interior, up, .012, 260); liner(out["Trim"], interior, up, .012, 200)
    for k in [d+n+q for d in ["DoorF"]+["DoorR"]*seams.REAR for n in "LR" for q in ("_T", "_G")]:          # a door without black parts or a window: its inner side still needs them
        if k not in out: n = "Door_"+k[4:6]+{"T": "_Trim", "G": "_Glass"}[k[-1]]; me = bpy.data.meshes.new(n); me.uv_layers.new(name="UVMap"); out[k] = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(out[k])
    # ---- doors ----
    down = CB.get("shoulder_drop", 0)                                 # opt-in, metres: where the door's skin lies flat (wide shoulders) its inner side and the jamb go down, not sideways, else they come through the skin
    def drop(Y, X, N, Z): u = np.clip((N[:, 2:]-.35)/.35, 0, 1)*(down > 0)*(Z[:, 2:] > b0); return Y*(1-u)+(X-[0, 0, down])*u
    for s, n in ((-1, "L"), (1, "R")):
        names = ["DoorF"+n]+["DoorR"+n]*seams.REAR; sets = [[out[k], out[k+"_T"], out[k+"_G"]] for k in names]
        vs, fs, _ = union(sum(sets, [])); N = vnorm(vs, fs); lp = max(loops(fs, vs), key=lambda l: length(vs, l)); X = vs[lp]; inn = inward(vs, lp, N)
        bv = BVHTree.FromPolygons(vs.tolist(), fs.tolist())
        w = np.clip((X[:, 2]-b0)/(b1-b0), 0, 1); Y = X.copy(); Y[:, 0] = s*(CB["inner_x"]*(1-w)+(abs(X[:, 0])-.05)*w); Y -= inn*.015; Y = drop(Y, X, N[lp], X); jv, jf = strip(X, Y, inn); add(body, jv, [f for f in jf if not OPEN or max(X[i % len(X), 2] for i in f) < CB["open"]])          # (open: none along the top of the door, there is no frame) jamb, a little wider inside so the door edge swings clear
        ring = []
        for z in CB["pillar_z"] if seams.REAR else ():                                                                                         # B-pillar behind the gap between the doors
            m = np.array(seams.mid(s)); up = np.array([m[0]]+seams.D["pillar"]); y = np.interp(z, m[::-1, 1], m[::-1, 0]) if z < m[0, 1] else np.interp(z, up[:, 1], up[:, 0])
            sk = min(abs(h[0].x) for h in (bv.ray_cast(Vector((s*2, y+d, z)), Vector((-s, 0, 0))) for d in (-.055, -.02, .02, .055)) if h[0] is not None); xo = sk-(.070 if z < m[0, 1]+.003 else .038)
            ring.append([(s*xo, y+.055, z), (s*xo, y-.055, z), (s*(xo-.06), y-.055, z), (s*(xo-.06), y+.055, z)])
        pv = np.array(ring).reshape(-1, 3); pf = []
        for i in range(len(ring)-1):
            c = pv[i*4:i*4+8].mean(0)
            for k in range(4):
                a, b, d, e = i*4+k, i*4+(k+1) % 4, i*4+4+(k+1) % 4, i*4+4+k
                for t in ((a, b, d), (a, d, e)): q = np.cross(pv[t[1]]-pv[t[0]], pv[t[2]]-pv[t[0]]); pf.append(t if q@(pv[list(t)].mean(0)-c) > 0 else t[::-1])
        if ring: add(interior, pv, pf)
        for nm, objs in zip(names, sets):
            dp = lambda v, N: drop(np.stack([-s*np.interp(v[:, 2], [b0, b1], [CB.get("door_depth", .05), .02]), 0*v[:, 0], 0*v[:, 0]], 1), 0*v, N, v)
            q = seams.D.get("mirror"); mirror = (lambda c: (c[:, 1] > q["y"][0]) & (c[:, 1] < q["y"][1]) & (c[:, 2] < q["z"][1]) & (c[:, 2] > q["z"][0]) & (abs(c[:, 0]) > q["x"]-(c[:, 2]-q["z"][0]-.06)*.3)) if nm[4] == "F" and q else None
            # the mirror test may only touch the black part, never the paint
            if mirror:
                tri_T = {tuple(np.round(c, 4)) for c in (np.mean([objs[1].data.vertices[i].co for i in p.vertices], 0) for p in objs[1].data.polygons)}
                base = mirror; mirror = lambda c, base=base, tri_T=tri_T: base(c) & np.array([tuple(np.round(q, 4)) in tri_T for q in c])
            if "swing_gap" in C: gap(objs)
            if "mirror" in objs[0].data.attributes:                    # a mirror in the body colour is part of the door's skin: it gets no inner side
                me = objs[0].data; own = np.array([p.center for p, a in zip(me.polygons, me.attributes["mirror"].data) if a.value]); black = mirror or (lambda c: np.zeros(len(c), bool)); mirror = lambda c, own=own, black=black: black(c) | (abs(c[:, None]-own).max(2).min(1) < 1e-4)
            shell(objs, objs[1], objs[2], dp, mirror, CB.get("door_inner", 250)); origin(objs, hinges["Door_"+nm[4:]])
    # ---- tailgate ----
    T = seams.T; d0, d1 = b0+.02, b1+.02
    if "Tailgate_T" not in out:                                        # a plain boot lid: its inner panel still needs a trim part
        me = bpy.data.meshes.new("Tailgate_Trim"); me.uv_layers.new(name="UVMap"); out["Tailgate_T"] = bpy.data.objects.new("Tailgate_Trim", me); bpy.context.scene.collection.objects.link(out["Tailgate_T"])
    objs = [out[k] for k in ("Tailgate", "Tailgate_T", "Tailgate_G") if k in out]
    pw = C.get("painted_wing"); wing_ = pw and (lambda c: np.any([(abs(c[:, 0]) > w["x"]) & (c[:, 1] < w["above"][-1][0]) & (c[:, 2] > np.interp(c[:, 1], *V(w["above"]).T)) for w in pw], 0))      # a wing in the body colour is part of the lid's skin: it gets no inner side
    edge = gap(objs) if "swing_gap" in C else None
    vs, lp, inn = shell(objs, objs[1], objs[-1], lambda v, N: np.stack([0*v[:, 0], np.interp(v[:, 2], [d0, d1], [.026, 0]), np.interp(v[:, 2], [d0, d1], [0, -.025])], 1), wing_, 420, .014); N = vnorm(*union(objs[:1])[:2])
    X, inn = edge or (vs[lp], inn); c = np.array(T["centre"]); lz, ly, lx = T["ledge"]; d = c-X; d /= np.linalg.norm(d, axis=1)[:, None]; Y = X+d*.07; low = (X[:, 2] < lz) & (X[:, 1] < ly); Y[low] = np.c_[np.clip(X[low, 0], -lx, lx), np.full(low.sum(), ly), X[low, 2]-.004]; Y[:, 2] -= .02*(edge is not None); Y -= inn*.015
    add(body, *strip(X, Y, inn))
    wing, t = out.pop("Wing", None), objs[1]
    if wing: bpy.ops.object.select_all(action='DESELECT'); wing.select_set(True); t.select_set(True); bpy.context.view_layer.objects.active = t; bpy.ops.object.join()
    origin(objs, hinges["Tailgate"])
    if "swing_gap" in C: settle()
    print("TURNED", {o.name: face_out(o) for o in out.values() if len(o.data.polygons)})
    for k, h in hinges.items(): print("HINGE", k, [round(float(c), 4) for c in h])
