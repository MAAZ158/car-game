# Step 3: blender -b <Car>_export.blend --python export.py -- <car folder> -> Build/<file>.fbx + textures (process_car.py moves them to Export/ once every check passes)
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import shutil
T, OUT = TEXDIR, os.path.join(ROOT, "Build")
def mat(name, img):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; x = nt.nodes.new("ShaderNodeTexImage"); x.image = bpy.data.images.load(os.path.join(T, img))
    nt.links.new(x.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"]); return m
PAINT = [k for k in ("Body_Paint", "Door_FL", "Door_FR", "Door_RL", "Door_RR", "Tailgate", *MIRRORS) if k in bpy.data.objects]                                      # the shop colours these; each has its own overlay
trim, body = mat("Trim", "Trim_Color.png"), {k: mat(k.replace("_Paint", ""), k.replace("_Paint", "")+"_Overlay.png") for k in PAINT}
chrome = bpy.data.materials.new("Chrome"); chrome.use_nodes = True; i = chrome.node_tree.nodes["Principled BSDF"].inputs; i["Base Color"].default_value = (.8, .8, .82, 1); i["Metallic"].default_value = 1; i["Roughness"].default_value = .15
for m in body.values(): m.node_tree.links.new(m.node_tree.nodes[-1].outputs[1], m.node_tree.nodes["Principled BSDF"].inputs["Alpha"])
bpy.ops.object.select_all(action='DESELECT'); tot = {}
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    o.hide_set(False); o.select_set(True); k = o.name
    if k in PAINT: o.data.materials.clear(); o.data.materials.append(body[k])
    elif k.endswith(("_Trim", "_Mirror")) or k.startswith(("Trim_", "Light_Housing", "Headlight", "Taillight", "Reverse")): o.data.materials.clear(); o.data.materials.append(trim)
    elif k.endswith("Glass"): o.data.materials.clear()
    elif k == "Chrome": o.data.materials.clear(); o.data.materials.append(chrome)
    bpy.context.view_layer.objects.active = o; o.data.calc_loop_triangles(); tot[k] = len(o.data.loop_triangles)
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT); out = os.path.join(OUT, C["file"]+".fbx")
bpy.ops.export_scene.fbx(filepath=out, use_selection=True, object_types={'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL',
    axis_forward='-Z', axis_up='Y', bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type='OFF', add_leaf_bones=False, bake_anim=False,
    path_mode='COPY', embed_textures=True)
for f in ["Trim_Color.png"]+[m.name+"_Overlay.png" for m in body.values()]: shutil.copy(os.path.join(T, f), OUT)
print("EXPORTED", len(tot), "parts", sum(tot.values()), "triangles", os.path.getsize(out), "bytes", tot)
