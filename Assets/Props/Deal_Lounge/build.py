# Lounge: two sofas facing each other along y, marble table, vase, rug. The fabric is Deal_Lounge_Fabric.png, a light fine weave that repeats every 0.6 m; sofas and rug get their colour from the tint.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Deal"))
from deal import *
def fabric():
    n = 512; y, x = np.mgrid[0:n, 0:n]; r = np.random.RandomState(8); w = .5+.5*np.sin(2*pi*x/8)*np.sin(2*pi*y/8); th = .5*np.repeat(r.rand(n//4, n), 4, 0)+.5*np.repeat(r.rand(n, n//4), 4, 1)
    c = np.array((.90, .885, .86))*(.86+.07*w+.07*th+.05*soft(n, n, 5, 5, 2))[..., None]; maps("Deal_Lounge_Fabric.png", np.dstack([c, np.ones((n, n))]), .4+.2*w, {"normal": .15}, rough=np.full((n, n), .92))
fabric(); sheet(); T, RUG, D = Faces(), Faces(), Faces(); RZ = .015                # RZ: top of the rug
L, DP, TH, RC = 1.15, .44, .19, .30                                     # sofa: half length, half depth, thickness of arms and back, outer corner radius
def cloth_uv(p, n):
    """the weave from the main direction of the face"""
    k = max(range(3), key=lambda i: abs(n[i])); a, b = ((p.y, p.z), (p.x, p.z), (p.x, p.y))[k]; return a/.6, b/.6
def cushion(F, c, s, r, M=None, seg=2):
    """box with rounded edges: centre c, size s, turned by M"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector([v.co[i]*s[i] for i in range(3)])
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r, segments=seg, profile=.5, affect='EDGES'); M = M or Matrix.Identity(3); bm.normal_update()
    for f in bm.faces: F.add([M@v.co+Vector(c) for v in f.verts], [cloth_uv(v.co+Vector(c), f.normal) for v in f.verts], M@f.normal)
    bm.free()
def pillow(F, c, M, w=.44, d=.075, n=4):
    """puffed square, its corners drawn out a little"""
    def at(i, j, s): u, v = 2*i/n-1, 2*j/n-1; e = (1-u**4)*(1-v**4); k = 1-.10*(1-u*u*v*v)*max(abs(u), abs(v))**2; return Vector((u*w/2*k, s*d*e**.6, v*w/2*k))
    for s in (-1, 1):
        for i in range(n):
            for j in range(n):
                q = [at(i, j, s), at(i+1, j, s), at(i+1, j+1, s), at(i, j+1, s)]; o = Y*s+(q[0]+q[2])*.2
                for t in ([(0, 1, 2), (0, 2, 3)] if (i < n/2) == (j < n/2) else [(0, 1, 3), (1, 2, 3)]):      # cut through the corner, or front and back would share a triangle there
                    g = [q[k] for k in t]; F.add([M@p+Vector(c) for p in g], [S("petal", .5, .5) if F.light else (p.x/.6, p.z/.6) for p in g], M@o)
def prism(F, out, z0, z1, strip, uv, e=0., bottom=True):
    """upright piece over the convex outline `out`, top edge cut by e"""
    n = len(out); c = sum((Vector((*p, 0)) for p in out), Vector())/n; q = [Vector((*p, 0)) for p in out]; t = [p-(p-c).normalized()*e for p in q]; u = 0
    for a, b, a1, b1 in zip(q, q[1:]+q[:1], t, t[1:]+t[:1]):
        m = (a+b)/2-c; l = (b-a).length; g = [S(strip, (u+k*l) % 1.0001 if strip == "white" else u+k*l, j) for k, j in ((0, 0), (1, 0), (1, .4), (0, .4))]; u += l
        if strip == "white" and g[0][0] > g[1][0]: g = [S(strip, k*l, j) for k, j in ((0, 0), (1, 0), (1, .4), (0, .4))]
        F.add([a+Z*z0, b+Z*z0, b+Z*(z1-e), a+Z*(z1-e)], g, m)
        if e: F.add([a+Z*(z1-e), b+Z*(z1-e), b1+Z*z1, a1+Z*z1], [uv(a), uv(b), uv(b1), uv(a1)], m.normalized()+Z)
    F.add([p+Z*z1 for p in t], [uv(p) for p in t], Z)
    if bottom: F.add([p+Z*z0 for p in q], [uv(p) for p in q], -Z)
def rounded(w, d, r, k): return [(sx*(w-r)+r*cos(a), sy*(d-r)+r*sin(a)) for q, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))) for a in [(q+i/k)*pi/2 for i in range(k+1)]]
def turned(F, G, M, o):
    """copies the faces of F into G, turned and moved"""
    for f in F.f:
        p = [F.v[i] for i in f]; n = (p[1]-p[0]).cross(p[-1]-p[0]); u = sum(len(g) for g in F.f[:F.f.index(f)]); G.add([M@q+o for q in p], F.uv[u:u+len(f)], M@n)
def sofa():
    """faces the -y side; F fabric, R legs, rail and light pillows"""
    F, R = Faces(), Faces(); F.light, R.light = 0, 1; K = 5; side = [(Vector((-L, -DP+.05, 0)), -X, .585), (Vector((-L, DP-RC-.12, 0)), -X, .625)]
    side += [(Vector((-L+RC-RC*cos(a), DP-RC+RC*sin(a), 0)), Vector((-cos(a), sin(a), 0)), .645+.115*sin(a)) for a in [k*pi/2/K for k in range(K+1)]]
    ring = side+[(Vector((-p.x, p.y, 0)), Vector((-n.x, n.y, 0)), h) for p, n, h in side[::-1]]
    sec = lambda p, n, h, i=0.: [p-n*a+Z*z for a, z in ((i, .15), (i, h-.10), (.022+i*.8, h-.032-i*.5), (.075+i*.4, h-i), (TH-.075-i*.4, h-i), (TH-.022-i*.8, h-.032-i*.5), (TH-i, h-.10), (TH-i, .15))]
    P = [sec(*q) for q in ring]; e0, e1 = [[v-Y*.05 for v in sec(*q, .04)] for q in (ring[0], ring[-1])]; P = [e0]+P+[e1]; q = [ring[0]]+ring+[ring[-1]]
    for A, B, a, b in zip(P, P[1:], q, q[1:]):
        c = (a[0]-a[1]*TH/2+b[0]-b[1]*TH/2)/2+Z*.45
        for k in range(7): f = [A[k], B[k], B[k+1], A[k+1]]; m = sum(f, Vector())/4-c; n = (f[1]-f[0]).cross(f[3]-f[0]); n = n if n.length > 1e-9 else m; n = n*(1 if n.dot(m) > 0 else -1); F.add(f, [cloth_uv(v, n) for v in f], n)
    for e in (e0, e1): F.add(e, [cloth_uv(v, Y) for v in e], -Y)
    w = L-TH; F.add([(-w-.01, -DP+.05, .15), (w+.01, -DP+.05, .15), (w+.01, -DP+.05, .30), (-w-.01, -DP+.05, .30)], [(-w/.6, .25), (w/.6, .25), (w/.6, .5), (-w/.6, .5)], -Y); cushion(F, (0, -.075, .365), (2*w+.012, 2*DP-.165, .17), .045)
    rail = [(-L+.05, -DP+.055), (L-.05, -DP+.055), (L-.05, DP-.24), (L-.24, DP-.05), (-L+.24, DP-.05), (-L+.05, DP-.24)]; prism(R, rail, .125, .152, "bronze", lambda p: S("bronze", p.x, .5), 0)
    for x in (-1, 1):
        for y in (-1, 1): R.beam((x*(L-.17), y*(DP-.15), .13), (x*(L-.11), y*(DP-.09), RZ-.002), (.036, .036), (.020, .020), "bronze", caps="")
    lean = lambda x, a, y=.115: (Vector((x, y, .630)), Matrix.Rotation(radians(a), 3, 'Z')@Matrix.Rotation(radians(-17), 3, 'X'))
    pillow(R, *lean(-.66, 8)); pillow(R, *lean(.70, -9)); pillow(F, *lean(.30, 5, .10))
    for x in (-.66, .70): R.wire((x, .02, .14), (x, .10, .60))
    return F, R
F, R = sofa(); C = 1.71
for nm, M, o in (("Sofa_A", Matrix.Rotation(pi, 3, 'Z'), Vector((0, -C, 0))), ("Sofa_B", Matrix.Identity(3), Vector((0, C, 0)))): G = Faces(); turned(F, G, M, o); turned(R, D, M, o); weld(nm, G)
uv = lambda p: S("white", (p.x+.75)/1.5, (p.y+.55)/1.1); prism(T, rounded(.75, .55, .09, 3), .295, .38, "white", uv, .010); prism(T, rounded(.48, .33, .05, 2), RZ-.003, .30, "white", uv, bottom=False)
q = [(-1.39, -2.44), (1.39, -2.44), (1.39, 2.44), (-1.39, 2.44)]; RUG.add([(*p, RZ) for p in q], [(x/.6, y/.6) for x, y in q], Z)
o, t = [(-1.4, -2.45), (1.4, -2.45), (1.4, 2.45), (-1.4, 2.45)], q
for k in range(4): m = (k+1) % 4; RUG.add([(*o[k], 0), (*o[m], 0), (*t[m], RZ), (*t[k], RZ)], [(4*i, .05*j) for i, j in Q4], Vector((*o[k], 0))+Vector((*o[m], 0))+Z*.5)
r = np.random.RandomState(3); D.rev([(.045, .378), (.066, .43), (.068, .47), (.046, .535), (.054, .56)], 10, (0, 0), "pale", cap1=True)      # vase
def ball(c, rad, strip, sub=1):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=rad); M = Matrix.Rotation(r.uniform(0, 6), 3, 'Z')@Matrix.Rotation(r.uniform(0, 6), 3, 'X')
    for f in bm.faces: D.add([M@v.co+Vector(c) for v in f.verts], [S(strip, .5+.4*i, .5+.4*j) for i, j in ((-1, -1), (1, -1), (0, 1))], M@f.normal)
    bm.free()
ball((0, 0, .66), .115, "green"); B = [(0, 0, .85-.052)]+[(.095*cos(a), .095*sin(a), .755) for a in [k*2*pi/5 for k in range(5)]]+[(.145*cos(a), .145*sin(a), .675+.02*(k % 2)) for k, a in enumerate([(k+.5)*2*pi/8 for k in range(8)])]
for k, c in enumerate(B): ball(c, .052 if k == 0 else .054+.008*r.rand(), "petal" if k % 3 else "cream", 2 if k < 6 else 1)
for k in range(7): a = k*2*pi/7+.2; d = Vector((cos(a), sin(a), 0)); s = d.cross(Z)*.03; D.add([d*.05+Z*.565, d*.12+s+Z*.60, d*.19+Z*.585, d*.12-s+Z*.60], [S("green", i, j) for i, j in Q4], Z); D.add([d*.05+Z*.565, d*.12+s+Z*.60, d*.19+Z*.585, d*.12-s+Z*.60], [S("green", i, j) for i, j in Q4], -Z)
g = .007; D.wire((L-.11, -C-DP+.09, RZ+.001), (L-.11, -C-DP+.09, g), (0, 0, g), (0, 0, .45)); D.wire((0, 0, g), (L-.11, C+DP-.09, g), (L-.11, C+DP-.09, RZ+.001))      # joins legs, pillows and vase inside the rug and the table
weld("Table", T); weld("Rug", RUG); weld("Details", D)
for n, a in (("Sofa_A", 62), ("Sofa_B", 62), ("Table", 35), ("Details", 50)): bpy.data.objects[n].data.set_sharp_from_angle(angle=radians(a))
