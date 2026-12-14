# Civic Type R step 4: export. Run: blender -b Civic_Type_R_export.blend --python scripts/export.py
# Writes ../Export/Civic_Type_R.fbx and .glb (git-ignored). Settings recorded in Assets/PIPELINE.md.
# Tested 2026-12-14 (Open Cloud Model upload + GetObjects): the result is the same whatever axis_forward/global_scale
# say. 1 Blender metre arrives as 1 stud and the car's front (+Y here) faces +Z, so Studio normalises it with
# Model:ScaleTo(1 / 0.28) and a 180 deg turn about Y. Object origins arrive as the MeshPart pivots.
import bpy, os
BL = os.path.dirname(bpy.data.filepath)
EX = os.path.join(os.path.dirname(BL), "Export"); os.makedirs(EX, exist_ok=True)
bpy.ops.object.select_all(action='DESELECT')
sel = [o for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith(("REF_", "PREVIEW_", "CUT_"))]
for o in sel: o.hide_set(False); o.hide_viewport = False; o.select_set(True)
bpy.context.view_layer.objects.active = sel[0]
bpy.ops.export_scene.fbx(filepath=os.path.join(EX, "Civic_Type_R.fbx"), use_selection=True, object_types={'MESH'},
    apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y',
    bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type='OFF', add_leaf_bones=False,
    bake_anim=False, path_mode='AUTO')
bpy.ops.export_scene.gltf(filepath=os.path.join(EX, "Civic_Type_R.glb"), export_format='GLB', use_selection=True,
    export_yup=True, export_apply=True, export_materials='EXPORT', export_animations=False)
print("exported", len(sel), "objects:", [f for f in os.listdir(EX)], [os.path.getsize(os.path.join(EX, f)) for f in os.listdir(EX)])
