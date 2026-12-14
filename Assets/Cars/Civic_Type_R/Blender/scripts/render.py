# Workbench preview renders. OUT_DIR / VIEWS set by the caller (prepended lines).
import bpy, os
import numpy as np
scn = bpy.context.scene
scn.render.engine = 'BLENDER_WORKBENCH'
sh = scn.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.show_object_outline = 'STUDIO', 'OBJECT', True, True
sh.cavity_type, sh.show_shadows = 'BOTH', False
scn.render.film_transparent = False
scn.world.color = (0.80, 0.82, 0.85) if scn.world else None
scn.render.image_settings.file_format, scn.render.image_settings.color_mode = 'PNG', 'RGB'
scn.render.image_settings.compression = 90
REFS = [o for o in bpy.data.collections["COL_Reference"].objects]
CUTS = [o for o in bpy.data.collections["COL_Cutters"].objects]
MODEL = [o for c in ("COL_Body", "COL_Wheels_Placeholder") for o in bpy.data.collections[c].objects]
os.makedirs(OUT_DIR, exist_ok=True)

def shot(cam, path, w, h, show_model=True, show_ref=None, tex=False, tint=None):
    scn.camera = bpy.data.objects[cam]
    scn.render.resolution_x, scn.render.resolution_y, scn.render.resolution_percentage = w, h, 100
    for o in REFS: o.hide_render = o.name != show_ref
    for o in MODEL: o.hide_render = not show_model
    for o in CUTS: o.hide_render = True
    sh.color_type = 'TEXTURE' if tex else ('SINGLE' if tint else 'OBJECT')
    if tint: sh.single_color = tint
    sh.show_cavity = sh.show_object_outline = not tex
    sh.light = 'FLAT' if tex else 'STUDIO'
    scn.render.film_transparent = bool(tint)
    scn.render.image_settings.color_mode = 'RGBA' if tint else 'RGB'
    scn.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path

for name, cam, w, h in VIEWS:
    p = shot(cam, os.path.join(OUT_DIR, name + ".png"), w, h)
    print("SHOT", name, os.path.getsize(p))

if OVERLAY:
    a = shot("CAM_Side", os.path.join(TMP, "ov_model.png"), 1400, 640, tint=(1.0, 0.35, 0.05))
    b = shot("CAM_Side", os.path.join(TMP, "ov_ref.png"), 1400, 640, show_model=False, show_ref="REF_Side", tex=True)
    ia, ib = bpy.data.images.load(a), bpy.data.images.load(b)
    pa, pb = np.array(ia.pixels[:]), np.array(ib.pixels[:])
    out = bpy.data.images.new("ov", 1400, 640); out.pixels[:] = list((pb.reshape(-1,4) * (1 - 0.5 * pa.reshape(-1,4)[:,3:]) + pa.reshape(-1,4) * 0.5 * pa.reshape(-1,4)[:,3:]).clip(0,1).reshape(-1) * np.tile([1,1,1,0],1400*640) + np.tile([0,0,0,1],1400*640))
    out.filepath_raw = os.path.join(OUT_DIR, "side_reference_overlay.jpg"); out.file_format = "JPEG"; scn.render.image_settings.quality = 88; out.save()
    for i in (ia, ib, out): bpy.data.images.remove(i)
    print("SHOT overlay", os.path.getsize(os.path.join(OUT_DIR, "side_reference_overlay.jpg")))
