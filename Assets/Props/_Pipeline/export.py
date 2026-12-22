# Export of one built prop. blender -b Blender/<Prop>[_V<n>][_LOD].blend --python export.py -- <prop folder> <variant> [lod]
# -> Build/<Prop>[_V<n>][_LOD].fbx (the LOD comes from build.py's own LOD run; triangulated, with tangents), every colour/normal/rough/metal map
#    and studio.json (README "Studio side").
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
        path_mode='COPY', embed_textures=True, use_tspace=True)
for o in M: o.modifiers.new("tri", 'TRIANGULATE'); o.data.calc_loop_triangles()      # tangents need triangles; custom normals are kept
f = name(V, "_LOD"*(ARG[2:3] == ["lod"])); fbx(f); print("EXPORTED", f, len(M), "parts", sum(len(o.data.loop_triangles) for o in M), "triangles")
colour = lambda m: m.get("texture") or PROP+"_Palette.png"; stem = lambda m: os.path.splitext(colour(m))[0]
mapped = lambda m, k: stem(m)+"_"+k+".png" if os.path.exists(os.path.join(ROOT, "Textures", stem(m)+"_"+k+".png")) else None
for m in P["materials"].values():                                      # versions: other colour maps for the same uvs (opt-in, e.g. the Kirigaoka sheet tones)
    for f in filter(None, [colour(m)]+[mapped(m, k) for k in ("Normal", "Rough", "Metal")]+m.get("versions", [])): shutil.copy(os.path.join(ROOT, "Textures", f), OUT)
def setup(p):
    o = bpy.context.scene.objects[p["name"]]; m = P["materials"][p["material"]]; c = p.get("collision", "hull"); big = max(o.dimensions)/ST
    s = {"Material": "Neon" if p.get("neon") else "SmoothPlastic", "Color": [round(255*x) for x in m.get("colour", (1, 1, 1))],
         "CanCollide": c != "none", "CollisionFidelity": {"none": "Box", "box": "Box", "hull": "Hull", "precise": "PreciseConvexDecomposition"}[c], "CastShadow": big >= 1}
    if not p.get("neon"):                                              # Neon glows in its Color; a SurfaceAppearance would hide that
        a = {"ColorMap": colour(m), "NormalMap": mapped(m, "Normal"), "RoughnessMap": mapped(m, "Rough"), "MetalnessMap": mapped(m, "Metal")}
        s["SurfaceAppearance"] = {k: v for k, v in a.items() if v}
        if m.get("tint"): s["SurfaceAppearance"]["Color"] = [round(255*x) for x in m["tint"]]      # tints the colour map (the part Color would be hidden)
        if m.get("alpha"): s["SurfaceAppearance"]["AlphaMode"] = "Transparency"; s["DoubleSided"] = True       # cards: one face, drawn from both sides
    if m.get("versions"): s["ColorMapVersions"] = m["versions"]       # swap in for ColorMap; NormalMap and RoughnessMap stay
    if p.get("light"): s["Light"] = p["light"]
    return s
json.dump({"prop": PROP, "files": [name(v) for v in range(1, n+1)], "lod_files": [name(v, "_LOD") for v in range(1, n+1)] if P.get("lod_triangles") else [],
           "all_parts": {"Anchored": True, "CanTouch": False}, "tags": P.get("tags", []), "parts": {p["name"]: setup(p) for p in P["parts"]}},
          open(os.path.join(OUT, "studio.json"), "w", encoding="utf8"), indent=1)
