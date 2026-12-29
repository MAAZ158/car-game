# Shore_Rocks: boulders by noise displacement. A ball of many faces, squashed, then every point moved along its normal by ridged noise of five octaves
# (big shape first, then edges, then grain), cut flat below. Moss colour where a face looks up.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Trees"))
from kit import *
import bmesh
R = seeded("rock"); G = np.random.RandomState(70+VARIANT).randn(16, 16, 16)
def n3(p):
    i = np.floor(p).astype(int); f = p-i; f = f*f*(3-2*f); return sum(np.prod(np.where(b, f, 1-f))*G[tuple((i+b) % 16)] for b in (np.array([c & 1, c >> 1 & 1, c >> 2 & 1]) for c in range(8)))
def rock(c, s, sub, amp, flat=.35):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); off = np.array([R.uniform(0, 16) for _ in range(3)]); V = []
    for v in bm.verts:
        p = np.array(v.co); d = 0
        for o in range(5): q = n3(p*(1.05*2**o)+off+o*5); d += ((1-abs(q)*1.5) if o in (1, 2) else q)*.5**o
        q = p*(1+amp*d); q = np.sign(q)*np.abs(q)**.86; q = q*np.array(s); q[2] = max(q[2], -s[2]*flat); V.append(Vector(q)+Vector(c)+Vector((0, 0, s[2]*flat)))
    F = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); o = mesh("rock", V, F); uv = o.data.uv_layers[0].data; k = .42
    for f in o.data.polygons:                                                      # box mapping: the side a face looks to
        n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loop_indices: q = o.data.vertices[o.data.loops[l].vertex_index].co; u, v = ((q.y, q.z), (q.x, q.z), (q.x, q.y))[ax]; uv[l].uv = (u*k % 1 if 0 else u*k*.5+(.5 if ax == 2 and n.z > .55 else 0)*0, v*k*.5)
    return o
if VARIANT == 1: O = [rock((0, 0, 0), (1.25, 1.0, 1.15), 3, .24), rock((1.35, .35, 0), (.85, .75, .62), 2, .26), rock((-1.3, -.45, 0), (.95, .7, .5), 2, .26), rock((.45, -1.05, 0), (.6, .5, .36), 1, .25)]
elif VARIANT == 2: O = [rock((0, 0, 0), (1.05, .85, .8), 3, .25)]
else: O = [rock((0, 0, 0), (1.25, .95, .36), 3, .16, .5)]
# One picture for all three variants, a third each. Baked in Blender: colour with weathering and occlusion, normal from a finer rock, roughness
W = {1: (0, 0, .66, 1), 2: (.66, .5, .34, .5), 3: (.66, 0, .34, .5)}[VARIANT]
b = part("Body", O); v = np.array([x.co for x in b.data.vertices]); lo, hi = v.min(0), v.max(0); b.data.transform(Matrix.Diagonal((*[SIZE[i]/(hi[i]-lo[i]) for i in range(3)], 1)))
bpy.context.view_layer.objects.active = b; b.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=radians(60), island_margin=.012); bpy.ops.object.mode_set(mode='OBJECT')
uv = b.data.uv_layers[0].data; q = np.zeros(len(uv)*2); uv.foreach_get("uv", q); q = q.reshape(-1, 2); q = np.array(W[:2])+.006+q*(np.array(W[2:])-.012); uv.foreach_set("uv", q.ravel())
print("BUILT", len(b.data.polygons), "triangles")
