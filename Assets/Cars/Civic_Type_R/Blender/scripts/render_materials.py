# Material previews (Eevee + Blender's bundled studio HDRI) and the 50 % side overlay (Workbench).
# Caller prepends OUT_DIR, TMP, VIEWS.
import bpy, os
import numpy as np
from mathutils import Vector
scn = bpy.context.scene
C_CAM = bpy.data.collections["COL_PreviewCams"]
REFS = list(bpy.data.collections["COL_Reference"].objects)
os.makedirs(OUT_DIR, exist_ok=True)

# world: HDRI lighting, plain grey backdrop for the camera
w = scn.world or bpy.data.worlds.new("World"); scn.world = w
nt = w.node_tree; nt.nodes.clear()
env = nt.nodes.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(os.path.join(bpy.utils.system_resource('DATAFILES'), 'studiolights', 'world', 'studio.exr'), check_existing=True)
bg_l, bg_c = nt.nodes.new("ShaderNodeBackground"), nt.nodes.new("ShaderNodeBackground")
bg_l.inputs[1].default_value = 1.6
scn.view_settings.exposure = 0.45
w.sun_angle = 0.6                                                              # soft shadow from the HDRI sun; bg_c.inputs[0].default_value = (0.62, 0.64, 0.67, 1)
lp, mix, out = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMixShader"), nt.nodes.new("ShaderNodeOutputWorld")
nt.links.new(env.outputs[0], bg_l.inputs[0]); nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
nt.links.new(bg_l.outputs[0], mix.inputs[1]); nt.links.new(bg_c.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs[0])

def prev_obj(name, data):
    o = bpy.data.objects.get(name)
    if o: bpy.data.objects.remove(o, do_unlink=True)
    o = bpy.data.objects.new(name, data); C_CAM.objects.link(o); return o
gm = bpy.data.meshes.new("PREVIEW_Ground"); gm.from_pydata([(-12, -12, -0.336), (12, -12, -0.336), (12, 12, -0.336), (-12, 12, -0.336)], [], [(0, 1, 2, 3)])
gmat = bpy.data.materials.get("Preview_Ground") or bpy.data.materials.new("Preview_Ground")
gmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.62, 0.63, 0.65, 1)
gmat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8
gm.materials.append(gmat); ground = prev_obj("PREVIEW_Ground", gm)
old = bpy.data.objects.get("PREVIEW_Sun")
if old: bpy.data.objects.remove(old, do_unlink=True)                           # HDRI light only (no shadow streaks)
cam_d = bpy.data.cameras.new("CAM_Wheel"); cam_d.lens = 50
cw = prev_obj("CAM_Wheel", cam_d); cw.location = (-2.35, 2.55, 0.30)
cw.rotation_euler = (Vector((-0.812, 1.4, 0.0)) - cw.location).to_track_quat('-Z', 'Y').to_euler()

def ev_shot(cam, path, wpx, hpx):
    scn.render.engine = 'BLENDER_EEVEE'; scn.eevee.taa_render_samples = 128
    scn.camera = bpy.data.objects[cam]
    scn.render.resolution_x, scn.render.resolution_y, scn.render.resolution_percentage = wpx, hpx, 100
    for o in REFS: o.hide_render = True
    ground.hide_render = cam == "CAM_Top"
    scn.render.film_transparent = False
    s = scn.render.image_settings; s.file_format, s.color_mode, s.compression = 'PNG', 'RGB', 90
    scn.render.filepath = path; bpy.ops.render.render(write_still=True)
    if os.path.getsize(path) > 950_000:                                           # keep previews under 1 MB
        img = bpy.data.images.load(path); jp = path[:-4] + ".jpg"
        img.filepath_raw = jp; img.file_format = 'JPEG'; s.quality = 90; img.save(); bpy.data.images.remove(img); os.remove(path); path = jp
    return path

for name, cam, wpx, hpx in VIEWS:
    p = ev_shot(cam, os.path.join(OUT_DIR, name + ".png"), wpx, hpx); print("SHOT", os.path.basename(p), os.path.getsize(p))

# overlay: model tinted orange (Workbench) blended 50 % over the side photo
ground.hide_render = True
scn.render.engine = 'BLENDER_WORKBENCH'
sh = scn.display.shading
def wb(path, show_model, tex, tint=None):
    scn.camera = bpy.data.objects["CAM_Side"]
    scn.render.resolution_x, scn.render.resolution_y = 1400, 640
    for o in REFS: o.hide_render = not (tex and o.name == "REF_Side")
    for c in ("COL_Body", "COL_Wheels_Placeholder", "COL_Interior"): bpy.data.collections[c].hide_render = not show_model
    sh.color_type = 'TEXTURE' if tex else 'SINGLE'
    if tint: sh.single_color = tint
    sh.light = 'FLAT' if tex else 'STUDIO'; sh.show_cavity = sh.show_object_outline = False
    scn.render.film_transparent = not tex
    scn.render.image_settings.color_mode = 'RGB' if tex else 'RGBA'
    scn.render.filepath = path; bpy.ops.render.render(write_still=True); return path
a = wb(os.path.join(TMP, "ov_model.png"), True, False, (1.0, 0.35, 0.05))
b = wb(os.path.join(TMP, "ov_ref.png"), False, True)
for c in ("COL_Body", "COL_Wheels_Placeholder", "COL_Interior"): bpy.data.collections[c].hide_render = False
ia, ib = bpy.data.images.load(a), bpy.data.images.load(b)
pa, pb = np.array(ia.pixels[:]).reshape(-1, 4), np.array(ib.pixels[:]).reshape(-1, 4)
al = 0.5 * pa[:, 3:]; o_ = pb.copy(); o_[:, :3] = pb[:, :3] * (1 - al) + pa[:, :3] * al; o_[:, 3] = 1
outi = bpy.data.images.new("ov", 1400, 640); outi.pixels[:] = o_.clip(0, 1).reshape(-1)
outi.filepath_raw = os.path.join(OUT_DIR, "side_reference_overlay.jpg"); outi.file_format = "JPEG"
scn.render.image_settings.quality = 88; outi.save()
for i in (ia, ib, outi): bpy.data.images.remove(i)
print("SHOT overlay", os.path.getsize(os.path.join(OUT_DIR, "side_reference_overlay.jpg")))
