import sys; A = sys.argv[1:]; sys.argv = ['x']
from models import *
import json
from scipy.ndimage import map_coordinates, zoom, gaussian_filter
SC = .28; H = np.load('H.npy'); rock = np.load('rock.npy'); sd = np.load('sd.npy'); wd = np.load('wd.npy'); X0, Z0, S = -4752, 3976, 4; J = json.load(open('items.json'))
VIEWS = {'torii': ((-2520, 9.5, 4425), (-2850, 15, 4548), 32, (303, 17)), 'bay': ((-2120, 46, 4330), (-2900, -6, 4500), 30, (296, 21)), 'beach': ((-3330, 8.5, 4262), (-4200, 9, 4330), 30, (318, 17))}
name = A[0]; quick = len(A) > 1; (cx, cy, cz), (tx, ty, tz), lens, (az, el) = VIEWS[name]; setup(); B = lambda x, y, z: ((x - cx) * SC, -(z - cz) * SC, y * SC)
sc = bpy.context.scene
def g(a, x, z, o=1): return map_coordinates(a, [(np.asarray(z) - Z0) / S - .5, (np.asarray(x) - X0) / S - .5], order=o, mode='nearest')
# ground: finer grid with small noise
def grid(x0, x1, z0, z1, st, f, cols, nm, m):
    xs, zs = np.arange(x0, x1, st), np.arange(z0, z1, st); X, Z = np.meshgrid(xs, zs); Y = f(X, Z); a, b = X.shape; V = np.stack([(X - cx) * SC, -(Z - cz) * SC, Y * SC], -1).reshape(-1, 3); i = np.arange(a * b).reshape(a, b); F = np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:], i[:-1, :-1]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(nm); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4)); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update()
    for k, v in cols(X, Z, Y).items(): at = me.attributes.new(k, 'FLOAT', 'POINT'); at.data.foreach_set('value', v.ravel().astype('f4'))
    o = bpy.data.objects.new(nm, me); bpy.context.collection.objects.link(o); me.materials.append(m); return o
fx, fz = tx - cx, tz - cz; L = math.hypot(fx, fz); x0, x1 = max(-4748, min(cx, cx + fx * 2.4) - 260), min(-960, max(cx, cx + fx * 2.4) + 260)
def nodes(nm):
    m = bpy.data.materials.new(nm); m.use_nodes = True; n = m.node_tree; return m, n, n.nodes['Principled BSDF'], (lambda t, **k: (lambda q: ([setattr(q, a, v) for a, v in k.items()], q)[1])(n.nodes.new(t))), n.links.new
def attr(N, L_, k): q = N('ShaderNodeAttribute', attribute_name=k); return q.outputs['Fac']
def tex(N, K, f, scale, nc=False):
    c = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3; t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(T + f + '.png', check_existing=True); t.projection = 'BOX' if 'Rock' in f else 'FLAT'; t.projection_blend = .3
    if nc: t.image.colorspace_settings.name = 'Non-Color'
    K(c.outputs['Object'], mp.inputs[0]); K(mp.outputs[0], t.inputs[0]); return t.outputs[0]
def mix(N, K, a, b, f):
    q = N('ShaderNodeMix', data_type='RGBA'); 
    for s, i in ((a, 6), (b, 7)):
        if isinstance(s, tuple): q.inputs[i].default_value = s + (1,)
        else: K(s, q.inputs[i])
    K(f, q.inputs[0]); return q.outputs[2]
m, n, b, N, K = nodes('Ground'); col = mix(N, K, mix(N, K, tex(N, K, 'Coast_Sand', .3), (.74, .60, .41), attr(N, K, 'plain')), tex(N, K, 'Coast_Rock', .12), attr(N, K, 'rock')); col = mix(N, K, col, (.115, .135, .045), attr(N, K, 'grass')); mu = N('ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mu.inputs[7].default_value = (.47, .42, .37, 1); K(col, mu.inputs[6]); K(attr(N, K, 'wet'), mu.inputs[0]); K(mu.outputs[2], b.inputs['Base Color']); r = N('ShaderNodeMapRange'); K(attr(N, K, 'wet'), r.inputs[0]); r.inputs[3].default_value = .85; r.inputs[4].default_value = .16; K(r.outputs[0], b.inputs['Roughness']); nm = N('ShaderNodeNormalMap'); nm.inputs[0].default_value = .16; K(tex(N, K, 'Coast_Sand_Normal', .3, True), nm.inputs[1]); K(nm.outputs[0], b.inputs['Normal'])
fine = np.random.default_rng(1).normal(size=(400, 900)); ns = lambda X, Z, s, o=3: map_coordinates(fine, [(Z / s) % 399, (X / s) % 899], order=o, mode='wrap')
def gy(X, Z): r = g(rock, X, Z); return g(H, X, Z, 1) + r * (1.6 * ns(X, Z, 9) + .8 * ns(X, Z, 4)) + (1 - r) * .12 * ns(X, Z, 14)
def gc(X, Z, Y):
    r = np.clip(g(rock, X, Z) * 1.3 - .1, 0, 1); gx, gz = np.gradient(Y); st = np.hypot(gx, gz) / 2; lim = 2.7 + .8 * ns(X, Z, 45) + .3 * ns(X, Z, 12); wet = np.clip((lim - Y) / .7, 0, 1) * (1 - r * .3); gr = np.where(r > .5, np.clip((Y - 12) / 6, 0, 1) * np.clip(1.15 - st * 1.5, 0, 1), np.clip((g(sd, X, Z) - 150 + 22 * ns(X, Z, 20)) / 30, 0, 1)) * np.clip(.75 + .5 * ns(X, Z, 9), 0, 1); return {'plain': .62 + 0 * X, 'rock': r, 'wet': wet, 'grass': gr}
grid(x0, x1, 3980, 4746, 2.0 if not quick else 4, gy, gc, 'Ground', m)
# sea: Ocean modifier (FFT spectrum) for the swell, depth decides colour and how clear it is
bpy.ops.mesh.primitive_plane_add(size=1); oc = bpy.context.object; om = oc.modifiers.new('o', 'OCEAN'); om.geometry_mode = 'GENERATE'; om.repeat_x = om.repeat_y = 1; om.resolution = om.viewport_resolution = 13; om.spatial_size = 70; om.wave_scale = .5; om.choppiness = .9; om.wind_velocity = 7; om.wave_alignment = .55; om.wave_direction = math.radians(70); om.time = 3; om.random_seed = 5
dg = bpy.context.evaluated_depsgraph_get(); ev = oc.evaluated_get(dg).to_mesh(); nn = int(round(len(ev.vertices) ** .5)); co = np.empty(len(ev.vertices) * 3); ev.vertices.foreach_get('co', co); co = co.reshape(nn, nn, 3); W = co[:-1, :-1, 2] - co[..., 2].mean(); print('OUT ocean', nn, W.std()); bpy.data.objects.remove(oc)
def sy(X, Z):
    k = (X * SC / 70 * (nn - 1)) % (nn - 1), (Z * SC / 70 * (nn - 1)) % (nn - 1); w = map_coordinates(W, [k[1], k[0]], order=1, mode='grid-wrap'); dp = -g(H, X, Z); dp = np.where(Z > 4740, 30, dp); return (w * np.clip(dp / 10, .12, 1)) / SC * .9
def swell(X, Z): dp = np.where(Z > 4740, 30, -g(H, X, Z)); s = np.where(Z > 4740, 400, -g(sd, X, Z)) + 9 * ns(X, Z, 120); return sum(h * np.exp(-((s - c) / w) ** 2) for c, h, w in ((46, 1.7, 7), (112, 1.3, 11), (190, .9, 15))) * (dp > .3)
def wc(X, Z, Y): dp = np.where(Z > 4740, 34, np.maximum(-g(H, X, Z), 0)); return {'deep': np.clip((dp - 2) / 24, 0, 1) ** .7, 'clear': np.clip(1 - dp / 7.5, 0, 1)}
m, n, b, N, K = nodes('Sea'); c1 = mix(N, K, (.055, .47, .43), (.004, .075, .13), attr(N, K, 'deep')); K(c1, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .045; b.inputs['IOR'].default_value = 1.33; bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = .22; nt = N('ShaderNodeTexNoise'); nt.inputs['Scale'].default_value = 1.1; nt.inputs['Detail'].default_value = 7; tc = N('ShaderNodeTexCoord'); K(tc.outputs['Object'], nt.inputs['Vector']); K(nt.outputs[0], bp.inputs['Height']); K(bp.outputs[0], b.inputs['Normal'])
tr = N('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.72, .97, .93, 1); ms = N('ShaderNodeMixShader'); cl = N('ShaderNodeMath', operation='MULTIPLY'); cl.inputs[1].default_value = .8; K(attr(N, K, 'clear'), cl.inputs[0]); K(cl.outputs[0], ms.inputs[0]); K(b.outputs[0], ms.inputs[1]); K(tr.outputs[0], ms.inputs[2]); K(ms.outputs[0], n.nodes['Material Output'].inputs[0])
grid(x0, x1, 4150, 5350, 2.0 if not quick else 5, lambda X, Z: sy(X, Z) + swell(X, Z), wc, 'Sea', m); far = grid(x0 - 9000, x1 + 9000, 5340, 22000, 90, lambda X, Z: sy(X, Z) * 0 - .1, wc, 'SeaFar', m); grid(x0 - 9000, x0 + 2, 4150, 5400, 40, lambda X, Z: 0 * X - .1, wc, 'SeaW', m) if x0 < -4700 else None
# foam sheets along the shore, as the Roblox script lays them
def sheet(pic, s0, s1, lift, op, ph, tile=46):
    P = [s for s in J['shore'] if x0 < s[0] < x1]; M = bpy.data.materials.new(pic + str(s0)); M.use_nodes = True; nt = M.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(T + pic + '.png', check_existing=True); q = nt.nodes.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; q.inputs[1].default_value = op; nt.links.new(t.outputs[0], b.inputs['Base Color']); nt.links.new(t.outputs[1], q.inputs[0]); nt.links.new(q.outputs[0], b.inputs['Alpha']); b.inputs['Roughness'].default_value = .6
    V, F, U = [], [], []
    for i, s in enumerate(P):
        w = 5 * math.sin(s[0] / 61 + ph) + 3 * math.sin(s[0] / 23 + ph * 2); 
        for j in range(7): k = s0 + w + (s1 - s0) * j / 6; X, Z = s[0] + s[2] * k, s[1] + s[3] * k; A1 = np.array([X]), np.array([Z]); y = max(float(g(H, *A1)[0]), float(sy(np.array([X]), np.array([Z]))[0] + swell(np.array([X]), np.array([Z]))[0]) if k > 0 else -9); V.append(B(X, y + lift, Z)); U.append((i * 20 / tile + ph, j / 6))
    for i in range(len(P) - 1):
        if math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]) > 30: continue
        for j in range(6): a = i * 7 + j; F.append((a, a + 1, a + 8, a + 7))
    obj(pic, V, F, [U[i] for f in F for i in f], None, True).data.materials.append(M)
sheet('Foam_Swash', -13, 26, .22, .95, .3); sheet('Foam_Old', 14, 54, .25, .55, 1.7, 70); sheet('Foam_Crest', 34, 54, .35, .9, 2.2, 60); sheet('Foam_Crest', 102, 122, .3, .4, 4.1, 80); sheet('Coast_Caustic', 6, 60, .12, .16, 0, 50)
# things
cache = {}
def put(nm, x, y, z, turn, s, far_):
    key = nm + ('_LOD' if far_ and 'Pine' in nm else '')
    if key not in cache:
        cache[key] = [(o.data) for o in make(key)]
        for o in list(bpy.context.collection.objects):
            if o.data in cache[key]: bpy.data.objects.remove(o)
    for d in cache[key]: o = bpy.data.objects.new(nm, d); o.location = B(x, y, z); o.rotation_euler = (0, 0, math.radians(turn) + math.pi); o.scale = (s, s, s); bpy.context.collection.objects.link(o)
cnt = 0; fl = math.atan2(fz, fx)
for nm, x, y, z, turn, s, _ in J['items']:
    dx, dz = x - cx, z - cz; dd = math.hypot(dx, dz); off = abs((math.atan2(dz, dx) - fl + math.pi) % (2 * math.pi) - math.pi)
    if nm == 'Torii' or not x0 - 50 < x < x1 + 50 or (off > .75 and dd > 90) or (nm == 'Beach_Grass' and dd > 420): continue
    put(nm, x, y, z, turn, s, dd > 500); cnt += 1
t = [i for i in J['items'] if i[0] == 'Torii'][0]; put('Coast_Torii', t[1], t[2] - .3, t[3], t[4], 1.15, False)
nt_ = mats['Needles'].node_tree; b_ = nt_.nodes['Principled BSDF']; l_ = b_.inputs['Base Color'].links[0]; h_ = nt_.nodes.new('ShaderNodeHueSaturation'); h_.inputs['Value'].default_value = 1.75; h_.inputs['Saturation'].default_value = .9; f_ = l_.from_socket; nt_.links.new(f_, h_.inputs['Color']); nt_.links.new(h_.outputs[0], b_.inputs['Base Color'])
# sky, sun, haze
w = bpy.data.worlds.new('w'); w.use_nodes = True; sc.world = w; nt = w.node_tree; sk = nt.nodes.new('ShaderNodeTexSky')
try: sk.sky_type = 'MULTIPLE_SCATTERING'
except Exception: pass
sk.sun_elevation = math.radians(el); sk.sun_rotation = math.radians(az); sk.sun_disc = False; sk.air_density = 1.1
try: sk.aerosol_density = .55
except Exception: pass
bg = nt.nodes['Background']; bg.inputs[1].default_value = .068; tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.4, 2.6, 9); no = nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 1.5; no.inputs['Detail'].default_value = 9; no.inputs['Distortion'].default_value = .9; rp = nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position = .50; rp.color_ramp.elements[1].position = .78; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (13, 10.5, 8.2, 1); l = nt.links.new; l(tc.outputs['Generated'], mp.inputs[0]); l(mp.outputs[0], no.inputs['Vector']); l(no.outputs[0], rp.inputs[0]); ml = nt.nodes.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = .6; l(rp.outputs[0], ml.inputs[0]); l(ml.outputs[0], mx.inputs[0]); l(sk.outputs[0], mx.inputs[6]); l(mx.outputs[2], bg.inputs[0])
s = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.data.energy = 4.6; s.data.angle = .012; s.data.color = (1, .76, .50); dv = Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)), math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el)))); s.rotation_euler = dv.to_track_quat('Z', 'Y').to_euler(); bpy.context.collection.objects.link(s)
c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); c.data.lens = lens; c.data.clip_end = 20000; c.location = B(cx, cy, cz); c.rotation_euler = (Vector(B(tx, ty, tz)) - Vector(c.location)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(c); sc.camera = c
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24 if quick else 90; sc.cycles.transparent_max_bounces = 40; sc.cycles.max_bounces = 5; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .04 if quick else .018
try: sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception as e: sc.cycles.use_denoising = False
sc.render.resolution_x, sc.render.resolution_y = (900, 420) if quick else (1680, 784); sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .42
vl = bpy.context.view_layer; vl.use_pass_z = True; sc.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER' if False else 'PNG'; sc.render.filepath = f'/home/claude/coast/{name}.png'; print('OUT things', cnt); bpy.ops.render.render(write_still=True)
