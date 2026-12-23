# Shared by Bush_Round, Bush_Azalea, Bush_Hedge and Bush_Wild. A bush = one mesh, one material: a closed low-poly body with a dense leaf picture
# (so you never see through it), painted leaf cards on its surface, and a few stems.
# One 1024 sheet for all of them (byte-identical in every prop): top row leaf cluster | wild spray, bottom row dense leaves + bark strip | flower cluster.
# Colour versions fit every bush: green with dark pink flowers (default), _LightFlowers, and whole bushes in _DarkPink, _LightPink and _Maple.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Trees"))
from kit import *
SHEET_B = "Bush_Sheet.png"; BARK = .09                                # the bark strip: the lowest 9 % of the dense-leaves tile
GREEN = [(.2, .36, .1), (.27, .45, .13), (.36, .55, .18), (.46, .64, .24)]; RED = [(.72, .07, .09), (.88, .13, .12), (.96, .22, .15), (1, .38, .2)]
DARK, LIGHT = [(.78, .1, .4), (.9, .2, .52), (.97, .42, .68)], [(.93, .55, .72), (.98, .72, .84), (1, .87, .93)]
#          version: leaves, flowers of the azalea cluster, flowers all over the leaves
VERSIONS = {"": (GREEN, DARK, None), "_LightFlowers": (GREEN, LIGHT, None), "_DarkPink": (GREEN, DARK, DARK), "_LightPink": (GREEN, LIGHT, LIGHT), "_Maple": (RED, DARK, None)}

def flower(a, g, x, y, r, C):
    a.shade(x, y-.2*r, r*.9, .4); t = g.uniform(0, 6)
    for i in range(5): an = t+i*2*pi/5; a.blade(x, y, an, r*g.uniform(.92, 1.06), r*.33, C[0], C[1+g.randint(2)], 1.2, .12, .5)
    for i in range(5): an = t+.6+i*2*pi/5; a.twig(x, y, an, r*.42, r*.025, tuple(np.array(C[0])*.75), .3, 3)
def rosette(a, g, x, y, r, C, dim=1):
    """a leaf whorl seen from its tip: a darker outer ring, a lighter inner one"""
    a.shade(x, y, r*.95, .45); t = g.uniform(0, 6); C = np.array(C)*dim
    for n, k, c in ((6, 1, g.randint(0, 3)), (4, .6, g.randint(1, 4))):
        for i in range(n): c0 = C[min(3, max(0, c+g.randint(-1, 2)))]; a.blade(x, y, t+(i+g.uniform(-.2, .2))*2*pi/n, r*k*g.uniform(.85, 1.1), r*k*.25, c0*.78, np.minimum(1, c0*1.12), 1.15, .16, .5)
        t += .5
def sheet():
    if not PAINT or os.environ.get("BUSH_KEEP"): return SHEET_B                              # BUSH_KEEP: quick test build with the sheet already in Textures/
    for ver, (C, F, ALL) in VERSIONS.items():
        top, low = Art(5, C[1]), Art(6, F[1]); g, q = top.g, np.random.RandomState(8)            # q: flowers only, so the leaves are the same in every version
        spots = [(.5+r*cos(k+t), .5+r*sin(k+t)) for r, n, t in ((.31, 9, 0), (.17, 5, .4), (0, 1, 0)) for k in (2*pi*i/n for i in range(n))]
        for x, y in spots: rosette(top, g, x+g.normal(0, .012), y+g.normal(0, .012), g.uniform(.145, .17), C)
        if ALL:
            for x, y in spots+[(.5+.25*cos(k), .5+.25*sin(k)) for k in (.35, 1.6, 2.9, 4.1, 5.4)]: flower(top, q, x+q.normal(0, .015), y+q.normal(0, .015), q.uniform(.085, .11), ALL)
        top.t = 1; TW = (.33, .24, .15); pts = top.twig(.5, 0, pi/2+.06, .7, .011, TW, -.2); S = [(*pts[-1], .24)]       # wild spray: pointed leaves in pairs along a twig
        for i, (x, y, an) in enumerate(pts[1:]):
            for sd in (-1, 1):
                e = top.twig(x, y, an+sd*g.uniform(.75, 1.05), (.31-.033*i)*g.uniform(.8, 1.1), .006, TW, -sd*.3, 5); S += [(*e[-1], .2), (e[3][0], e[3][1], e[3][2]+sd*.9, .18), (e[2][0], e[2][1], e[2][2]-sd*.8, .17)]
        for x, y, an, L in sorted(S, key=lambda s: s[1]+g.uniform(-.1, .1)):
            c = np.array(C[g.choice(4, p=[.25, .35, .25, .15])]); c = c*(1.5, 1.12, .8) if g.rand() < .09 else c; L *= g.uniform(.85, 1.15); L = min(L, .97-y); top.shade(x, y, L*.4, .06); top.blade(x, y, an+g.normal(0, .15), L, L*.25, np.minimum(1, c*.92), np.minimum(1, c*1.25), .85, .16, .45)
        if ALL:
            for x, y, an, L in S[::2]: flower(top, q, x, min(y, .88), q.uniform(.06, .08), ALL)
        m = low.n//2; g = low.g; low.c[:, :m] = (*np.array(C[0])*.45, 1)                       # dense leaves, darker: they lie deeper than the cards
        for i in range(150): rosette(low, g, g.uniform(0, 1), g.uniform(BARK, 1), g.uniform(.12, .16), C, .72)
        if ALL:
            for i in range(130): flower(low, q, q.uniform(0, 1), q.uniform(BARK, 1), q.uniform(.07, .1), np.array(ALL)*.8)
        b = int(BARK*m); n = (.5*noise(m, 6, 40, 1)+.5*noise(m, 16, 90, 2))[:b]; low.c[:b, :m, :3] = np.array((.2, .14, .09))+n[..., None]*np.array((.32, .25, .18)); low.h[:b, :m] = n
        low.t = 1
        for i in range(9): c = np.array(C[1+i % 3]); low.blade(.5, .5, i*2*pi/9+g.uniform(-.2, .2), g.uniform(.4, .47), .085, c*.8, c*1.1, 1.1, .16, .4)
        for x, y, r in ((.31, .62, .215), (.68, .66, .21), (.62, .3, .225), (.33, .28, .19), (.5, .5, .2)): flower(low, g, x, y, r, F)
        def half(a): return (a[::2, ::2]+a[1::2, ::2]+a[::2, 1::2]+a[1::2, 1::2])/4
        out = []
        for a in (low, top): al = half(a.c[..., 3:]); out.append((np.dstack([np.where(al > .02, half(a.c[..., :3]*a.c[..., 3:])/np.maximum(al, 1e-6), a.bg), al]), half(a.h[..., None])[..., 0]))
        px, h = np.vstack([out[0][0], out[1][0]]), np.vstack([out[0][1], out[1][1]])
        if ver: write_png(os.path.join(TEX, "Bush_Sheet%s.png" % ver), px)
        else: maps(SHEET_B, px, h, next(d for d in P["materials"].values() if d.get("texture") == SHEET_B))
    return SHEET_B

CLUSTER, SPRAY, FLOWER = (0, .5), (.5, .5), (.5, 0)
class Bush:
    def __init__(s): sheet(); s.v, s.f, s.uv, s.n, s.R = [], [], [], [], seeded("bush")
    def quad(s, pts, uvs, ns): i = len(s.v); s.v += [Vector(p) for p in pts]; s.uv += uvs; s.n += [Vector(n).normalized() for n in ns]; s.f.append(tuple(range(i, i+len(pts))))
    def dense(s, pts, i, j, ns):
        """a body face showing the whole dense-leaves tile, mirrored in every second face so the picture runs on"""
        a, b = ((.005, .495) if i % 2 else (.495, .005)), ((BARK/2+.008, .495) if j % 2 else (.495, BARK/2+.008)); s.quad(pts, [(a[0], b[0]), (a[1], b[0]), (a[1], b[1]), (a[0], b[1])][:len(pts)], ns)
    def body(s, c, r, zmin, k=.86, n=8, m=4):
        """closed ellipsoid, flat below zmin"""
        c, r = Vector(c), Vector(r)*k; P_ = lambda i, j: Vector((r.x*sin(pi*j/m)*cos(2*pi*i/n), r.y*sin(pi*j/m)*sin(2*pi*i/n), -r.z*cos(pi*j/m)))
        for i in range(n):
            for j in range(m):
                q = [P_(i, j), P_(i+1, j), P_(i+1, j+1), P_(i, j+1)]; p = [Vector((*(c+x).xy, max(zmin, (c+x).z))) for x in q]
                if all(abs(x.z-zmin) < 1e-4 for x in p) and j: continue                         # squashed flat: the lowest ring closes the bottom
                keep = [a for a in range(4) if not any((p[a]-p[b]).length < 1e-5 for b in range(a))]
                if len(keep) < 3: continue
                a, b = ((.005, .495) if i % 2 else (.495, .005)), ((BARK/2+.008, .495) if j % 2 else (.495, BARK/2+.008)); uv = [(a[0], b[0]), (a[1], b[0]), (a[1], b[1]), (a[0], b[1])]
                s.quad([p[x] for x in keep], [uv[x] for x in keep], [Vector((q[x].x/r.x**2, q[x].y/r.y**2, q[x].z/r.z**2))+UP*.4/max(r) for x in keep])
    def card(s, p, N, size, tile, tilt=.35, lit=None, sink=0):
        """a square card centred on p, facing N give or take `tilt` rad"""
        R = s.R; f = (N+Vector([R.gauss(0, tilt) for _ in range(3)])).normalized(); f = f if f.dot(N) > .25 else N; x = f.orthogonal().normalized(); x.rotate(Matrix.Rotation(R.uniform(0, 6.3), 3, f)); y = f.cross(x); h = size/2; u, v = tile
        l = ((lit or N)+UP*.45).normalized(); s.quad([p-x*h-y*h, p+x*h-y*h, p+x*h+y*h, p-x*h+y*h], [(u+a, v+b) for a, b in ((.004, .004), (.496, .004), (.496, .496), (.004, .496))], [l*1.4+f*.5]*4)
    def bloom(s, p, N, size):
        """a flower cluster: a card with its middle raised, so it still looks round from the side"""
        s.card(p, N, size, FLOWER, .3); i = s.f.pop()[0]; q, n = s.v[i:i+4], s.n[i]; f = (q[1]-q[0]).cross(q[3]-q[0]).normalized(); s.v.append((q[0]+q[2])/2+f*size*.3); s.uv.append((.75, .25)); s.n.append(n)
        for k in range(4): s.n[i+k] = (n+(q[k]-(q[0]+q[2])/2)/size*.8).normalized(); s.f.append((i+k, i+(k+1) % 4, i+4))
    def fin(s, p, N, size, tile=None):
        """a card standing up out of the surface, two thirds of it hidden in the body: the leafy outline"""
        s.card(p-N*size*.16, N.orthogonal().lerp(N.cross(N.orthogonal()), s.R.random()).normalized(), size, tile or CLUSTER, .2, N)
    def spray(s, p, d, N, L, W):
        """a wild spray rooted at p, growing along d, its flat side towards N"""
        d = d.normalized(); f = (N-d*N.dot(d)); f = f.normalized() if f.length > .05 else d.orthogonal(); f.rotate(Matrix.Rotation(s.R.gauss(0, .45), 3, d)); x = d.cross(f)*W/2; u, v = SPRAY; e = p+d*L; l = (N+UP*.45).normalized()
        s.quad([p-x, p+x, e+x, e-x], [(u+a, v+b) for a, b in ((.004, .004), (.496, .004), (.496, .496), (.004, .496))], [l*1.4+f*.5]*4)
    def around(s, blobs, n, zmin):
        """n points spread evenly over the outside of the blobs [(centre, radii), ...]: position, outward normal"""
        out = []; A = [(r[0]*r[1]+r[0]*r[2]+r[1]*r[2]) for c, r in blobs]
        for (c, r), a in zip(blobs, A):
            k = round(n*a/sum(A)*1.0); t0 = s.R.uniform(0, 6); c, r = Vector(c), Vector(r)
            for i in range(k):
                z = 1-2*(i+.5)/k; t = t0+i*GOLD; e = Vector((sqrt(1-z*z)*cos(t), sqrt(1-z*z)*sin(t), z)); p = c+Vector((e.x*r.x, e.y*r.y, e.z*r.z))
                if p.z < zmin or any(sum(((p-Vector(c2))[q]/r2[q])**2 for q in range(3)) < .8 for c2, r2 in blobs if Vector(c2) != c): continue
                out.append((p, Vector((e.x/r.x, e.y/r.y, e.z/r.z)).normalized()))
        return out
    def stem(s, pts, r):
        """a tube with the bark strip on it"""
        o = tube_along(pts, r, 4); me = o.data; i0 = len(s.v); s.v += [x.co.copy() for x in me.vertices]; c = [sum((s.v[i0+k*4+j] for j in range(4)), Vector())/4 for k in range(len(pts))]
        s.n += [(s.v[i0+i]-c[i//4]).normalized() for i in range(len(me.vertices))]; s.uv += [(.01+.48*(i//4)/(len(pts)-1), .004+(BARK/2-.01)*abs((i % 4)/2-1)) for i in range(len(me.vertices))]; s.f += [tuple(i0+k for k in p.vertices) for p in me.polygons]; bpy.data.objects.remove(o)
    def finish(s, floor=None):
        """one part, exactly this variant's size_m; floor: nothing but the stems lower than this"""
        o = mesh("Bush", s.v, s.f); me = o.data; assert len(me.polygons) == len(s.f), "a face was dropped"; me.uv_layers[0].data.foreach_set("uv", [c for l in me.loops for c in s.uv[l.vertex_index]]); part("Bush", [o])
        for x in me.vertices: x.co.z = max(0, x.co.z)
        v = np.array([x.co for x in me.vertices]); lo, hi = v.min(0), v.max(0); f = [SIZE[i]/(hi[i]-lo[i]) for i in range(3)]; me.transform(Matrix.Diagonal((*f, 1))); me.normals_split_custom_set_from_vertices([tuple(n) for n in s.n])
        print("BUILT natural %.2f x %.2f x %.2f m, scaled by %.2f %.2f %.2f; %d triangles" % (*(hi-lo), *f, sum(len(p.vertices)-2 for p in me.polygons)))
    def stems(s, n, top, r, spread, foot=.07):
        a0 = s.R.uniform(0, 6)
        for i in range(n): a = a0+2*pi*(i+s.R.uniform(-.2, .2))/n; e = top+rad(a, spread*s.R.uniform(.8, 1.1)); s.stem([rad(a, foot), rad(a, foot*1.3, e.z*.35)+Vector((top.x, top.y, 0))*.25, e], [r, r*.8, r*.45])
