# Step 3: blender -b Kaze_RS_Meshy_export.blend --python export.py -> Export/KazeRS_Meshy.fbx (same settings as the Civic, textures embedded)
import bpy, os
K = os.path.dirname(os.path.dirname(bpy.data.filepath)); T = os.path.join(K, "Textures")
def mat(name, img):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; x = nt.nodes.new("ShaderNodeTexImage"); x.image = bpy.data.images.load(os.path.join(T, img))
    nt.links.new(x.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"]); return m
trim, body = mat("Trim", "Trim_Color.png"), mat("Body", "Body_Overlay.png")
body.node_tree.links.new(body.node_tree.nodes[-1].outputs[1], body.node_tree.nodes["Principled BSDF"].inputs["Alpha"])
bpy.ops.object.select_all(action='DESELECT'); tot = {}
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    o.hide_set(False); o.select_set(True); k = o.name
    if k == "Body_Paint": o.data.materials.clear(); o.data.materials.append(body)
    elif k.startswith(("Trim_", "Wing", "Light_Housing", "Headlight", "Taillight", "Reverse")): o.data.materials.clear(); o.data.materials.append(trim)
    elif k == "Glass": o.data.materials.clear()
    bpy.context.view_layer.objects.active = o; o.data.calc_loop_triangles(); tot[k] = len(o.data.loop_triangles)
out = os.path.join(K, "Export", "KazeRS_Meshy.fbx"); os.makedirs(os.path.dirname(out), exist_ok=True)
bpy.ops.export_scene.fbx(filepath=out, use_selection=True, object_types={'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL',
    axis_forward='-Z', axis_up='Y', bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type='OFF', add_leaf_bones=False, bake_anim=False,
    path_mode='COPY', embed_textures=True)
print("EXPORTED", len(tot), "parts", sum(tot.values()), "triangles", os.path.getsize(out), "bytes", tot)
