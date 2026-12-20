# Export of one built prop. blender -b Blender/<Prop>[_V<n>].blend --python export.py -- <prop folder> <variant>
# -> Build/<Prop>[_V<n>].fbx (+ _LOD.fbx when lod_triangles is set, by Decimate), its palette/textures and studio.json (README "Studio side").
# process_prop.py moves Build/ to Export/ once every check passes. FBX settings: the car export's, so the import path is the one that works.
import bpy, json, os, sys, shutil
ARG = sys.argv[sys.argv.index("--")+1:]; ROOT = os.path.abspath(ARG[0]); PROP = os.path.basename(ROOT); P = json.load(open(os.path.join(ROOT, "prop.json"), encoding="utf8"))
n = P.get("variants", 1); V = int(ARG[1]); OUT = os.path.join(ROOT, "Build"); os.makedirs(OUT, exist_ok=True); ST = .28
name = lambda v, lod="": PROP+("_V%d" % v if n > 1 else "")+lod+".fbx"
M = [o for o in bpy.context.scene.objects if o.type == 'MESH']
def fbx(f):
    bpy.ops.object.select_all(action='DESELECT')
    for o in M: o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, f), use_selection=True, object_types={'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL',
        axis_forward='-Z', axis_up='Y', bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type='OFF', add_leaf_bones=False, bake_anim=False,
        path_mode='COPY', embed_textures=True)
for o in M: o.data.calc_loop_triangles()
tri = sum(len(o.data.loop_triangles) for o in M); fbx(name(V)); print("EXPORTED", name(V), len(M), "parts", tri, "triangles")
if P.get("lod_triangles"):
    for o in M: o.modifiers.new("lod", 'DECIMATE').ratio = min(1, P["lod_triangles"]/tri)
    fbx(name(V, "_LOD")); print("EXPORTED", name(V, "_LOD"))
tex = {m["texture"] for m in P["materials"].values() if m.get("texture")} | ({PROP+"_Palette.png"} if any(not m.get("texture") for m in P["materials"].values()) else set())
for f in tex: shutil.copy(os.path.join(ROOT, "Textures", f), OUT)
def setup(p):
    o = bpy.context.scene.objects[p["name"]]; m = P["materials"][p["material"]]; c = p.get("collision", "hull"); big = max(o.dimensions)/ST
    s = {"Material": "Neon" if p.get("neon") else "SmoothPlastic", "Color": [round(255*x) for x in m.get("colour", (1, 1, 1))], "TextureID": m.get("texture") or PROP+"_Palette.png",
         "CanCollide": c != "none", "CollisionFidelity": {"none": "Box", "box": "Box", "hull": "Hull", "precise": "PreciseConvexDecomposition"}[c], "CastShadow": big >= 1}
    if m.get("alpha"): s["SurfaceAppearance"] = {"AlphaMode": "Transparency", "ColorMap": m["texture"]}
    if p.get("light"): s["Light"] = p["light"]
    return s
json.dump({"prop": PROP, "files": [name(v) for v in range(1, n+1)], "lod_files": [name(v, "_LOD") for v in range(1, n+1)] if P.get("lod_triangles") else [],
           "all_parts": {"Anchored": True, "CanTouch": False}, "tags": P.get("tags", []), "parts": {p["name"]: setup(p) for p in P["parts"]}},
          open(os.path.join(OUT, "studio.json"), "w", encoding="utf8"), indent=1)
