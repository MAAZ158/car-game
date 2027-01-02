# Shells, pebbles, bits of weed in small groups; a flat sheet for the ruts. Metres, foot at 0.
import sys; sys.path.insert(0, '/home/claude/coast'); sys.argv = ['x']
from models import *
def uvf(k, u, v): return ((k % 4 + .06 + .88 * u) / 4, 1 - (k // 4 + .06 + .88 * (1 - v)) / 2)
def bits(seed):
    r = random.Random(seed); V, F, U, N = [], [], [], []
    def add(vs, fs, uv, ns): b = len(V); V.extend(vs); U.extend(uv); N.extend(ns); F.extend([tuple(i + b for i in f) for f in fs])
    for _ in range(15):  # pebbles
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); a, d = r.uniform(0, 6.28), abs(r.gauss(0, .62)); s = r.uniform(.018, .05) * r.choice((1, 1, 1.5)); q = Vector((math.cos(a) * d, math.sin(a) * d, s * .15)); sc = Vector((1, r.uniform(.65, .95), r.uniform(.4, .65))); R = Matrix.Rotation(r.uniform(0, 6.28), 3, 'Z'); k = r.choice((3, 4, 5, 5, 6, 2)); vs = [v.co.copy() for v in bm.verts]
        for v in vs: v *= 1 + r.uniform(-.1, .1)
        add([tuple(q + R @ (v * sc * s)) for v in vs], [tuple(v.index for v in f.verts) for f in bm.faces], [uvf(k, v.x * .45 + .5, v.y * .45 + .5) for v in vs], [tuple((R @ (v * Vector((1 / sc.x, 1 / sc.y, 1 / sc.z)))).normalized()) for v in vs]); bm.free()
    for _ in range(6):  # cockle shells, some broken
        a, d = r.uniform(0, 6.28), abs(r.gauss(0, .6)); s = r.uniform(.035, .075); q = Vector((math.cos(a) * d, math.sin(a) * d, .002)); R = Matrix.Rotation(r.uniform(0, 6.28), 3, 'Z') @ Matrix.Rotation(r.uniform(-.35, .35), 3, 'X'); n = 9; last = n if r.random() < .6 else r.randint(4, 7); vs, uv, ns = [Vector((0, -.9, .05))], [(.5, .02)], [Vector((0, -.5, 1))]; k = r.randrange(3)
        for ring, h in ((.55, .52), (1, .0)):
            for i in range(last): t = math.pi * (i / (n - 1)) * 1.12 - .19; w = 1 + (.05 if i % 2 else -.03); vs.append(Vector((math.cos(t) * ring * w, -.9 + 1.75 * math.sin(t) * ring * .93 * w + .12 * ring, h * (1 if i % 2 else .9)))); uv.append((.5 + .48 * math.cos(t) * ring, .02 + .95 * ring * abs(math.sin(t)))); ns.append(Vector((math.cos(t) * ring, math.sin(t) * ring, .9)))
        fs = [(0, 1 + i, 2 + i) for i in range(last - 1)] + [f for i in range(last - 1) for f in ((1 + i, 1 + last + i, 2 + last + i), (1 + i, 2 + last + i, 2 + i))]
        add([tuple(q + R @ (v * s)) for v in vs], fs, [uvf(k, *u) for u in uv], [tuple((R @ v).normalized()) for v in ns])
    for _ in range(3):  # weed and thin twigs, lying flat
        a = r.uniform(0, 6.28); p = Vector((r.gauss(0, .45), r.gauss(0, .45), .006)); d = r.uniform(0, 6.28); P = []
        for i in range(5): P.append(p.copy()); d += r.uniform(-.7, .7); p = p + Vector((math.cos(d), math.sin(d), 0)) * .09
        for i in range(4):
            e = (P[i + 1] - P[i]).cross(Vector((0, 0, 1))).normalized() * .008 * (1.3 - i * .2); add([tuple(P[i] - e), tuple(P[i] + e), tuple(P[i + 1] + e), tuple(P[i + 1] - e)], [(0, 1, 2, 3)], [uvf(7, .1, .1), uvf(7, .9, .1), uvf(7, .9, .9), uvf(7, .1, .9)], [(0, 0, 1)] * 4)
    return [obj('Bits', V, F, [U[i] for f in F for i in f], N, True)]
def sheet(): return [obj('Sheet', [(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0)], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 0, 1)] * 4)]
if __name__ == '__main__':
    for n, f in [('Beach_Bits_V%d' % k, lambda k=k: bits(k * 7)) for k in (1, 2, 3)] + [('Rut_Sheet', sheet)]:
        setup(); o = f()[0]; o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.fbx(filepath='/home/claude/sand/' + n + '.fbx', use_selection=True, object_types={'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, axis_forward='-Z', axis_up='Y', mesh_smooth_type='OFF', bake_anim=False, add_leaf_bones=False); print('OUT', n, sum(len(p.vertices) - 2 for p in o.data.polygons), [round(d / .28, 2) for d in o.dimensions])
