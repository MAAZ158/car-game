# Step 0: blender -b --factory-startup --python raw.py -> Kaze_RS_Meshy_raw.blend
# Imports Meshy's FBX, turns the front from -X to +Y and separates it into loose parts (body = HP_Body, the rest = Meshy's wheels).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from mathutils import Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=glob.glob(ROOT + r"\Source\**\*_texture.fbx", recursive=True)[0])
ms = [o for o in bpy.data.objects if o.type == 'MESH']; assert len(ms) == 1, ms
o = ms[0]; me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); print("RAW triangles", n, "polygons", len(me.polygons), "materials", len(me.materials))
assert n == 225196, "not the expected Meshy file"
me.transform(Matrix.Rotation(-1.5707963267948966, 4, 'Z') @ o.matrix_world); o.parent = None; o.matrix_world = Matrix()
for x in [x for x in bpy.data.objects if x != o]: bpy.data.objects.remove(x)
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
bpy.ops.mesh.separate(type='LOOSE')
for x in sorted(bpy.data.objects, key=lambda x: -len(x.data.polygons)):
    c = np.array([v.co for v in x.data.vertices]); print("RAW", x.name, len(x.data.polygons), c.min(0).round(4), c.max(0).round(4))
max(bpy.data.objects, key=lambda x: len(x.data.polygons)).name = "HP_Body"
bpy.ops.wm.save_as_mainfile(filepath=ROOT + r"\Blender\Kaze_RS_Meshy_raw.blend")
