# Far trees that turn towards the camera (1 Jan 2027). Each tree is ONE slightly bent sheet instead of three crossed ones: crossed sheets each had their own flat light, so in
# the evening sun one half of a tree was white and the other dark. Normals look at the viewer, a little outwards at the sides. Front = Blender -Y = Roblox -Z. Foot at 0.
# Also Forest_Far_D.png: the zelkova's crown was cut off flat at the top of its square. Run: python3 make_facing.py
import bpy, math, glob, os
import numpy as np
from PIL import Image, ImageFilter
E = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Export') + '/'
def sheet(name, letter, W, H, u0, u1, v0, v1):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    xs = [-1, -.4, .4, 1]; V = []; N = []; T = []
    for s in xs:
        for h in (0, 1):
            V.append((s * W, .12 * W * (s * s - .5), h * H)); a = math.radians(32 * s)
            n = np.array([math.sin(a), -math.cos(a), .12]); N.append(tuple(n / np.linalg.norm(n))); T.append((u0 + (s + 1) / 2 * (u1 - u0), v0 + h * (v1 - v0)))
    F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(3)]
    m = bpy.data.meshes.new('Card'); m.from_pydata(V, [], F); m.update()
    uv = m.uv_layers.new(name='UVMap')
    for l in m.loops: uv.data[l.index].uv = T[l.vertex_index]
    for p in m.polygons: p.use_smooth = True
    m.normals_split_custom_set_from_vertices(N)
    assert all(p.normal.y < 0 for p in m.polygons)
    o = bpy.data.objects.new('Card', m); bpy.context.collection.objects.link(o); m.materials.append(bpy.data.materials.new('Forest_Far'))
    o.select_set(True); bpy.context.view_layer.objects.active = o
    out = E + name.replace('Far_', 'Facing_') + '_' + letter + '.fbx'
    bpy.ops.export_scene.fbx(filepath=out, use_selection=True, object_types={'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, axis_forward='-Z', axis_up='Y', mesh_smooth_type='OFF', bake_anim=False, add_leaf_bones=False)
    print('OUT', name, round(2 * W / .28, 1), round(H / .28, 1))
for f in sorted(glob.glob(E + 'Far_*_V?.fbx')):
    name = os.path.basename(f)[:-4]
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f)
    o = [x for x in bpy.data.objects if x.type == 'MESH'][0]
    P = [o.matrix_world @ v.co for v in o.data.vertices]
    W, H = max(p.x for p in P), max(p.z for p in P)
    R = {'Far_Cedar_V1': (.006, .506, .506, .006), 'Far_Cedar_V2': (.256, .506), 'Far_Pine_V1': (.506, .506, .756, .006), 'Far_Pine_V2': (.756, .506), 'Far_Zelkova_V1': (.006, .006), 'Far_Maple_V1': (.256, .006)}[name]
    # two of each, so that a forest does not repeat: A, and B = the second picture, or the first one mirrored
    for letter in 'AB':
        q = R[2:] if letter == 'B' and len(R) == 4 else R[:2]
        u0, v0 = q; u1, v1 = u0 + .238, v0 + .488
        if letter == 'B' and len(R) == 2: u0, u1 = u1, u0
        sheet(name, letter, W, H, u0, u1, v0, v1)
im = np.array(Image.open(E + 'Forest_Far_C.png').convert('RGBA')).astype(float)
# zelkova: u 0..0.25, lower half of the picture, top at v = 0.494
h, w = im.shape[:2]; top, bot = int(h * (1 - .497)), int(h * (1 - .36)); rng = np.random.default_rng(4)
n = Image.fromarray((rng.random((h // 8, w // 32)) * 255).astype('uint8')).resize((w // 4, h), 3); n = np.array(n) / 255.
for x in range(w // 4):
    t = (x / (w / 4) - .5) * 2
    lim = top + 8 + (1 - math.sqrt(max(0, 1 - min(1, abs(t)) ** 2.2))) * (bot - top)
    for y in range(top - 6, bot + 60):
        if y < lim + (n[y, x] - .5) * 46: im[y, x, 3] = 0
Image.fromarray(im.astype('uint8')).save(E + 'Forest_Far_D.png')
