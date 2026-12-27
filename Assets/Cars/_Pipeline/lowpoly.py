# Step 2: blender -b <Car>_split.blend --python lowpoly.py -- <car folder> -> <Car>_export.blend + Textures/*.png
# Decimates each part, gives it new UVs, bakes the cleaned Meshy texture onto them, adds the library's wheels + interior.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from mathutils.kdtree import KDTree
import bmesh, collections, doors, interior, seams
if "modelled" in C: import modelled
scn = bpy.context.scene; D = bpy.data
TARGET = {"Paint": 6900, "Trim": 5350, "Glass": 420, "Wing": 800, "LensL": 90, "LensR": 90, "HeadlightL": 100, "HeadlightR": 100,
          "TaillightL": 110, "TaillightR": 110, "ReverseL": 30, "ReverseR": 30, "Chrome": 900, "Tailgate": 750, "Tailgate_T": 260, "Tailgate_G": 130, "MirrorL": 220, "MirrorR": 220}
NAME = {"Paint": "Body_Paint", "Trim": "Trim_Black", "LensL": "Light_HousingL", "LensR": "Light_HousingR", "Tailgate_T": "Tailgate_Trim", "Tailgate_G": "Tailgate_Glass"}
for w in ("FL", "FR", "RL", "RR"):
    TARGET.update({"Door"+w: 480, "Door"+w+"_T": 330 if w[0] == "F" else 130, "Door"+w+"_G": 90}); NAME.update({"Door"+w: "Door_"+w, "Door"+w+"_T": "Door_"+w+"_Trim", "Door"+w+"_G": "Door_"+w+"_Glass"})
TARGET.update(C.get("triangles", {})); TARGET = {k: v for k, v in TARGET.items() if "HP_"+k in D.objects}          # car.json can change a budget; a part the car does not have is skipped
PAINT = [k for k in ("Paint", "DoorFL", "DoorFR", "DoorRL", "DoorRR", "Tailgate") if k in TARGET]                                             # every part the shop colours
def add_mirror(o, w):
    """a side mirror becomes part of its door's paint: joined and welded; the face attribute "mirror" tells doors.py and checks.py which faces it is"""
    for m, v in ((o.data, False), (w.data, True)): m.attributes.new("mirror", 'BOOLEAN', 'FACE').data.foreach_set("value", np.full(len(m.polygons), v))
    active(o); w.select_set(True); bpy.ops.object.join(); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(o.data); bm.free()
def texels(uv, H, pad):
    """rows and columns of the texels in and around one triangle of an H x H texture"""
    a = np.array(uv)*H; lo, hi = np.floor(a.min(0)-pad-1).astype(int).clip(0), np.ceil(a.max(0)+pad+1).astype(int).clip(0, H); gx, gy = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1])); k = seams.sdf(np.stack([gx.ravel()+.5, gy.ravel()+.5], 1), a) > -pad; return gy.ravel()[k], gx.ravel()[k]
def active(o):
    bpy.ops.object.select_all(action='DESELECT'); o.hide_set(False); o.select_set(True); bpy.context.view_layer.objects.active = o
# nearest high-poly normal, so decimated parts keep the original shading across the part borders
hp = D.objects["HP_All"].data; n = len(hp.vertices); hc = np.empty(n*3); hp.vertices.foreach_get('co', hc); hc = hc.reshape(-1, 3)
hn = np.empty(n*3); hp.attributes["hpn"].data.foreach_get('vector', hn); hn = hn.reshape(-1, 3)
kd = KDTree(n); [kd.insert(c, i) for i, c in enumerate(hc)]; kd.balance()
out = {}
for key, tgt in list(TARGET.items()):
    s = D.objects["HP_"+key]; o = s.copy(); o.data = s.data.copy(); o.name = NAME.get(key, key); o.data.name = o.name; scn.collection.objects.link(o); active(o)
    if key == "Trim":                                                  # the flat underside and wheel wells need almost no triangles
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.dissolve_limit(bm, angle_limit=.035, verts=[v for v in bm.verts if v.co.z < -.1 and abs(v.co.x) < .8], edges=[e for e in bm.edges if all(v.co.z < -.1 and abs(v.co.x) < .8 for v in e.verts)])
        bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    m = o.modifiers.new("d", 'DECIMATE'); m.ratio = min(1, tgt/len(o.data.polygons)); m.use_collapse_triangulate = True
    lk = np.empty(len(o.data.vertices)); o.data.attributes["lock"].data.foreach_get('value', lk); vg = o.vertex_groups.new(name="free")         # border vertices stay: no cracks, no new waves
    vg.add(np.where(lk < .5)[0].tolist(), 1, 'REPLACE'); vg.add(np.where(lk >= .5)[0].tolist(), 0, 'REPLACE'); m.vertex_group = "free"
    bpy.ops.object.modifier_apply(modifier="d")
    for a in [a.name for a in o.data.attributes if a.name in ("hpn", "lock")]: o.data.attributes.remove(o.data.attributes[a])
    if key[:5] == "DoorF" and "Mirror"+key[5:] in out: del TARGET["Mirror"+key[5:]]; add_mirror(o, out.pop("Mirror"+key[5:]))
    o.vertex_groups.clear(); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.004, area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT')
    out[key] = o; print("LP", o.name, len(o.data.polygons))
# normals: the Meshy ones, but along the part borders and wherever those point away from the low-poly surface that surface counts (else the edges glint white)
kc = lambda c: tuple(round(x, 5) for x in c)
for keys in [PAINT]+[[k] for k in TARGET if k not in PAINT]:
    acc, ref, fan = {}, {}, {}
    for k in keys:
        for v in out[k].data.vertices:
            if kc(v.co) not in ref: ref[kc(v.co)] = next((hn[i] for c, i, d in kd.find_n(v.co, 6) if d < 1e-5 or hn[i]@np.array(v.normal) > .6), np.array(v.normal))
    for k in keys:
        me = out[k].data
        for p in me.polygons:
            q = [kc(me.vertices[i].co) for i in p.vertices]; pn = np.array(p.normal)
            for c in q: fan.setdefault(c, []).append((pn, p.area))
            if pn@sum(ref[c] for c in q) > 0:                          # folded slivers do not count
                for c in q: acc[c] = acc.get(c, 0)+pn*p.area
    for k in keys:
        me = out[k].data; lone = {i for e, c in collections.Counter(e for p in me.polygons for e in p.edge_keys).items() if c == 1 for i in e}; nrm = []
        for v in me.vertices:
            c = kc(v.co); g = np.array(acc.get(c, ref[c]), float); g /= np.linalg.norm(g)+1e-12; nrm.append(g if v.index in lone or g@ref[c] < .7 else ref[c])
        if "smooth_body" in C and k in PAINT:                          # smooth by angle: the dense body's clean normal, and an own area-weighted one only where a real face turns more than 60 degrees away from it
            cor = []
            for p in me.polygons:
                for i in p.vertices:
                    c = kc(me.vertices[i].co); pn = np.array(p.normal)
                    if p.area > 2e-5 and pn@ref[c] < .5: g = sum((f*a for f, a in fan[c] if f@pn > .82), pn*1e-9); cor.append(g/np.linalg.norm(g))
                    else: cor.append(ref[c])
            me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.normals_split_custom_set(cor); me.update(); continue
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.normals_split_custom_set_from_vertices(nrm); me.update()
if C["glass"].get("calm"):                                             # windscreen: normals of one smooth curved surface through the glass, so its bumps cannot glint
    me = D.objects["HP_Glass"].data; back = seams.mid(-1)[0][0]; f = [p for p in me.polygons if p.center.y > back]; X = np.array([p.center for p in f]); w = np.sqrt([p.area for p in f]); k = np.ones(len(X), bool)      # only the glass ahead of the doors' back edge, not fixed rear and quarter windows
    F = lambda x, z: np.stack([0*x+1, z, z*z, x*x, x*x*z, x**4], 1)
    for _ in range(4): f = np.linalg.lstsq(F(X[k, 0], X[k, 2])*w[k, None], X[k, 1]*w[k], rcond=None)[0]; k = abs(F(X[:, 0], X[:, 2])@f-X[:, 1]) < .02
    if (w[k]**2).sum() < .7*(w**2).sum(): raise SystemExit("STOP: glass.calm: the glass is not one smooth windscreen")
    me = out["Glass"].data; x, y, z = np.array([v.co for v in me.vertices]).T; n = np.stack([-(2*f[3]*x+2*f[4]*x*z+4*f[5]*x**3), 0*x+1, -(f[1]+2*f[2]*z+f[4]*x*x)], 1); n /= np.linalg.norm(n, axis=1)[:, None]
    for l, q in zip(me.loops, me.corner_normals):
        if y[l.vertex_index] <= back: n[l.vertex_index] = q.vector
    me.normals_split_custom_set_from_vertices(n.tolist()); me.update()
if C.get("clean_normals"):                                             # painted parts: a folded edge must not shade the big triangles next to it
    import reshape
    reshape.clean([out[k].data for k in PAINT], [D.objects["HP_"+k].data for k in PAINT+["MirrorL", "MirrorR"] if "HP_"+k in D.objects])
if "facets" in C:                                                      # opt-in, for a body of flat panels: a corner is shaded only with the faces around it that bend less than this many degrees from its own, so creases stay sharp
    lim = np.cos(np.radians(C["facets"]))
    for keys in (PAINT, ["Trim"]):
        fan = {}; F = []
        for k in keys:
            me = out[k].data; co = [kc(v.co) for v in me.vertices]; R = np.array([c.vector for c in me.corner_normals]).reshape(-1, 3, 3).mean(1)
            for p, r in zip(me.polygons, R):
                pn = np.array(p.normal); L = max((me.vertices[a].co-me.vertices[b].co).length for a, b in p.edge_keys); thin = 2*p.area/(L*L+1e-12) < .08 or p.area < 1e-5; b = r/(np.linalg.norm(r)+1e-12) if thin else pn      # slivers have no direction of their own
                F.append((k, p.index, b)); w = p.area*(.05 if thin else 1)
                for i in p.vertices: fan.setdefault(co[i], []).append((b, w))
        cor = {k: [] for k in keys}
        for k, i, b in F:
            me = out[k].data
            for v in me.polygons[i].vertices: g = sum((n*w for n, w in fan[kc(me.vertices[v].co)] if n@b > lim), b*1e-9); cor[k].append(g/np.linalg.norm(g))
        for k in keys: out[k].data.normals_split_custom_set(cor[k]); out[k].data.update()
if "even_bonnet" in C:
    import reshape
    reshape.shade_bonnet(out["Paint"].data, json.loads(scn["even_bonnet"]), C["even_bonnet"])
if "flat_panels" in C:
    import reshape
    for k in ("Trim", "Tailgate_T"): reshape.shade(out[k].data, json.loads(scn["flat_panels"]))
if "sheets" in C:
    import sheet
    for k in C["sheets"]["parts"]: sheet.Sheets(C["sheets"]).shade(out[k].data)
# one shared atlas for trim + housings + lights
grp = [out[k] for k in TARGET if k not in PAINT and k not in ("Glass", "Chrome") and not k.endswith("_G")]
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in grp]; bpy.context.view_layer.objects.active = grp[0]
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.003, rotate=True); bpy.ops.object.mode_set(mode='OBJECT')
for o in grp:
    for d in o.data.uv_layers[0].data: d.uv *= .985                    # leaves a strip at the top for doors.SWATCH

# ---- bake (Cycles, emission, selected to active) ----
scn.render.engine = 'CYCLES'; scn.cycles.samples = 4; scn.cycles.device = 'CPU'; scn.view_settings.view_transform = 'Standard'
scn.render.bake.use_selected_to_active = True; scn.render.bake.cage_extrusion = .02; scn.render.bake.max_ray_distance = .05; scn.render.bake.margin = 6
def bake(objs, img):
    mt = D.materials.new("B_"+img.name); mt.use_nodes = True; nd = mt.node_tree.nodes.new("ShaderNodeTexImage"); nd.image = img; mt.node_tree.nodes.active = nd
    scn.render.bake.use_clear = True
    for o in objs:
        o.data.materials.clear(); o.data.materials.append(mt)
        src = D.objects["HP_All"]; src.hide_render = False; src.hide_set(False)
        active(o); src.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.bake(type='EMIT', use_clear=scn.render.bake.use_clear); scn.render.bake.use_clear = False
for o in D.objects: o.hide_render = True
for o in out.values(): o.hide_render = False
raw = {k: D.images.new("raw_"+k, *([1024]*2 if k == "Paint" else [512]*2)) for k in PAINT}
for k, i in raw.items(): bake([out[k]], i)
it = D.images.new("trim_raw", 1024, 1024); bake(grp, it)
ih = D.images.new("housing_raw", 1024, 1024); bake([out[k] for k in ("LensL", "LensR") if k in out], ih)
px = lambda i: np.array(i.pixels[:], np.float32).reshape(i.size[1], i.size[0], 4)
def save(a, name):
    i = D.images.new(name, a.shape[1], a.shape[0], alpha=True); i.alpha_mode = 'STRAIGHT'; i.pixels.foreach_set(a.astype(np.float32).reshape(-1)); i.filepath_raw = os.path.join(TEXDIR, name+".png"); i.file_format = 'PNG'; i.save(); return i
PLAIN = C["paint"].get("plain")                                        # opt-in: nothing baked shows, the paint is even and the trim plain black
def drawn(o, uv, H, q):
    """how dark each texel of the part is under a thin line {"top": [[|x|, y], ...] or "side": [[y, z], ...], "width": metres, "z": [low, high] (opt-in): only at this height}"""
    a = np.zeros((H, H)); k, (i, j) = (2, (0, 1)) if "top" in q else (0, (1, 2)); L = np.array(q.get("top") or q["side"], float); flat = lambda X: np.stack([abs(X[:, i]) if i == 0 else X[:, i], X[:, j]], 1); w = q["width"]/2
    for p in o.data.polygons:
        X = np.array([o.data.vertices[v].co for v in p.vertices]); f = flat(X)
        if abs(p.normal[k]) < .3 or ("z" in q and not q["z"][0] < X[:, 2].mean() < q["z"][1]) or (f.max(0) < L.min(0)-.01).any() or (f.min(0) > L.max(0)+.01).any(): continue
        t = np.array([uv[l].uv for l in p.loop_indices])*H; yy, xx = texels(t/H, H, 1); b = (np.c_[xx+.5, yy+.5]-t[0])@np.linalg.pinv(t[1:]-t[0]); c = flat(X[0]+b@(X[1:]-X[0])); m = np.sqrt(p.area/max(abs(np.cross(t[1]-t[0], t[2]-t[0]))/2, 1e-6)); d = np.full(len(c), 9.)          # m: metres a texel
        for u, v in zip(L[:-1], L[1:]): e = v-u; d = np.minimum(d, np.linalg.norm(c-u-np.clip((c-u)@e/(e@e), 0, 1)[:, None]*e, axis=1))
        a[yy, xx] = np.maximum(a[yy, xx], .85*np.clip((max(w, .8*m)-d)/m+.5, 0, 1))
    return a
PW, PC = np.array(C["paint"]["weights"], np.float32), C["paint"]["colour"]; ch = int(np.argmax(PC))
# paint overlays: black lines, alpha = how much darker than the flat Meshy paint (in its brightest channel). The part's own Color shows through the rest.
key = lambda c: tuple(round(x, 5) for x in c); owner = {k: {key(v.co) for v in out[k].data.vertices} for k in PAINT}
for k in PAINT:
    a = px(raw[k]); H = a.shape[0]; ov = np.zeros_like(a); al = np.clip((.86-a[..., ch]/PC[ch])/.45, 0, 1)*.85; al[(a[..., 2] < .02) & (a[..., 0] < .02) & (a[..., 1] < .02)] = 0   # unbaked texels
    me = out[k].data; uvl = me.uv_layers[0].data; others = set().union(*(owner[q] for q in PAINT if q != k)); cnt = {}; ln, fr = np.zeros((H, H)), np.ones((H, H))
    for p in me.polygons:
        for e in p.edge_keys: cnt[e] = cnt.get(e, 0)+1
    for p in me.polygons:                                              # shut lines: an even 3 mm on both sides of every door / tailgate edge
        for q in range(3):
            l0, l1 = p.loop_indices[q], p.loop_indices[(q+1) % 3]; v0, v1 = me.loops[l0].vertex_index, me.loops[l1].vertex_index
            if cnt[tuple(sorted((v0, v1)))] > 1: continue
            shut = key(me.vertices[v0].co) in others and key(me.vertices[v1].co) in others
            A, B_ = np.array(uvl[l0].uv)*H, np.array(uvl[l1].uv)*H; d3 = (me.vertices[v1].co-me.vertices[v0].co).length; d = B_-A; hw = max(.9, (.003 if shut else .018)*np.linalg.norm(d)/(d3+1e-9))
            lo = np.maximum(np.floor(np.minimum(A, B_)-hw-2), 0).astype(int); hi = np.minimum(np.ceil(np.maximum(A, B_)+hw+2), H).astype(int)
            gx, gy = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1])); g = np.stack([gx+.5, gy+.5], -1)-A; tt = np.clip(g@d/(d@d+1e-9), 0, 1); dist = np.linalg.norm(g-tt[..., None]*d, axis=-1)
            if shut: ln[gy, gx] = np.maximum(ln[gy, gx], .85*np.clip(hw+.5-dist, 0, 1))
            else: fr[gy, gx] = np.minimum(fr[gy, gx], np.clip(dist-hw+.5, 0, 1))                          # Meshy's ragged dark fringe next to glass, lamps and trim
    if "mirror" in me.attributes:                                      # owner rule: side mirrors are all body colour, so nothing dark on them
        for p, m in zip(me.polygons, me.attributes["mirror"].data):
            if m.value: al[texels([uvl[i].uv for i in p.loop_indices], H, 1)] = 0
    if PLAIN:
        al[:] = 0
        for q in C["paint"].get("lines", []) if k != "Tailgate" else (): ln = np.maximum(ln, drawn(out[k], uvl, H, q))
        if k == "Tailgate" and C["tailgate"].get("black"): ln[:] = 1   # a black panel in every shop colour
    ov[..., :3] = .02; ov[..., 3] = np.maximum(al*fr, ln)
    if "modelled" in C and k == "Paint" and any(b[0] == "Body_Paint" for q in modelled.Q["pieces"] for b in q["bands"]): ov[int(.996*H)-2:, :, 3] = 0          # a new piece in the shop colour (like a wing) takes its colour from this strip: nothing dark there
    save(ov, NAME.get(k, k).replace("_Paint", "")+"_Overlay")
t = px(it)[..., :3]; k = np.clip((t@PW-C["paint"].get("clean_trim", .06))/.1, 0, 1)[..., None]*(abs(PW.sum()) < 1e-6 or "clean_trim" in C["paint"]); t = t*(1-k)+np.array(C["black"])*k     # no paint colour left in the trim
t[..., 1:] = np.minimum(t[..., 1:], t[..., :1]+.012)                   # and no bluish cast (edge fringes, the panel in the lower grille)
if PLAIN: t[:] = C["black"]
hs = px(ih)[..., :3].sum(2) > .05; t[hs] = .50+.5*t[hs]                  # headlight housings: light silver by day, Meshy's detail kept
t[1012:] = .045                                                        # doors.SWATCH
if "rebuild" in C: t[1012:, 900:960] = .012; t[1012:, 960:] = C["rebuild"].get("stripe_colour", [.045]*3)          # the vent's floor, the stripes
if "modelled" in C:
    for i, c in enumerate(modelled.Q["colours"].values()): t[1012:, i*36:i*36+36] = c
for l in C.get("side_lamps", []):                                      # their own colour, which the clean-up above takes for paint
    me = out["Trim"].data; uvl = me.uv_layers[0].data; p = [p for p in me.polygons if abs(p.center.x) > l.get("x", .55)]; q = seams.sdf(np.array([p_.center[1:] for p_ in p]), seams.rounded(l["outline"])) > 0
    if not q.any(): raise SystemExit("STOP: side lamp %r in car.json is not on the body" % l["name"])
    for p_ in [a for a, b in zip(p, q) if b]:
        t[texels([uvl[i].uv for i in p_.loop_indices], 1024, 2)] = l["colour"]
save(np.dstack([t, np.ones((1024, 1024))]), "Trim_Color")

# ---- shared wheels + interior (library.py) ----
with D.libraries.load(os.path.join(PIPE, "library.blend")) as (f, t): t.objects = [n for n in f.objects if n.split("_")[0] in ("Tyre", "Rim", "BrakeDisc", "Caliper", "Interior")]
if "rim_style" in C:                                                   # another rim from the library, same names: still one Rim per wheel
    with D.libraries.load(os.path.join(PIPE, "library.blend")) as (f, t2): t2.objects = [n for n in f.objects if n.startswith("RimStyle_"+C["rim_style"]+"_")]
    if len(t2.objects) != 4: raise SystemExit("STOP: library.blend has no rim_style %r" % C["rim_style"])
    for o in [o for o in t.objects if o.name.startswith("Rim_")]: t.objects.remove(o); D.objects.remove(o)
    for o in t2.objects: o.name = "Rim_"+o.name[-2:]; t.objects.append(o)
for o in t.objects: scn.collection.objects.link(o); o.hide_render = False
if SEATS:
    m = D.objects["Interior_Seats"].data.materials[0]; m.name = "Seats"; next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*SEATS, 1)
if RIMS:                                                               # one bright metal for the four rims; the shop colours them as before
    m = D.materials.new("Rim"); m.use_nodes = True; i = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs; i["Base Color"].default_value = (*RIMS, 1); i["Metallic"].default_value = 1; i["Roughness"].default_value = .15
    for o in t.objects:
        if o.name.startswith("Rim_"): o.data.materials.clear(); o.data.materials.append(m)
if BEHIND:                                                             # what shows between the spokes is dark, so they stand out
    import bmesh
    for m in {o.data.materials[0] for o in t.objects if o.name.startswith(("BrakeDisc_", "Caliper_"))}: next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*BEHIND, 1)
    if "caliper_colour" in C:                                          # opt-in [r, g, b]: calipers in a colour of their own that shows between the spokes
        m = D.materials.new("Caliper"); m.use_nodes = True; next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*C["caliper_colour"], 1)
        for o in t.objects: o.name.startswith("Caliper_") and (o.data.materials.clear(), o.data.materials.append(m))
    for r in [o for o in t.objects if o.name.startswith("Rim_")]:      # the barrel, not the outer lip: it still turns with the wheel, but has the tyre's colour
        w = D.objects["Tyre_"+r.name[-2:]]; X = lambda p: abs((r.matrix_world@p).x); lim = max(X(v.co) for v in r.data.vertices)-.1; R = lambda p: (p.y**2+p.z**2)**.5
        rb, wb = bmesh.new(), bmesh.new(); rb.from_mesh(r.data); wb.from_mesh(w.data); f = [q for q in rb.faces if X(q.calc_center_median()) < lim and R(q.calc_center_median()) > .2]; M = w.matrix_world.inverted()@r.matrix_world
        for q in f: wb.faces.new([wb.verts.new(M@v.co) for v in q.verts]).smooth = q.smooth
        print("LP behind the spokes", r.name, len(f), "faces to the tyre"); bmesh.ops.delete(rb, geom=f, context='FACES'); rb.to_mesh(r.data); wb.to_mesh(w.data)
from mathutils.bvhtree import BVHTree
hp = D.objects["HP_All"].data; bv = BVHTree.FromPolygons([v.co for v in hp.vertices], [p.vertices for p in hp.polygons])
if "wheels" in C.get("modelled", {}): modelled.wheels(modelled.Q["wheels"])
if "modelled" in C: new = modelled.pieces(modelled.body())
if "open" in C["cabin"]: modelled.cabin()
else: doors.cards(D.objects["Interior"]); interior.fit(D.objects["Interior"], D.objects["Interior_Seats"], bv)
if "HP_New" in D.objects:                                              # rebuild.py: new shapes go in as they are
    me = D.objects["HP_New"].data; doors.add(out["Trim"], [v.co[:] for v in me.vertices], [tuple(p.vertices) for p in me.polygons], [{-1: (.97, .996), -2: (.91, .996)}.get(round(me.uv_layers[0].data[p.loop_start].uv.x), doors.SWATCH) for p in me.polygons], .75 if "panel" in C["rebuild"] else .6); print("LP New", len(me.polygons))
for o in [o for o in D.objects if o.name.startswith("HP_")]: D.objects.remove(o)
if "exhaust" in C: doors.exhaust(out)
doors.build(out, D.objects["Interior"])
if "edge_flaps" in C:                                                  # opt-in, metres: swing_gap can fold the narrow triangles at a door's edge over; those slivers look inwards and would turn the shading of the whole edge, so they go
    for k in ("DoorFL", "DoorFR"):
        me = out[k].data; F = np.array([p.vertices[:] for p in me.polygons]); g = np.array([p.normal*p.area for p in me.polygons]); own = np.zeros((len(me.vertices), 3)); [np.add.at(own, F[:, i], g) for i in range(3)]; keep = np.array([c.vector for c in me.corner_normals]); at = {}
        for l, q in zip(me.loops, keep): at.setdefault(l.vertex_index, []).append(q)
        big = np.array([max((me.vertices[a].co-me.vertices[b].co).length for a, b in p.edge_keys) for p in me.polygons]); b2 = np.array([p.area for p in me.polygons])/big*2; name = [kc(v.co) for v in me.vertices]; X = np.array([v.co for v in me.vertices]); C2 = X[F].mean(1); gone = np.zeros(len(F), bool); skin = np.array([not a.value for a in me.attributes["mirror"].data]) if "mirror" in me.attributes else np.ones(len(F), bool)          # not the mirrors: thin on purpose
        for i in np.where((b2 < C["edge_flaps"]) & skin)[0]: near = (np.linalg.norm(C2-C2[i], axis=1) < .08) & (b2 > b2[i]) & skin; m = g[near].sum(0); gone[i] = near.any() and g[i]@m < -.2*np.linalg.norm(g[i])*np.linalg.norm(m)
        Old = collections.namedtuple("Old", "index loops verts"); me_old = [Old(p.index, tuple(p.loop_indices), tuple(p.vertices)) for p in me.polygons]; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.where(gone)[0]], context='FACES'); bm.to_mesh(me); bm.free(); me.update()
        own = np.zeros_like(own); [np.add.at(own, F[~gone][:, i], g[~gone]) for i in range(3)]; own_at = {name[v]: own[v]/np.linalg.norm(own[v]) for v in range(len(own)) if own[v].any()}; hit = {name[v] for v in F[gone].flat}; was = {(name[v], kc(C2[p.index])): keep[l] for p in me_old for l, v in zip(p.loops, p.verts)}
        me.normals_split_custom_set([tuple(own_at[kc(me.vertices[v].co)] if kc(me.vertices[v].co) in hit else was[kc(me.vertices[v].co), kc(c)]) for p, c in zip(me.polygons, C2[~gone]) for v in p.vertices]); me.update(); print("edge flaps", k, gone.sum())
if "modelled" in C: modelled.put(new)
tot = 0
for o in D.objects:
    if o.type == 'MESH': o.data.calc_loop_triangles(); k = len(o.data.loop_triangles); tot += k
print("TOTAL", tot, "objects", len(D.objects), [o.name for o in D.objects])
bpy.ops.wm.save_as_mainfile(filepath=blend("export"))
