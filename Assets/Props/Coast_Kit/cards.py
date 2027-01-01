# far pines: each pine rendered from two sides, one picture of 4 x 2 cells; sheets that turn to the player (A, B), like Forest_Far
import sys; sys.argv=['x']
from models import *
from PIL import Image
at = Image.new('RGBA', (1024, 512)); info = {}
for i, p in enumerate(PINES):
    setup(); os_ = make(p); P = [o.matrix_world @ v.co for o in os_ for v in o.data.vertices]; hz = max(v.z for v in P); W = max(max(abs(v.x), abs(v.y)) for v in P); W = max(W, hz * .5); info[p] = (W, hz)
    w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.9, .95, 1, 1); S = bpy.context.scene; S.world = w
    s = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); s.data.energy = 1.6; s.rotation_euler = (.35, 0, .3); bpy.context.collection.objects.link(s); c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); c.data.type = 'ORTHO'; bpy.context.collection.objects.link(c); S.camera = c
    S.render.engine = 'CYCLES'; S.cycles.samples = 48; S.cycles.transparent_max_bounces = 40; S.render.film_transparent = True; S.view_settings.view_transform = 'Standard'; S.render.resolution_x = 512; S.render.resolution_y = int(512 * hz / (2 * W)); c.data.ortho_scale = max(2 * W, hz) if S.render.resolution_y > 512 else 2 * W
    for k, a in enumerate((0, 2.2)):
        c.location = (60 * math.sin(a), -60 * math.cos(a), hz / 2); c.rotation_euler = (math.pi / 2, 0, a); S.render.filepath = '/tmp/c.png'; bpy.ops.render.render(write_still=True); im = Image.open('/tmp/c.png').convert('RGBA').resize((244, 244), Image.LANCZOS); at.paste(im, (i * 256 + 6, k * 256 + 6))
A = np.array(at).astype(float); from scipy.ndimage import gaussian_filter as G; al = A[..., 3] / 255
for sg in (3, 9, 30):
    f = np.stack([G(A[..., q] * al, sg) / np.maximum(G(al, sg), 1e-3) for q in range(3)], -1); hole = al < .25; A[..., :3] = np.where((hole & (G(al, sg) > .02))[..., None] & (A[..., :3].sum(-1, keepdims=True) < 12), f, A[..., :3])
A[..., 3] = np.clip((al - .25) * 2.2, 0, 1) * 255; Image.fromarray(A.astype('uint8')).save(T + 'Coast_Pine_Far.png')
for i, p in enumerate(PINES):
    W, H = info[p]
    for k, L in enumerate('AB'):
        setup(); u0, u1 = (i * 256 + 6) / 1024, (i * 256 + 250) / 1024; v1 = 1 - (k * 256 + 6) / 512; v0 = 1 - (k * 256 + 250) / 512; V, N, U = [], [], []
        for s in (-1, -.4, .4, 1):
            for h in (0, 1): V.append((s * W, .12 * W * (s * s - .5), h * H)); a = math.radians(32 * s); N.append(tuple(Vector((math.sin(a), -math.cos(a), .12)).normalized())); U.append((u0 + (s + 1) / 2 * (u1 - u0), v0 + h * (v1 - v0)))
        F = [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(3)]; o = obj('Card', V, F, [U[j] for f in F for j in f], N, True); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.fbx(filepath=OUT + p + '_Far_' + L + '.fbx', use_selection=True, object_types={'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, axis_forward='-Z', axis_up='Y', mesh_smooth_type='OFF', bake_anim=False, add_leaf_bones=False)
print('OUT', info)
