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
        if v > 1 and any(p["name"] == "Rooms" for p in P["parts"]): break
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
    GLOW = []                                                          # textures with a glow map (<texture>_Emissive.png): weak by day, stronger at night, as in the game
    for m in bpy.data.materials:
        t = P["materials"].get(m.name.split(".")[0], {}).get("texture"); e = os.path.join(ROOT, "Textures", os.path.splitext(t or "x")[0]+"_Emissive.png")
        if not t or not os.path.exists(e): continue
        nt = m.node_tree; s = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'); c = nt.nodes.new("ShaderNodeTexImage"); c.image = bpy.data.images.load(os.path.join(ROOT, "Textures", t), check_existing=True)
        g = nt.nodes.new("ShaderNodeTexImage"); g.image = bpy.data.images.load(e, check_existing=True); g.image.colorspace_settings.name = 'Non-Color'; k = nt.nodes.new("ShaderNodeMath"); k.operation = 'MULTIPLY'
        w = nt.nodes.new("ShaderNodeMix"); w.data_type = 'RGBA'; w.blend_type = 'MULTIPLY'; w.inputs[0].default_value = 1; w.inputs[7].default_value = (1, .80, .56, 1)
        nt.links.new(c.outputs[0], w.inputs[6]); nt.links.new(w.outputs[2], s.inputs["Emission Color"]); nt.links.new(g.outputs[0], k.inputs[0]); nt.links.new(k.outputs[0], s.inputs["Emission Strength"]); GLOW.append(k.inputs[1])
    lo, hi = np.min([b[0] for b in boxes], 0), np.max([b[1] for b in boxes], 0); mid, size = Vector((lo+hi)/2), Vector(hi-lo); R = size.length/2; BIG = size.z > 6 and any(p["name"] == "Rooms" for p in P["parts"])
    if BIG:                                                            # one variant is enough
        n1 = boxes[0]; lo, hi = np.array(n1[0]), np.array(n1[1]); mid, size = Vector((lo+hi)/2), Vector(hi-lo); R = size.length/2
    def flat(c, r):
        m = bpy.data.materials.new("f"); m.use_nodes = True; s = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); s.inputs["Base Color"].default_value = (*c, 1); s.inputs["Roughness"].default_value = r; return m
    bpy.ops.mesh.primitive_plane_add(size=60*R+50, location=(mid.x, mid.y, -.002)); bpy.context.object.data.materials.append(flat((.1, .1, .11), .8))
    S.render.engine = 'BLENDER_EEVEE'; S.eevee.taa_render_samples = 16; S.view_settings.view_transform = 'Standard'; S.render.image_settings.file_format = 'JPEG'; S.render.resolution_x, S.render.resolution_y = 840, 560
    S.world = bpy.data.worlds.new("w"); S.world.use_nodes = True; bg = S.world.node_tree.nodes["Background"].inputs
    sun = bpy.data.objects.new("s", bpy.data.lights.new("s", 'SUN')); sun.rotation_euler = (.75, .1, -.5); S.collection.objects.link(sun)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); S.collection.objects.link(cam); S.camera = cam; cam.data.lens = 40; cam.data.clip_end = 100*R+100; cam.data.clip_start = .02
    views = [("day", (-.7, -1, .32), 2.75, 1), ("night", (.7, -1, .2), 2.75, 0), ("back", (.7, 1, .4), 2.75, 1), ("close", (-.35, -1, .12), 1.35, 1)]
    if BIG: views = [("day", (.72, -1, .10), 3.0, 1), ("night", (.72, -1, 0), 2.75, 0), ("inside left", -.27, 0, 0), ("inside right", .27, 0, 0), ("upper floor", -.1, 1, 0), ("back", (.7, 1, .3), 2.9, 1)]
    for i, (k, d, near, day) in enumerate(views):
        bg[0].default_value = (.55, .66, .82, 1) if day else (.03, .04, .09, 1); bg[1].default_value = .8 if day else 1; sun.data.energy = 2.8 if day else .5
        for q in GLOW: q.default_value = .5 if day else 1.5
        sun.rotation_euler = (.75, .1, (.5 if BIG else -.5) if k != "back" else 2.6); at = mid.copy(); cam.data.lens = 40
        if isinstance(d, tuple): cam.location = at+Vector(d).normalized()*near*R; cam.location.z = max(cam.location.z, .15*R, .1) if not BIG else max(cam.location.z, 1.8)
        elif near == 0: at = Vector((mid.x+d*size.x, lo[1]+2, 2.0)); cam.location = Vector((mid.x+d*.55*size.x, lo[1]-min(8, .3*size.x+3), 1.75)); cam.data.lens = 30      # from the pavement into the ground floor
        else: at = Vector((mid.x+d*size.x, lo[1]+2, min(.36*size.z, 8))); cam.location = Vector((mid.x+d*size.x+1.5, lo[1]-7, at.z+1.4)); cam.data.lens = 28
        cam.rotation_euler = (at-cam.location).to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = os.path.join(OUT, "%d_%s.jpg" % (i, k)); bpy.ops.render.render(write_still=True)
    sys.stdout.flush()
else:
    import subprocess, tempfile, glob
    from PIL import Image, ImageDraw
    PIPE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(PIPE, "..", "..", "Cars", "_Pipeline"))
    from process_car import BLENDER
    prop = os.path.abspath(os.path.join(PIPE, "..", sys.argv[1])); out = os.path.join(prop, "Build", sys.argv[1].lower()+"_look.jpg"); os.makedirs(os.path.dirname(out), exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "--python", os.path.abspath(__file__), "--", prop, t], capture_output=True, text=True, errors="replace")
        if r.returncode: sys.exit("STOP in look.py\n"+"\n".join((r.stdout+r.stderr).splitlines()[-12:]))
        shots = sorted(glob.glob(os.path.join(glob.escape(t), "*.jpg"))); im = Image.new("RGB", (1680, (len(shots)+1)//2*560)); d = ImageDraw.Draw(im)
        for i, f in enumerate(shots): x, y = i % 2*840, i//2*560; im.paste(Image.open(f), (x, y)); d.text((x+12, y+10), os.path.basename(f)[2:-4], fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0), font_size=28)
        im.save(out, quality=88)
    print("LOOK", out)
    if "--no-open" not in sys.argv and hasattr(os, "startfile"): os.startfile(out)
