# Step 2: blender -b Kaze_RS_Meshy_split.blend --python lowpoly.py -> Kaze_RS_Meshy_export.blend + Textures/*.png
# Decimates each part, gives it new UVs, bakes the cleaned Meshy texture onto them, adds the scripted car's wheels + interior.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from mathutils.kdtree import KDTree
scn = bpy.context.scene; D = bpy.data
TARGET = {"Paint": 10500, "Trim": 7500, "Glass": 900, "Wing": 900, "LensL": 120, "LensR": 120, "HeadlightL": 90, "HeadlightR": 90,
          "TaillightL": 110, "TaillightR": 110, "ReverseL": 30, "ReverseR": 30}
NAME = {"Paint": "Body_Paint", "Trim": "Trim_Black", "LensL": "Light_HousingL", "LensR": "Light_HousingR"}
def active(o):
    bpy.ops.object.select_all(action='DESELECT'); o.hide_set(False); o.select_set(True); bpy.context.view_layer.objects.active = o
# nearest high-poly normal, so decimated parts keep the original shading across the part borders
hp = D.objects["HP_All"].data; n = len(hp.vertices); hc = np.empty(n*3); hp.vertices.foreach_get('co', hc); hc = hc.reshape(-1, 3)
hn = np.empty(n*3); hp.attributes["hpn"].data.foreach_get('vector', hn); hn = hn.reshape(-1, 3)
he = np.empty(len(hp.edges)*2, int); hp.edges.foreach_get('vertices', he); he = he.reshape(-1, 2); dg = np.bincount(he.ravel(), minlength=n)[:, None]
for _ in range(4):                                                     # calm Meshy's small surface wobbles
    s = np.zeros_like(hn); np.add.at(s, he[:, 0], hn[he[:, 1]]); np.add.at(s, he[:, 1], hn[he[:, 0]]); hn = hn+s/np.maximum(dg, 1); hn /= np.linalg.norm(hn, axis=1)[:, None]+1e-9
kd = KDTree(n); [kd.insert(c, i) for i, c in enumerate(hc)]; kd.balance()
out = {}
for key, tgt in TARGET.items():
    s = D.objects["HP_"+key]; o = s.copy(); o.data = s.data.copy(); o.name = NAME.get(key, key); o.data.name = o.name; scn.collection.objects.link(o); active(o)
    if key == "Trim":                                                  # the flat underside and wheel wells need almost no triangles
        import bmesh
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.dissolve_limit(bm, angle_limit=.035, verts=[v for v in bm.verts if v.co.z < -.1 and abs(v.co.x) < .8], edges=[e for e in bm.edges if all(v.co.z < -.1 and abs(v.co.x) < .8 for v in e.verts)])
        bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    m = o.modifiers.new("d", 'DECIMATE'); m.ratio = min(1, tgt/len(o.data.polygons)); m.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier="d")
    for a in [a.name for a in o.data.attributes if a.name == "hpn"]: o.data.attributes.remove(o.data.attributes[a])
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.004, area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT')
    me = o.data; nrm = []
    for v in me.vertices:
        best = next((hn[i] for c, i, d in kd.find_n(v.co, 6) if hn[i]@np.array(v.normal) > .6), np.array(v.normal)); nrm.append(best)
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.normals_split_custom_set_from_vertices(nrm); me.update()
    out[key] = o; print("LP", o.name, len(me.polygons))
# one shared atlas for trim + housings + lights
grp = [out[k] for k in TARGET if k not in ("Paint", "Glass")]
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in grp]; bpy.context.view_layer.objects.active = grp[0]
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.003, rotate=True); bpy.ops.object.mode_set(mode='OBJECT')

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
ip = D.images.new("paint_raw", 1024, 1024); bake([out["Paint"]], ip)
it = D.images.new("trim_raw", 1024, 1024); bake(grp, it)
px = lambda i: np.array(i.pixels[:], np.float32).reshape(i.size[1], i.size[0], 4)
def save(a, name):
    i = D.images.new(name, a.shape[1], a.shape[0], alpha=True); i.alpha_mode = 'STRAIGHT'; i.pixels.foreach_set(a.astype(np.float32).reshape(-1)); i.filepath_raw = ROOT+"\\Textures\\"+name+".png"; i.file_format = 'PNG'; i.save(); return i
# paint overlay: black lines, alpha = how much darker than the flat Meshy blue. The part's own Color shows through the rest.
a = px(ip); ov = np.zeros_like(a); al = np.clip((.86-a[..., 2])/.45, 0, 1)*.85; al[(a[..., 2] < .02) & (a[..., 0] < .02) & (a[..., 1] < .02)] = 0   # unbaked texels
ov[..., :3] = .02; ov[..., 3] = al; save(ov, "Body_Overlay")
t = px(it)[..., :3]; k = np.clip((t[..., 2]-t[..., 0]-.06)/.1, 0, 1)[..., None]; t = t*(1-k)+np.array([.105, .108, .112])*k     # no paint colour left in the trim
t[..., 1:] = np.minimum(t[..., 1:], t[..., :1]+.012)                   # and no bluish cast (edge fringes, the panel in the lower grille)
save(np.dstack([t, np.ones((1024, 1024))]), "Trim_Color")

# ---- the scripted Kaze RS wheels + interior ----
civ = r"G:\roblox games\claude projects\Assets\Cars\Civic_Type_R\Blender\Civic_Type_R_export.blend"
with D.libraries.load(civ) as (f, t): t.objects = [n for n in f.objects if n.split("_")[0] in ("Tyre", "Rim", "BrakeDisc", "Caliper", "Interior")]
for o in t.objects: scn.collection.objects.link(o); o.hide_render = False
from mathutils.bvhtree import BVHTree
from mathutils import Vector
hp = D.objects["HP_All"].data; bv = BVHTree.FromPolygons([v.co for v in hp.vertices], [p.vertices for p in hp.polygons])
for nm in ("Interior", "Interior_Seats"):                             # pull the interior inside the Meshy body (rays from the cabin's middle)
    o = D.objects[nm]; mv = 0
    for v in o.data.vertices:
        c = Vector((0, max(-1.3, min(.75, v.co.y)), .45)); d = v.co-c; L = d.length
        if L < 1e-4: continue
        h = bv.ray_cast(c, d/L, L+.03)
        if h[0] is not None: v.co = c+d/L*max(h[3]-.03, .05); mv += 1
    print("LP", nm, "pulled in", mv, "of", len(o.data.vertices))
for o in [o for o in D.objects if o.name.startswith("HP_")]: D.objects.remove(o)
tot = 0
for o in D.objects:
    if o.type == 'MESH': o.data.calc_loop_triangles(); k = len(o.data.loop_triangles); tot += k
print("TOTAL", tot, "objects", len(D.objects), [o.name for o in D.objects])
bpy.ops.wm.save_as_mainfile(filepath=ROOT+r"\Blender\Kaze_RS_Meshy_export.blend")
