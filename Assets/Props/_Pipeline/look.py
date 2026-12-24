# One picture for the owner: day, night, back and close-up, framed by the prop's own size. All variants stand side by side.
#   python look.py <Prop>   -> <Prop>/Build/<prop>_look.jpg, and opens it on the screen (--no-open: only write it)
# White neon parts are shown in a warm colour at night, because the game colours them.
import sys, os
if "--" in sys.argv:                                                   # inside Blender
    import bpy, json, glob, numpy as np
    from mathutils import Vector
    ROOT, OUT = sys.argv[sys.argv.index("--")+1:]; P = json.load(open(os.path.join(ROOT, "prop.json"), encoding="utf8")); name = P["name"]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    S = bpy.context.scene; n = P.get("variants", 1); x = 0; boxes = []; first = None
    neon = {p["name"]: P["materials"][p["material"]]["colour"] for p in P["parts"] if p.get("neon")}; alpha = {k for k, m in P["materials"].items() if m.get("alpha")}
    for v in range(1, n+1):
        with bpy.data.libraries.load(os.path.join(ROOT, "Blender", name+("_V%d" % v if n > 1 else "")+".blend")) as (a, b): b.objects = list(a.objects)
        M = [o for o in b.objects if o and o.type == 'MESH']; c = np.array([q.co for o in M for q in o.data.vertices]); lo, hi = c.min(0), c.max(0); dx = x-lo[0]
        for o in M: S.collection.objects.link(o); o.location.x += dx
        boxes.append((lo+[dx, 0, 0], hi+[dx, 0, 0])); x += hi[0]-lo[0]+.35*max(hi-lo)
        for o in M:
            key = next((k for k in neon if o.name.split(".")[0] == k), None)
            for m in o.data.materials:
                m.use_backface_culling = m.name.split(".")[0] not in alpha
                if key:
                    s = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); w = neon[key]; w = (1, .62, .3) if min(w) > .9 else w
                    s.inputs["Emission Color"].default_value = (*w, 1); s.inputs["Emission Strength"].default_value = 1.4
    lo, hi = np.min([b[0] for b in boxes], 0), np.max([b[1] for b in boxes], 0); mid, size = Vector((lo+hi)/2), Vector(hi-lo); R = size.length/2
    def flat(c, r):
        m = bpy.data.materials.new("f"); m.use_nodes = True; s = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); s.inputs["Base Color"].default_value = (*c, 1); s.inputs["Roughness"].default_value = r; return m
    bpy.ops.mesh.primitive_plane_add(size=60*R+50, location=(mid.x, mid.y, -.002)); bpy.context.object.data.materials.append(flat((.1, .1, .11), .8))
    S.render.engine = 'BLENDER_EEVEE'; S.eevee.taa_render_samples = 16; S.view_settings.view_transform = 'Standard'; S.render.image_settings.file_format = 'JPEG'; S.render.resolution_x, S.render.resolution_y = 840, 560
    S.world = bpy.data.worlds.new("w"); S.world.use_nodes = True; bg = S.world.node_tree.nodes["Background"].inputs
    sun = bpy.data.objects.new("s", bpy.data.lights.new("s", 'SUN')); sun.rotation_euler = (.75, .1, -.5); S.collection.objects.link(sun)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); S.collection.objects.link(cam); S.camera = cam; cam.data.lens = 40; cam.data.clip_end = 100*R+100; cam.data.clip_start = .02
    for k, d, near, day in (("day", (-.7, -1, .32), 2.75, 1), ("night", (.7, -1, .2), 2.75, 0), ("back", (.7, 1, .4), 2.75, 1), ("close", (-.35, -1, .12), 1.35, 1)):
        bg[0].default_value = (.55, .66, .82, 1) if day else (.03, .04, .09, 1); bg[1].default_value = .8 if day else 1; sun.data.energy = 2.8 if day else .5
        sun.rotation_euler = (.75, .1, -.5 if k != "back" else 2.6); d = Vector(d).normalized(); at = mid.copy(); cam.location = at+d*near*R; cam.location.z = max(cam.location.z, .15*R, .1)
        cam.rotation_euler = (at-cam.location).to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = os.path.join(OUT, k+".jpg"); bpy.ops.render.render(write_still=True)
    sys.stdout.flush()
else:
    import subprocess, tempfile
    from PIL import Image, ImageDraw
    PIPE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(PIPE, "..", "..", "Cars", "_Pipeline"))
    from process_car import BLENDER
    prop = os.path.abspath(os.path.join(PIPE, "..", sys.argv[1])); out = os.path.join(prop, "Build", sys.argv[1].lower()+"_look.jpg"); os.makedirs(os.path.dirname(out), exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "--python", os.path.abspath(__file__), "--", prop, t], capture_output=True, text=True, errors="replace")
        if r.returncode: sys.exit("STOP in look.py\n"+"\n".join((r.stdout+r.stderr).splitlines()[-12:]))
        im = Image.new("RGB", (1680, 1120)); d = ImageDraw.Draw(im)
        for i, k in enumerate(("day", "night", "back", "close")): x, y = i % 2*840, i//2*560; im.paste(Image.open(os.path.join(t, k+".jpg")), (x, y)); d.text((x+12, y+10), k, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0), font_size=28)
        im.save(out, quality=88)
    print("LOOK", out)
    if "--no-open" not in sys.argv and hasattr(os, "startfile"): os.startfile(out)
