# Step 0: blender -b --factory-startup --python raw.py -- <car folder> [front] -> Blender/<Car>_raw.blend
# Imports Meshy's FBX, turns the front to +Y, finds the four loose wheels (fused ones: wheels.py cuts them out); everything else that is loose belongs to the body (HP_Body).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from math import radians
from mathutils import Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=source("*_texture.fbx"))
ms = [o for o in bpy.data.objects if o.type == 'MESH']; assert len(ms) == 1, ("expected one mesh in the FBX", ms)
o = ms[0]; me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); print("RAW triangles", n, "polygons", len(me.polygons), "materials", len(me.materials))
if C: assert n == C["source"]["triangles"], "not the Meshy file that car.json was made for"
def facing():
    """the long way of the mesh; the front is the end with the lower body (bonnet below boot or engine cover), checked against the red of the taillights"""
    co, tri, uv = arr(me); co = co@np.array(o.matrix_world.to_3x3()).T; a = int(np.ptp(co[:, 0]) < np.ptp(co[:, 1])); m = co[tri].mean(1); c = sample(load_tex(source("*_texture.png")), uv.mean(1)); ar = np.linalg.norm(np.cross(co[tri[:, 1]]-co[tri[:, 0]], co[tri[:, 2]]-co[tri[:, 0]]), axis=1)
    q = (m[:, a]-co[:, a].min())/np.ptp(co[:, a]); mid = abs(m[:, 1-a]-np.median(co[:, 1-a])) < .25*np.ptp(co[:, 1-a]); h = [np.percentile(m[mid & k, 2], 97) for k in ((q > .08) & (q < .25), (q > .75) & (q < .92))]
    red = (c[:, 0] > .4) & (c[:, 1] < .2) & (c[:, 2] < .25); e = [ar[red & k].sum() for k in (q < .18, q > .82)]; plain = ar[red].sum() < .1*ar.sum()
    print("RAW body height at the two ends", np.round(h, 3), "red", np.round(e, 4), "CHECK on the sheet that the front is the front" if plain and (h[0] < h[1]) != (e[0] < e[1]) else ""); return ("-" if h[0] < h[1] else "+")+"XY"[a]
front = C["source"]["front"] if C else facing(); bpy.context.scene["front"] = front; print("RAW front", front)
me.transform(Matrix.Rotation(radians({"-X": -90, "+X": 90, "-Y": 180, "+Y": 0}[front]), 4, 'Z') @ o.matrix_world); o.parent = None; o.matrix_world = Matrix()
for x in [x for x in bpy.data.objects if x != o]: bpy.data.objects.remove(x)
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.mesh.separate(type='LOOSE'); box = {}
for x in bpy.data.objects: c = np.array([v.co for v in x.data.vertices]); box[x.name] = (c.min(0), c.max(0))
body = max(bpy.data.objects, key=lambda x: len(x.data.polygons)); lo, hi = box[body.name]; L = hi[1]-lo[1]; wheels = {}
for x in bpy.data.objects:                                             # a wheel: round from the side, 10-25 % of the car's length, one in each corner
    a, b = box[x.name]; d, m = b-a, (a+b)/2
    if x != body and .85 < d[1]/(d[2]+1e-9) < 1.18 and .10 < d[1]/L < .25 and abs(m[0]) > .25*(hi[0]-lo[0]):
        k = ("F" if m[1] > (lo[1]+hi[1])/2 else "R")+("R" if m[0] > 0 else "L")
        if k not in wheels or d[1] > wheels[k][2]: wheels[k] = (x.name, m, d[1], a, b)
if C.get("cut_wheels"): wheels = {}                                     # opt-in: loose wheels are cut out like fused ones, so the arches get the clean edge and liner of clean_arch; needs "wheels"
bpy.context.scene["fused"] = len(wheels) < 4
if len(wheels) < 4:                                                    # fused to the body: wheels.py cuts them out, or stops
    import wheels as fused
    bpy.ops.object.select_all(action='SELECT'); bpy.context.view_layer.objects.active = body
    if len(bpy.data.objects) > 1: bpy.ops.object.join()
    wheels = fused.cut(body); box = {body.name: box[body.name]}
inside = lambda n: any((box[n][0] > w[3]-.01*L).all() and (box[n][1] < w[4]+.01*L).all() for w in wheels.values())
rest = [x for x in bpy.data.objects if x != body and not inside(x.name)]
if rest:                                                               # loose mirrors, lamps, wing...
    bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in rest+[body]]; bpy.context.view_layer.objects.active = body; bpy.ops.object.join()
body.name = "HP_Body"; bpy.context.scene["wheels"] = json.dumps({k: [float(v) for v in w[1]] for k, w in wheels.items()}); bpy.context.scene["triangles"] = n
print("RAW body", len(body.data.polygons), lo.round(4), hi.round(4), "joined", len(rest), "wheels", {k: w[1].round(4).tolist() for k, w in wheels.items()})
bpy.ops.wm.save_as_mainfile(filepath=blend("raw"))
