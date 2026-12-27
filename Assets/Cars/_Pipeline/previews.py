# Preview renders, every material one-sided like in Roblox. blender -b <Car>_export.blend --python previews.py -- <car folder> <out folder> [name ...]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from math import radians
from mathutils import Vector
from checks import OPEN, pose, group
D = bpy.data; S = bpy.context.scene; T = TEXDIR; arg = ARG[1:]; OUT = os.path.abspath(arg[0])
def mat(name, col, rough=.4, metal=0., emit=0., alpha=1., img=None, overlay=False, coat=0.):
    m = D.materials.new(name); m.use_nodes = True; m.use_backface_culling = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; i = b.inputs
    i["Base Color"].default_value = (*col, 1); i["Roughness"].default_value = rough; i["Metallic"].default_value = metal; i["Coat Weight"].default_value = coat; i["Alpha"].default_value = alpha
    if emit: i["Emission Color"].default_value = (*col, 1); i["Emission Strength"].default_value = emit
    if alpha < 1: m.surface_render_method = 'BLENDED'
    if img:
        x = nt.nodes.new("ShaderNodeTexImage"); x.image = D.images.load(os.path.join(T, img))
        if overlay:
            mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*col, 1); nt.links.new(x.outputs[0], mx.inputs[7]); nt.links.new(x.outputs[1], mx.inputs[0]); nt.links.new(mx.outputs[2], i["Base Color"])
        else: nt.links.new(x.outputs[0], i["Base Color"])
    return m
def put(o, m): o.data.materials.clear(); o.data.materials.append(m)
def dress(paint=(.02, .10, .42), rim=None):
    shine = (.15, 1) if RIMS and not rim else (.3, .8); rim = rim or RIMS or (.05,)*3
    trim = mat("trim", (1,)*3, .5, img="Trim_Color.png"); glass = mat("glass", (.02, .025, .03), .05, alpha=C["glass"].get("clear", .55))
    for o in D.objects:
        k = o.name
        if o.type != 'MESH' or k == "floor": continue
        if k in OPEN or k == "Body_Paint": put(o, mat(k, paint, .35, .2, coat=1, img=k.replace("_Paint", "")+"_Overlay.png", overlay=True))
        elif k.endswith("Glass"): put(o, glass)
        elif k == "Trim_Silver": put(o, mat(k, (1,)*3, .32, 1, img="Trim_Color.png"))
        elif k == "Trim_Gloss": put(o, mat(k, (1,)*3, .12, coat=1, img="Trim_Color.png"))
        elif k == "Chrome": put(o, mat(k, (.8, .8, .82), .15, 1))
        elif k.startswith("Headlight"): put(o, mat(k, (.9, .9, .88), .2, emit=.3))
        elif k.startswith("Taillight"): put(o, mat(k, (.55, .01, .01), .2, emit=.2))
        elif k.startswith("Reverse"): put(o, mat(k, (.8, .8, .8), .2))
        elif k.startswith("Rim"): put(o, mat(k, rim, *shine))
        elif k.startswith("Tyre"): put(o, mat(k, (.015,)*3, .8))
        elif k.startswith("BrakeDisc"): put(o, mat(k, BEHIND or (.4,)*3, .4, 0 if BEHIND else .8))
        elif k.startswith("Caliper"): put(o, mat(k, C.get("caliper_colour") or BEHIND or (.5, .02, .02), .4))
        elif k == "Interior_Seats": put(o, mat(k, SEATS or (.35, .02, .02), .8))
        elif k == "Interior": put(o, mat(k, (.04,)*3, .8))
        else: put(o, trim)
A = tuple(OPEN); M = (0, 0, .28)                                       # name: (camera, target, lens, open parts, red)
VIEWS = {"front_34": ((-4.2, 5.6, 1.7), M, 50, (), 0), "rear_34": ((4.2, -5.6, 1.8), M, 50, (), 0), "side": ((-9, 0, .6), M, 60, (), 0), "top": ((.01, 0, 10), M, 60, (), 0),
         "door_FL_open": ((-4.6, -1.6, 1.5), (-.4, .2, .25), 50, A[:1], 0), "all_open": ((-5.0, -5.2, 2.6), (0, -.2, .4), 45, A, 0), "recoloured": ((-4.2, 5.6, 1.7), M, 50, (), 1),
         "front": ((0, 7, .6), M, 60, (), 0), "rear": ((0, -7, .8), M, 60, (), 0), "x_jamb": ((-3.4, .5, .9), (-.5, .1, .25), 45, tuple(k for k in A if k in ("Door_FL", "Door_RL")), 0), "x_panel": ((-3.2, 2.6, 1.3), (-.8, -.1, .3), 45, A[:-1], 0),
         "x_boot": ((.8, -4.6, .9), (0, -1.6, .45), 50, A[-1:], 0), "x_hinge": ((-3.2, 3.0, 1.0), (-.95, .6, .25), 70, A[:1], 0), "x_tail": ((-1.6, -3.9, 1.4), (-.3, -2, .6), 60, (), 0), "x_head": ((-1.7, 3.9, .6), (-.4, 2, .3), 60, (), 0), "x_fender": ((-4.4, 3.4, 1.0), (-.95, .55, .28), 75, (), 0), "x_rdoor": ((-4, -2.2, .7), (-.8, -1.1, .3), 70, (), 0)}
if "modelled" in C: VIEWS.update(grille=((-.95, 3.7, .62), (-.24, 2.3, .17), 75, (), 0), headlight=((-1.45, 3.7, .55), (-.70, 2.1, .22), 90, (), 0), taillight=((1.35, -3.9, .95), (.6, -2.1, .42), 75, (), 0), wheel=((-3.4, 1.75, .10), (-.9, 1.4, .02), 85, (), 0), cabin=((-1.25, -1.55, 1.75), (.05, .25, .35), 40, (), 0), lid=((-.55, -3.6, 1.95), (0, -1.65, .50), 50, (), 0))
if "sheets" in C: VIEWS["top_rear"] = ((0, -4.3, 2.9), (0, -1.25, .62), 62, (), 0)          # close on the deck under a striped sky: every wave in the surface bends the stripes. The last view: it changes the materials
def stripes():
    nt = S.world.node_tree; c, w, r = [nt.nodes.new("ShaderNode"+k) for k in ("TexCoord", "TexWave", "ValToRGB")]; w.bands_direction = 'X'; w.inputs["Scale"].default_value = 2.2
    for e, p, v in zip(r.color_ramp.elements, (.45, .55), (.12, .97)): e.position = p; e.color = (v, v, v, 1)
    nt.links.new(c.outputs["Generated"], w.inputs[0]); nt.links.new(w.outputs[1], r.inputs[0]); nt.links.new(r.outputs[0], nt.nodes["Background"].inputs[0])
    for m in D.materials:
        if m.node_tree and "Principled BSDF" in m.node_tree.nodes and m.name != "floor": m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .06
if __name__ == "__main__":
    S.render.engine = 'BLENDER_EEVEE'; S.render.resolution_x, S.render.resolution_y = 1600, 900; S.eevee.taa_render_samples = 32; S.view_settings.view_transform = 'AgX'
    S.world = D.worlds.new("w"); S.world.use_nodes = True; S.world.node_tree.nodes["Background"].inputs[0].default_value = (.62, .68, .76, 1); S.world.node_tree.nodes["Background"].inputs[1].default_value = .9
    for o in [o for o in D.objects if o.type in ('LIGHT', 'CAMERA')]: D.objects.remove(o)
    for e, r in ((3.2, (40, 12, 35)), (1.2, (55, 0, 200))):
        l = D.lights.new("sun", 'SUN'); l.energy = e; l.angle = .1; lo = D.objects.new("sun", l); lo.rotation_euler = [radians(a) for a in r]; S.collection.objects.link(lo)
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -.336)); f = bpy.context.object; f.name = "floor"; put(f, mat("floor", (.22, .23, .24), .9))
    cam = D.objects.new("cam", D.cameras.new("cam")); S.collection.objects.link(cam); S.camera = cam; rest = {o.name: o.matrix_world.copy() for o in D.objects}; was = None; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 88
    for n, (p, t, lens, op, red) in VIEWS.items():
        if (len(arg) > 1 and n not in arg[1:]) or (len(arg) == 1 and n.startswith("x_")): continue
        if was != red: dress(*[(.45, .012, .015), (.75, .48, .10)]*red); was = red
        if n == "top_rear": stripes()
        for k in OPEN:
            for o in group(k): o.matrix_world = rest[o.name]
        bpy.context.view_layer.update(); ms = {k: pose(k, 1) for k in op}
        for k, m in ms.items():
            for o in group(k): o.matrix_world = m@rest[o.name]
        cam.location = p; cam.rotation_euler = (Vector(t)-Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens; S.render.filepath = os.path.join(OUT, n+".jpg"); bpy.ops.render.render(write_still=True)
