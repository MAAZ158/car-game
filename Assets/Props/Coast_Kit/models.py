# Coast models: cliff faces, sea stacks, boulders, slab, black pines (near, light), driftwood, wave ridge, gull, grass. Metres, foot at 0, front -Y.
import bpy, bmesh, math, random, sys, os
import numpy as np
from mathutils import Vector, noise, Matrix
T = '/home/claude/coast/tex/'; OUT = '/home/claude/coast/fbx/'
mats = {}
def mat(name, col=None, nrm=None, rough=.75, rmap=None, alpha=False):
    if name in mats: return mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; b = n.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough
    if col:
        t = n.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(T + col + '.png'); n.links.new(t.outputs[0], b.inputs['Base Color'])
        if alpha: n.links.new(t.outputs[1], b.inputs['Alpha'])
    if nrm:
        t = n.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(T + nrm + '.png'); t.image.colorspace_settings.name = 'Non-Color'; q = n.nodes.new('ShaderNodeNormalMap'); q.inputs[0].default_value = .8; n.links.new(t.outputs[0], q.inputs[1]); n.links.new(q.outputs[0], b.inputs['Normal'])
    mats[name] = m; return m
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True); mats.clear()
    mat('Rock', 'Coast_Rock', 'Coast_Rock_Normal', .8); mat('RockWet', 'Coast_Rock_Wet', 'Coast_Rock_Normal', .35); mat('Red', 'Coast_Red', None, .55); mat('Dark', 'Coast_Dark', None, .6); mat('Bark', 'Coast_Bark', 'Coast_Bark_Normal', .85); mat('Needles', 'Coast_Needles', None, .7, alpha=True); mat('Grass', 'Beach_Grass', None, .7, alpha=True)
def obj(name, V, F, UV, N=None, smooth=True, m=None):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); uv = me.uv_layers.new(name='UVMap'); k = 0
    for p in me.polygons:
        p.use_smooth = smooth
        for l in p.loop_indices: uv.data[l].uv = UV[k]; k += 1
    if N is not None: me.normals_split_custom_set_from_vertices(N)
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if m: me.materials.append(mats[m])
    return o
# --- rock: a block, subdivided, pushed by noise, cut by joints, bedded in layers
def rock(name, sx, sy, sz, seed, sub, wet, taper=.25, lean=(0, 0), amp=.16, step=2.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=sub, use_grid_fill=True); rs = Vector((seed * 7.3, seed * 3.1, seed * 11.7)); S = Vector((sx / 2, sy / 2, sz)); r = random.Random(seed); cuts = [(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .25))).normalized(), r.uniform(.72, .98)) for _ in range(9)]
    for v in bm.verts:
        p = v.co.normalized().lerp(v.co, .55)
        for n, d in cuts:
            e = p.dot(n) - d
            if e > 0: p -= n * e
        h = (p.z + 1) / 2; t = 1 - taper * h ** 1.3; q = Vector((p.x * S.x * t + lean[0] * h * h, p.y * S.y * t + lean[1] * h * h, (h * 1.18 - .18) * S.z)); m = max(sx, sy, sz)
        big = noise.fractal(q / (m * .34) + rs, 1, 2, 4); q.z += 0; fine = noise.fractal(q / (m * .09) + rs, 1, 2, 3); lay = ((q.z / step + big) % 1); ledge = (.5 - abs(lay - .5)) * 2
        out = Vector((p.x, p.y, p.z * .35)).normalized(); col = noise.cell_vector(Vector((math.atan2(p.y, p.x) * 2.6 + seed, math.floor(q.z / step + big) * .37, seed))); li = math.floor(q.z / step + big * .6); hard = noise.cell(Vector((li + .5, seed * 1.7, .5)))
        q += out * (big * amp * m * .55 + fine * m * .02 + (hard - .5) * .42 * step + (col.x - .5) * .5 * step); v.co = q
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.normal_update(); me = bpy.data.meshes.new(name); parts = {'Body': [], 'Foot': []}
    for f in bm.faces: parts['Foot' if wet and f.calc_center_median().z < wet + .5 * noise.noise(f.calc_center_median() * .6 + rs) else 'Body'].append(f)
    res = []; nv = {v: v.normal.copy() for v in bm.verts}
    for k, fs in parts.items():
        if not fs: continue
        idx = {}; V = []; N = []; F = []; UV = []
        for f in fs:
            a = []; n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
            for v in f.verts:
                a.append(len(V)); V.append(tuple(v.co)); N.append(tuple((nv[v] * .45 + n * .55).normalized())); c = v.co / 8.5; UV.append({0: (c.y, c.z), 1: (c.x, c.z), 2: (c.x, c.y)}[ax])
            F.append(a)
        res.append(obj(k, V, F, UV, N, True, 'RockWet' if k == 'Foot' else 'Rock'))
    return res
def tube(P, R, sides, V, F, UV, N, vs=.5):
    base = len(V); L = 0; up = Vector((1, 0, 0))
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); a = d.cross(up).normalized() if abs(d.dot(up)) < .95 else d.cross(Vector((0, 1, 0))).normalized(); b = d.cross(a)
        if i: L += (p - P[i - 1]).length
        for k in range(sides + 1): t = 2 * math.pi * k / sides; n = a * math.cos(t) + b * math.sin(t); V.append(tuple(p + n * R[i])); N.append(tuple(n)); UV.append((k / sides * max(1, round(R[0] * 3.2)), L * vs))
    for i in range(len(P) - 1):
        for k in range(sides): q = base + i * (sides + 1) + k; F.append((q, q + 1, q + sides + 2, q + sides + 1))
def pine(seed, high, lean, lod):
    r = random.Random(seed); nr = np.random.default_rng(seed); n = 13; P = []; x = Vector((0, 0, -.5)); d = Vector((lean * .35, 0, 1)); side = 1; seg = high / n
    for i in range(n + 1):
        P.append(x.copy()); k = i / n; d += Vector((lean * .22 * (1 - k) + side * r.uniform(.12, .5) * (.3 + k), r.gauss(0, .16), .1)); d.z = max(d.z, .42); d.normalize(); x = x + d * seg
        if i % 3 == 2: side = -side
    R = [high * .036 * (1 - .78 * (i / n)) * (1.45 if i == 0 else 1) for i in range(n + 1)]; V, F, UV, N = [], [], [], []; tube(P, R, 5 if lod else 9, V, F, UV, N); pads = []
    levels = [i for i in range(5, n + 1)]; turn = r.uniform(0, 6.28)
    for c, i in enumerate(levels):
        k = (i - 5) / (n - 5)
        for b in range(2 if k < .7 else 1):
            turn += 2.4 + r.uniform(-.4, .4); L = high * (.36 * (1 - k) + .09) * r.uniform(.75, 1.15); a = Vector((math.cos(turn) + lean * .8, math.sin(turn), .12)).normalized(); q0 = P[i]; m1 = q0 + a * L * .45 + Vector((0, 0, L * .02)); m2 = q0 + a * L * .8 + Vector((0, 0, L * .13)); e = q0 + a * L + Vector((0, 0, L * .2))
            if not lod or k < .6: tube([q0, m1, m2, e], [R[i] * .5, R[i] * .36, R[i] * .22, R[i] * .1], 3 if lod else 5, V, F, UV, N)
            w = high * (.155 * (1 - k) + .085) * r.uniform(.85, 1.15); pads.append((e - a * w * .35, w, w * .36)); 
            if k < .55: pads.append((m1 + Vector((r.gauss(0, 1), r.gauss(0, 1), 1.2)) * w * .25, w * .6, w * .24))
    pads.append((P[-1] + Vector((0, 0, high * .012)), high * .1, high * .05))
    K = {'Trunk': (V, F, UV, N)}; V2, F2, U2, N2 = [], [], [], []
    for c, w, h in pads:
        cnt = int((7 if lod else 24) * (w / (high * .15)) ** 1.1) + 3; s0 = (1.25 if lod else .78) * w ** .5 * (high * .15) ** .5
        for j in range(cnt):
            g = (j + .5) / cnt; rad = w * math.sqrt(g) * .92; t = j * 2.399 + seed; o = Vector((math.cos(t) * rad, math.sin(t) * rad * .9, 0)); z = h * (math.sqrt(max(0, 1 - g * .95)) - .35) + r.gauss(0, h * .12); pos = c + o + Vector((0, 0, z)); out = Vector((o.x, o.y, w * .55)).normalized(); tilt = Vector((out.x * .95, out.y * .95, .75 + r.gauss(0, .2))).normalized(); s = s0 * r.uniform(.85, 1.2); yaw = Matrix.Rotation(r.uniform(-.6, .6), 3, tilt); face = yaw @ (out.cross(tilt).normalized() if out.cross(tilt).length > .05 else Vector((1, 0, 0)).cross(tilt).normalized()); cell = r.randrange(4); u, v = (cell % 2) * .5, .5 * (cell // 2); b0 = len(V2); bot = pos - tilt * s * .32
            for a, b in ((-.5, 0), (.5, 0), (.5, 1), (-.5, 1)): p = bot + face * a * s + tilt * b * s; V2.append(tuple(p)); nn = ((p - c) * Vector((1, 1, 1.6)) + Vector((0, 0, w * .9))).normalized() if False else (Vector(((p.x - c.x), (p.y - c.y), (p.z - c.z) * 1.6 + w * .9))).normalized(); N2.append(tuple(nn)); U2.append((u + (a + .5) * .5, 1 - (v + .5) + b * .5))
            F2.append((b0, b0 + 1, b0 + 2, b0 + 3))
    lo = lambda U, F: [U[i] for f in F for i in f]
    return [obj('Trunk', V, F, lo(UV, F), N, True, 'Bark'), obj('Needles', V2, F2, lo(U2, F2), N2, True, 'Needles')]
PINES = {'Coast_Pine_V1': (3, 10.5, .75), 'Coast_Pine_V2': (11, 12.5, -.35), 'Coast_Pine_V3': (23, 8.2, 1.25)}
ROCKS = {'Coast_Cliff_V1': (17, 7.5, 12.5, 3, 11, 2.0, .18, (0, 1.2), .13, 2.4), 'Coast_Cliff_V2': (12, 8, 15.5, 8, 11, 2.0, .3, (.8, 1), .13, 2.0), 'Coast_Stack_V1': (7, 6.4, 13.5, 14, 9, 2.2, .5, (.5, .3), .13, 1.8), 'Coast_Stack_V2': (10.5, 7.5, 7.5, 21, 9, 1.9, .42, (-.6, 0), .14, 1.7), 'Coast_Boulder_V1': (4.2, 3.5, 2.7, 31, 5, .8, .3, (0, 0), .14, 1.3), 'Coast_Boulder_V2': (2.4, 2.1, 1.5, 44, 4, .5, .3, (0, 0), .15, 1.0), 'Coast_Slab_V1': (10.5, 7, 1.7, 52, 7, 1.1, .2, (0, 0), .09, .8)}
def make(name):
    if name in ROCKS: return rock(name, *ROCKS[name])
    for k, v in PINES.items():
        if name.startswith(k): return pine(*v, name.endswith('_LOD'))
    if name.startswith('Wave_Sheet'):  # flat 1 x 1, thin; picture half A or B; bottom of the picture = towards the beach (-Y)
        o = .5 * (name[-1] == 'B'); V = [(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0)]; return [obj('Sheet', V, [(0, 1, 2, 3)], [(o + .5, 0), (o, 0), (o, 1), (o + .5, 1)], [(0, 0, 1)] * 4)]
    if name.startswith('Wave_Ridge'):  # a swell 1 x 1 x 1 to be scaled: gentle back, steep front (-Y = towards the beach)
        V, F, U, N = [], [], [], []; prof = [(-.5, 0), (-.36, .16), (-.24, .55), (-.15, .92), (-.05, 1), (.08, .84), (.22, .5), (.36, .18), (.5, 0)]
        for i in range(2):
            for j, (y, z) in enumerate(prof): V.append((i - .5, y, z)); a = prof[max(j - 1, 0)]; b = prof[min(j + 1, 8)]; t = Vector((0, b[0] - a[0], b[1] - a[1])).normalized(); N.append((0, -t.z, t.y)); U.append((.5 * (name[-1] == 'B') + .5 * (1 - i), j / 8))
        for j in range(8): F.append((j, 9 + j, 10 + j, 1 + j))
        return [obj('Wave', V, F, [U[i] for f in F for i in f], N, True)]
    if name == 'Coast_Torii':  # plain two-post sea gate, weathered; posts lean in, lintel curves up at the ends
        res = []
        def box(nm, a, b, w, h, m, curve=0, seg=1, end=0):
            V, F, U, N = [], [], [], []; a, b = Vector(a), Vector(b); d = (b - a)
            for i in range(seg + 1):
                t = i / seg; c = a + d * t + Vector((0, 0, curve * (2 * t - 1) ** 2)); e = 1 + end * abs(2 * t - 1)
                for y, z in ((-w, -h), (w, -h), (w * 1.1, h), (-w * 1.1, h)): V.append(tuple(c + Vector((0, y / 2, z / 2 * e))))
            q = []
            for i in range(seg): k = i * 4; q += [(k + j, k + 4 + j, k + 4 + (j + 1) % 4, k + (j + 1) % 4) for j in range(4)]
            q += [(0, 1, 2, 3), (seg * 4 + 3, seg * 4 + 2, seg * 4 + 1, seg * 4)]
            W = []; G = []
            for f in q:
                n = (Vector(V[f[1]]) - Vector(V[f[0]])).cross(Vector(V[f[2]]) - Vector(V[f[0]])).normalized(); g = []
                for v in f: g.append(len(W)); W.append(V[v]); N.append(tuple(n)); p = Vector(V[v]); U.append((p.x / 2.2, (p.z if abs(n.z) < .7 else p.y) / 2.2))
                G.append(g)
            o = obj(nm, W, G, [U[i] for f in G for i in f], None, False, m); return o
        def post(x):
            V, F, U, N = [], [], [], []; P = [Vector((x * (1 - .012 * z), 0, z)) for z in (-1.6, .9, 3, 5, 6.35)]; tube(P, [.42, .41, .39, .37, .35], 12, V, F, U, N); return V, F, U, N
        V, F, U, N = [], [], [], []
        for x in (-2.45, 2.45): a = post(x); b = len(V); V += a[0]; N += a[3]; U += a[2]; F += [tuple(i + b for i in f) for f in a[1]]
        red = [obj('Red', V, F, [U[i] for f in F for i in f], N, True, 'Red'), box('Red', (-3.3, 0, 4.9), (3.3, 0, 4.9), .34, .56, 'Red'), box('Red', (-3.75, 0, 6.5), (3.75, 0, 6.5), .62, .5, 'Red', .26, 10), box('Red', (-.28, 0, 5.7), (.28, 0, 5.7), .3, 1.3, 'Red')]
        top = [box('Roof', (-4.25, 0, 6.95), (4.25, 0, 6.95), .86, .34, 'Dark', .36, 12)]
        V, F, U, N = [], [], [], []
        for x in (-2.45, 2.45): b = len(V); tube([Vector((x, 0, -1.6)), Vector((x, 0, .55)), Vector((x, 0, .62))], [.55, .53, .4], 12, V, F, U, N)
        top.append(obj('Roof', V, F, [U[i] for f in F for i in f], N, True, 'Dark'))
        for L, nm in ((red, 'Red'), (top, 'Dark')):
            bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); L[0].name = nm; res.append(L[0])
        return res
    if name.startswith('Driftwood'):
        s = int(name[-1]); r = random.Random(s * 9); V, F, U, N = [], [], [], []; P = [Vector((-2.3 + i * .66, .25 * math.sin(i * 1.1 + s), .2 + .05 * i * (s - 1))) for i in range(8)]; tube(P, [.3, .27, .25, .22, .2, .15, .1, .03], 7, V, F, U, N)
        for i in (2, 4, 5): a = Vector((.5, r.choice((-1, 1)) * .8, r.uniform(.2, .7))); tube([P[i], P[i] + a * .6, P[i] + a * 1.1 + Vector((.3, 0, .1))], [.13, .09, .02], 5, V, F, U, N)
        return [obj('Body', V, F, [U[i] for f in F for i in f], N, True, 'Bark')]
    if name == 'Gull':
        V, F, U, N = [], [], [], []; tube([Vector((0, .45, .02)), Vector((0, .28, .02)), Vector((0, 0, 0)), Vector((0, -.25, .02)), Vector((0, -.36, .05)), Vector((0, -.46, .03))], [.03, .07, .1, .075, .065, .01], 7, V, F, U, N); res = [obj('Body', V, F, [U[i] for f in F for i in f], N)]
        for s, nm in ((-1, 'WingL'), (1, 'WingR')):
            v = [(s * .05, -.12, .05), (s * .05, .14, .05), (s * .5, -.16, .12), (s * .5, .06, .12), (s * 1.0, .06, .05), (s * .98, .1, .05)]; f = [(0, 2, 3, 1), (2, 4, 5, 3)]; f = [q if s > 0 else q[::-1] for q in f]; res.append(obj(nm, v, f, [(0, 0)] * 8))
        return res
    if name == 'Beach_Grass':
        V, F, U, N = [], [], [], []; r = random.Random(4)
        for k in range(7): a = k * .9; c = Vector((r.gauss(0, .28), r.gauss(0, .28), -.06)); d = Vector((math.cos(a), math.sin(a), 0)); w, h = r.uniform(.5, .72), r.uniform(.8, 1.25); b = len(V); V += [tuple(c - d * w), tuple(c + d * w), tuple(c + d * w + Vector((0, 0, h))), tuple(c - d * w + Vector((0, 0, h)))]; N += [(0, 0, 1)] * 4; U += [(0, 0), (1, 0), (1, 1), (0, 1)]; F.append((b, b + 1, b + 2, b + 3))
        return [obj('Grass', V, F, [U[i] for f in F for i in f], N, True, 'Grass')]
NAMES = list(ROCKS) + [p + s for p in PINES for s in ('', '_LOD')] + ['Wave_Ridge_A', 'Wave_Ridge_B', 'Wave_Sheet_A', 'Wave_Sheet_B', 'Coast_Torii', 'Driftwood_V1', 'Driftwood_V2', 'Gull', 'Beach_Grass']
if __name__ == '__main__':
    for n in NAMES:
        setup(); os_ = make(n)
        for o in os_: o.select_set(True)
        bpy.context.view_layer.objects.active = os_[0]; bpy.ops.export_scene.fbx(filepath=OUT + n + '.fbx', use_selection=True, object_types={'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, axis_forward='-Z', axis_up='Y', mesh_smooth_type='OFF', bake_anim=False, add_leaf_bones=False)
        D = [max((o.matrix_world @ v.co)[i] for o in os_ for v in o.data.vertices) - min((o.matrix_world @ v.co)[i] for o in os_ for v in o.data.vertices) for i in range(3)]; print('OUT', n, {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in os_}, 'studs', [round(d / .28, 1) for d in D])
