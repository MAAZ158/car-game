# Car platform: marble slab on a set-back bronze base, light strip underneath all round. V1: four posts beside the corners with ropes at the front and both ends (part Bronze, no collision).
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Deal"))
from deal import *
sheet(); A, B, L = Faces(), Faces(), Faces(); W, D, Z0, Z1, E = 2.52, 1.40, .10, .28, .012      # half length, half depth, slab from Z0 to Z1, its rounded edge
def loop(F, w0, d0, z0, w1, d1, z1, strip, v0=0.):
    """the four sides of a box ring from half sizes (w0, d0) at z0 to (w1, d1) at z1; the pattern runs on round the corners"""
    P, Q = ([Vector((x*w, y*d, z)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for w, d, z in ((w0, d0, z0), (w1, d1, z1))); u = .7
    for k in range(4):
        a, b, c, e = P[k], P[(k+1) % 4], Q[(k+1) % 4], Q[k]; l = (b-a).length; n = (b-a).cross(Z).normalized()*(z1-z0)+Z*(1 if w1 < w0 else -1)*abs(w1-w0)
        F.add([a, b, c, e], [(0, 0)]*4 if F is L else [M(strip, u+i*l, v0+j*max(abs(z1-z0), abs(w1-w0))) if strip == "marble" else S(strip, u+i*l, j) for i, j in Q4], n); u += l
loop(A, W, D, Z0, W, D, Z1-E, "marble", .9); loop(A, W, D, Z1-E, W-E, D-E, Z1, "marble", 1.06)
for z, n, w, d in ((Z1, Z, W-E, D-E), (Z0, -Z, W, D)): p = [(-w, -d, z), (w, -d, z), (w, d, z), (-w, d, z)]; A.add(p, [M("marble", x+W, (y+D)*.93) for x, y, _ in p], n)
loop(B, W-.14, D-.14, 0, W-.14, D-.14, Z0, "bronze"); loop(L, W-.055, D-.055, .035, W-.055, D-.055, Z0-.008, None)      # base, then the light strip in front of it
if VARIANT == 1:
    PX, PY = W+.05, D+.05; K = 8
    for x in (-PX, PX):
        for y in (-PY, PY):
            B.rev([(.095, 0), (.095, .02), (.026, .032), (.026, .855), (.039, .860), (.020, .874), (.045, .905), (.034, .938), (.012, .95)], K, (x, y), "bronze", cap1=True, uv=lambda a, z: S("bronze", 1.2+z*.35+a*.1, .42+.16*a))
            s, t = (1 if x > 0 else -1), (1 if y > 0 else -1); B.beam((x, y, .003), (s*(W-.15), t*(D-.15), .003), (.012, .005), strip="bronze", caps="")      # thin foot bar under the slab
    def rope(p, q, sag, n):
        p, q = Vector(p), Vector(q); d = (q-p).normalized(); side = d.cross(Z); R = [p.lerp(q, k/n)-Z*(sag*4*(k/n)*(1-k/n)) for k in range(n+1)]; ring = []
        for k, c in enumerate(R): t = (R[min(k+1, n)]-R[max(k-1, 0)]).normalized(); u = side.cross(t); ring.append([c+(side*cos(2*pi*j/5)+u*sin(2*pi*j/5))*.017 for j in range(5)])
        for k in range(n):
            for j in range(5): m = (j+1) % 5; f = [ring[k][j], ring[k][m], ring[k+1][m], ring[k+1][j]]; B.add(f, [S("rope", i, e) for i, e in Q4], sum(f, Vector())/4-(R[k]+R[k+1])/2)
    rope((-PX, -PY, .80), (PX, -PY, .80), .34, 12)
    for x in (-PX, PX): rope((x, -PY, .80), (x, PY, .80), .24, 8)
weld("Slab", A); weld("Bronze", B); bpy.data.objects["Bronze"].data.set_sharp_from_angle(angle=radians(75)); weld("Light", L)
