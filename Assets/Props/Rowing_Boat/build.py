# Rowing_Boat: hull lofted over ribs, inside and outside, plank edges in the normal picture; benches, oars. Baked by bake.py (build, bake, build).
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from lib import *
import bmesh
L, W, H = 4.0, 1.5, .62; N, M = 12, 7
def rib(t, k, inn):                                                       # t -1 bow .. 1 stern, k 0 left rim .. 1 right rim
    w = W/2*(1-abs(t)**(2.6 if t < 0 else 5))+(.03 if t < 0 else .40*abs(t)**5); a = (k-.5)*2; y = t*L/2*(1 if inn is False else .965); top = H*(1+.22*t*t+(.12*max(0, -t)**3)); w -= .035*inn
    x = w*(abs(a)**.62)*(1 if a > 0 else -1); z = top*abs(a)**2.5+(.05 if inn else 0)*(1-abs(a)**6)+.05*(max(0, -t)**4)
    return Vector((x, y+(.0 if inn is False else 0), z))
V, F = [], []
for s, inn in enumerate((False, True)):
    b = len(V)
    for i in range(N+1):
        for j in range(M+1): V.append(rib(i/N*2-1, j/M, inn))
    for i in range(N):
        for j in range(M):
            q = [b+i*(M+1)+j, b+i*(M+1)+j+1, b+(i+1)*(M+1)+j+1, b+(i+1)*(M+1)+j]; F.append(q if inn else q[::-1])
n = (N+1)*(M+1)
for i in range(N):                                                        # rim
    for j in (0, M): a, c = i*(M+1)+j, (i+1)*(M+1)+j; q = [a, c, c+n, a+n]; F.append(q if j else q[::-1])
for i in (0, N):
    for j in range(M): a = i*(M+1)+j; q = [a, a+1, a+1+n, a+n]; F.append(q[::-1] if i else q)
O = [mesh("hull", V, F)]
def plate(t, dy):                                                          # back board, closed on both sides
    p = [rib(t, j/M, False) for j in range(M+1)]; a = [q+Vector((0, dy, 0)) for q in p]; m = len(p); return mesh("p", p+a, [tuple(range(m)), tuple(range(2*m-1, m-1, -1))]+[(i, i+m, (i+1) % m+m, (i+1) % m) for i in range(m)])
O.append(plate(1, -.05)); O.append(tube_along([Vector((0, -L/2-.02, .06)), Vector((0, -L/2-.03, .45)), Vector((0, -L/2-.04, .92))], .05, 6))   # stem
def bx(c, s, rot=None):
    v = [Vector((x*s[0]/2, y*s[1]/2, z*s[2]/2)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]; v = [(rot @ p if rot else p)+Vector(c) for p in v]; return mesh("b", v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
for y, w in ((-.75, 1.06), (.35, 1.20), (1.30, 1.04)): O.append(bx((0, y, .40), (w, .26, .04)))
for sx in (-1, 1): O.append(tube_along([Vector((sx*.28, -1.05, .435)), Vector((sx*.38, 1.0, .435))], .022, 6)); O.append(bx((sx*.40, 1.28, .43), (.13, .62, .025), Matrix.Rotation(-sx*.05, 3, 'Z')))
def half(t, z):                                                            # inner half width at height z: floor boards lie above the water line
    a = max((p for p in (rib(t, j/60, True) for j in range(31, 61)) if p.z <= z), key=lambda p: p.x, default=None); return (a.x, a.y) if a else (.0, t*L/2)
ts = [i/8*1.72-.80 for i in range(9)]; e = [half(t, .20) for t in ts]; fl = [Vector((x+.01, y, .20)) for x, y in e]+[Vector((-x-.01, y, .20)) for x, y in reversed(e)]; O.append(mesh("floor", fl, [tuple(range(len(fl)))]))
b = part("Body", O); v = np.array([x.co for x in b.data.vertices]); lo, hi = v.min(0), v.max(0); b.data.transform(Matrix.Translation(-Vector(((lo[0]+hi[0])/2, (lo[1]+hi[1])/2, lo[2])))); b.data.transform(Matrix.Diagonal((*[SIZE[i]/(hi[i]-lo[i]) for i in range(3)], 1)))
bpy.context.view_layer.objects.active = b; b.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.uv.smart_project(angle_limit=radians(55), island_margin=.01); bpy.ops.object.mode_set(mode='OBJECT')
for q in b.data.polygons: q.use_smooth = False
print("BUILT", sum(len(q.vertices)-2 for q in b.data.polygons), "triangles")
