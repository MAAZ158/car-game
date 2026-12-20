# The finished car to look at in Blender, in the colours of the preview renders. blender -b <Car>_export.blend --python preview_file.py -- <car folder> <Car>_preview.blend
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, previews
from mathutils import Euler, Vector
previews.dress((.02, .10, .42), (.05,)*3)
if "HP_All" in bpy.data.objects: bpy.data.objects["HP_All"].hide_set(True)                  # a copy of all parts together
p = [o.matrix_world@Vector(c) for o in bpy.context.visible_objects if o.type == 'MESH' for c in o.bound_box]; lo, hi = (Vector(f(v[i] for v in p) for i in range(3)) for f in (min, max))
views = [a.spaces.active for s in bpy.data.screens for a in s.areas if a.type == 'VIEW_3D']; assert views, "no 3D view in the file"
for v in views:
    r = v.region_3d; v.shading.type = 'MATERIAL'; v.overlay.show_overlays = False
    r.view_perspective = 'PERSP'; r.view_rotation = Euler((1.25, 0, 2.5)).to_quaternion(); r.view_location = (lo+hi)/2; r.view_distance = (hi-lo).length
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=previews.OUT, copy=True); print("SAVED", previews.OUT)
