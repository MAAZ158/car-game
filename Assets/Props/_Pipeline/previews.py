# Preview renders of one built prop (lighting and set-up from the car previews), every material one-sided like in Roblox.
# blender -b Blender/<Prop>[_V<n>].blend --python previews.py -- <prop folder> <out folder> <tag>
# -> <tag>_hero.jpg (three-quarter from the front at eye level, 1.7 m high and 13.5 m away, a 1.8 m grey person beside it) and <tag>_front/side/top/back.png (orthographic, one scale,
#    framed by size_m so variants compare). process_prop.py puts the four views and the first reference into <prop>_sheet.jpg.
import bpy, json, os, sys, numpy as np
from math import radians, atan, tan, sin, cos
from mathutils import Vector
ARG = sys.argv[sys.argv.index("--")+1:]; ROOT, OUT, TAG = os.path.abspath(ARG[0]), os.path.abspath(ARG[1]), ARG[2]; P = json.load(open(os.path.join(ROOT, "prop.json"), encoding="utf8"))
D = bpy.data; S = bpy.context.scene; os.makedirs(OUT, exist_ok=True)
M = [o for o in S.objects if o.type == 'MESH']; pts = [o.matrix_world@Vector(c) for o in M for c in o.bound_box]
lo, hi = (Vector([f(p[i] for p in pts) for i in range(3)]) for f in (min, max)); mid = (lo+hi)/2; X, Y, Z = np.max(np.array(P["size_m"], float).reshape(-1, 3), 0)     # per-variant sizes: the largest, so all variants share one scale
for p in P["parts"]:                                                   # neon parts glow; alpha parts are DoubleSided, as in Roblox
    for m in D.objects[p["name"]].data.materials:
        m.use_backface_culling = not P["materials"][p["material"]].get("alpha"); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        if p.get("neon"): b.inputs["Emission Color"].default_value = (*P["materials"][p["material"]]["colour"], 1); b.inputs["Emission Strength"].default_value = 3
def flat(name, col, objs):
    m = D.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = .9
    for o in objs: o.data.materials.clear(); o.data.materials.append(m)
S.render.engine = 'BLENDER_EEVEE'; S.eevee.taa_render_samples = 32; S.view_settings.view_transform = 'AgX'
S.world = D.worlds.new("w"); S.world.use_nodes = True; bg = S.world.node_tree.nodes["Background"].inputs; bg[0].default_value = (.62, .68, .76, 1); bg[1].default_value = .9
for e, r in ((3.2, (40, 12, 35)), (1.2, (55, 0, 200))):
    l = D.lights.new("sun", 'SUN'); l.energy = e; l.angle = .1; lo_ = D.objects.new("sun", l); lo_.rotation_euler = [radians(a) for a in r]; S.collection.objects.link(lo_)
bpy.ops.mesh.primitive_plane_add(size=200); floor = bpy.context.object
bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=.2, depth=1.5, location=(X/2+.8, 0, .75)); body = bpy.context.object
bpy.ops.mesh.primitive_uv_sphere_add(radius=.15, location=(X/2+.8, 0, 1.65)); head = bpy.context.object      # person: 1.8 m to the top of the head
flat("floor", (.22, .23, .24), [floor]); flat("person", (.5, .5, .5), [body, head])
cam = D.objects.new("cam", D.cameras.new("cam")); S.collection.objects.link(cam); S.camera = cam; cam.data.sensor_fit = 'AUTO'
S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 88
tall = Z > 1.3*max(X, Y); S.render.resolution_x, S.render.resolution_y = (900, 1600) if tall else (1600, 900)
D_ = 1.2*max(X, Y) if max(X, Y) > 15 else 13.5; az = Vector((-.75, -1, 0)).normalized()                      # hero: a person's eye (1.7 m) on the street 13.5 m away, three-quarter from the front
cam.location = Vector((mid.x, mid.y, 1.7))+az*D_; near = D_-max(X, Y)/2
up, down = atan((Z-1.7)/near), atan(1.7/near)                         # the top of the tallest variant to the ground below its nearest edge
pitch, fov = (up-down)/2, 1.12*(up+down); look = -az*cos(pitch)+Vector((0, 0, sin(pitch)))
cam.data.lens = (36 if tall else 36*900/1600)/2/tan(fov/2)             # sensor 36 mm along the long side of the picture
cam.rotation_euler = look.to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = os.path.join(OUT, TAG+"_hero.jpg"); bpy.ops.render.render(write_still=True)
for o in (floor, body, head): o.hide_render = True
r = max(Y, X)/Z; tw = 300; th = int(tw/min(max(r, .4), 2.5)); S.render.resolution_x, S.render.resolution_y = tw, th; S.render.image_settings.file_format = 'PNG'
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 1.1*max(max(X, Y)*max(1, th/tw), Z*max(1, tw/th))   # the scale is the long side of the picture
for n, v in (("front", (0, -1, 0)), ("side", (1, 0, 0)), ("back", (0, 1, 0)), ("top", (0, -.001, 1))):   # top: tilted a hair so "up" is defined (front at the bottom)
    v = Vector(v).normalized(); cam.location = mid+v*(2*max(X, Y, Z)+5); cam.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
    cam.data.clip_end = 4*max(X, Y, Z)+20; S.render.filepath = os.path.join(OUT, "%s_%s.png" % (TAG, n)); bpy.ops.render.render(write_still=True)
print("PREVIEWS", OUT)
