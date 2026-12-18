# Opens every door 70 deg and the tailgate 80 deg step by step and lists what they cut through. blender -b Kaze_RS_Meshy_export.blend --python check_doors.py
import bpy, numpy as np
from math import radians
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
OPEN = {"Door_FL": ('Z', -70), "Door_FR": ('Z', 70), "Door_RL": ('Z', -70), "Door_RR": ('Z', 70), "Tailgate": ('X', -80)}
D = bpy.data; group = lambda k: [D.objects[n] for n in (k, k+"_Glass", k+"_Trim")]; moving = {o.name for k in OPEN for o in group(k)}
def tree(objs, M=None):
    v, f, own = [], [], []
    for o in objs:
        b = len(v); m = (M or Matrix())@o.matrix_world; v += [m@x.co for x in o.data.vertices]; f += [[b+i for i in p.vertices] for p in o.data.polygons]; own += [o.name]*len(o.data.polygons)
    return BVHTree.FromPolygons(v, f), own, v, f
def pose(k, t):
    h = Matrix.Translation(D.objects[k].location); return h@Matrix.Rotation(radians(OPEN[k][1]*t), 4, OPEN[k][0])@h.inverted()
if __name__ == "__main__":
    fixed = tree([o for o in D.objects if o.type == 'MESH' and o.name not in moving])
    for k in OPEN:
        assert len({tuple(o.location) for o in group(k)}) == 1, k
        for t in (.03, .1, .25, .5, .75, 1):
            a = tree(group(k), pose(k, t)); rep = {}
            for q, b in [("", fixed)]+[(j+" open ", tree(group(j), pose(j, t))) for j in OPEN if j != k]:
                for i, j in a[0].overlap(b[0]):
                    c = np.mean([a[2][v] for v in a[3][i]], 0); rep.setdefault((a[1][i], q+b[1][j]), []).append(c)
            for (m, w), c in rep.items(): c = np.array(c); print("CLIP", k, "%.0f deg" % abs(OPEN[k][1]*t), m, "x", w, len(c), c.min(0).round(2), c.max(0).round(2))
            if not rep: print("CLIP", k, "%.0f deg" % abs(OPEN[k][1]*t), "none")
