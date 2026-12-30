# Shared by Sakura_Tree_B, Maple_Tree, Pine_Tree, Cedar_Tree and Zelkova_Tree. How a tree is made:
#   pads      = where the foliage masses sit (each build.py lists them); the crown is these separate masses with gaps, never one closed shell
#   Skeleton  = a trunk, then a branch grown to every pad from the best nearby branch; thickness follows how many pads a branch feeds
#   Leaves    = sprays: one card per spray, its texture a whole twig with leaves (Art), rooted in the pad, pointing outwards, drooping
# Card faces and normals point up and out of their own pad, so a pad is lit on top and dark underneath. LOD: fewer, bigger, unbent cards.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from lib import *
import lib, math
from math import atan2, sqrt
UP = Vector((0, 0, 1)); GOLD = 2.39996
rad = lambda az, r=1, z=0: Vector((r*cos(az), r*sin(az), z))

# ---- textures
class Art:
    """paints a 2 x 2 leaf atlas at twice its size: top row = two different sprays, bottom row = the same two darker (inside and underneath)"""
    def __init__(s, seed, bg, size=1024, shadow=(1, 1, 1)):
        s.n = size*2; s.g = np.random.RandomState(seed); s.c = np.zeros((s.n//2, s.n, 4)); s.c[..., :3] = bg; s.bg = np.array(bg); s.h = np.zeros((s.n//2, s.n)); s.t = 0; s.shadow = np.array(shadow)
    def win(s, x, y, r):
        """pixels of tile s.t within r of (x, y), both in tile units (0..1, base of the spray at the bottom middle)"""
        m = s.n//2; a, b = int(max(4, (y-r)*m)), int(min(m-4, (y+r)*m+1)); c, d = int(max(4, (x-r)*m)), int(min(m-4, (x+r)*m+1))
        if a >= b or c >= d: return None
        w = (slice(a, b), slice(c+s.t*m, d+s.t*m)); yy, xx = np.mgrid[a:b, c:d]; return w, (xx+.5)/m-x, (yy+.5)/m-y
    def blade(s, x, y, a, L, W, col, tip=None, p=1., vein=.12, h=.5, notch=0):
        """one leaf, petal, lobe or needle: L long from (x, y) along angle a, W half width; p < 1 = widest near the base, > 1 = near the tip"""
        q = s.win(x+L/2*cos(a), y+L/2*sin(a), L/2+W)
        if q is None: return
        w, dx, dy = q; dx = dx+L/2*cos(a); dy = dy+L/2*sin(a); u, v = (dx*cos(a)+dy*sin(a))/L, (dy*cos(a)-dx*sin(a))/W
        k = np.sin(pi*np.clip(u, 0, 1)**p)**.8; m = (u > 0)&(u < 1-notch*(1-np.abs(v)))&(np.abs(v) < k)
        if not m.any(): return
        u, v, k = u[m], v[m], k[m]; col = np.array(col); tip = col if tip is None else np.array(tip)
        c = (col+(tip-col)*u[:, None])*(1+.07*np.sign(v)-vein*np.exp(-(v/.13)**2))[:, None]
        s.c[w][m] = np.concatenate([np.clip(c, 0, 1), np.ones((m.sum(), 1))], 1); s.h[w][m] = h+(1-h)*(1-np.abs(v/k)**2)
    def twig(s, x, y, a, L, w, col, bend=0, n=8):
        """a thin bent stroke; returns its points [(x, y, angle)]"""
        out = [(x, y, a)]
        for i in range(n):
            x1, y1 = x+L/n*cos(a), y+L/n*sin(a); q = s.win((x+x1)/2, (y+y1)/2, L/n/2+w)
            if q:
                W, dx, dy = q; u, v = dx*cos(a)+dy*sin(a), dy*cos(a)-dx*sin(a); r = w*(1-.6*i/n); m = (np.abs(u) < L/n/2+r*.6)&(np.abs(v) < r)
                s.c[W][m] = (*col, 1); s.h[W][m] = .4
            x, y = x1, y1; a += bend/n; out.append((x, y, a))
        return out
    def shade(s, x, y, r, k=.35):
        """soft shadow on what is already painted, under the next leaf"""
        q = s.win(x, y, 2*r)
        if q: w, dx, dy = q; s.c[w][..., :3] *= 1-k*np.exp(-(dx*dx+dy*dy)/r**2)[..., None]*s.shadow
    def save(s, name, dark=(.7, .7, .74), write_maps=True):
        def half(a): return (a[::2, ::2]+a[1::2, ::2]+a[::2, 1::2]+a[1::2, 1::2])/4
        al = s.c[..., 3:]; a = half(al); rgb = half(s.c[..., :3]*al)/np.maximum(a, 1e-6); rgb = np.where(a > .02, rgb, s.bg); h = half(s.h[..., None])[..., 0]
        px = np.vstack([np.dstack([rgb*np.array(dark), a]), np.dstack([rgb, a])]); h = np.vstack([h, h]); print("ATLAS %s: %.0f %% covered" % (name, 100*a.mean()))
        if write_maps: maps(name, px, h, next(d for d in P["materials"].values() if d.get("texture") == name))
        else: write_png(os.path.join(TEX, name), px)

def noise(n, nu, nv, seed):
    """smooth tiling noise 0..1, nu x nv cells"""
    r = np.random.RandomState(seed).rand(nv, nu); y, x = np.mgrid[0:n, 0:n]/n; x, y = x*nu, y*nv; i, j = x.astype(int), y.astype(int); f, g = x-i, y-j; f, g = f*f*(3-2*f), g*g*(3-2*g)
    a = lambda dj, di: r[(j+dj) % nv, (i+di) % nu]; return (a(0, 0)*(1-f)+a(0, 1)*f)*(1-g)+(a(1, 0)*(1-f)+a(1, 1)*f)*g
def plates(n, nu, nv, seed, wob=.02):
    """tiling cells: distance to the nearest crack (0 in the crack .. 1 mid plate) and a random tone per plate"""
    g = np.random.RandomState(seed); y, x = np.mgrid[0:n, 0:n]/n; x = x+wob*(noise(n, 9, 9, seed+1)-.5)*2; y = y+wob*(noise(n, 9, 9, seed+2)-.5)*2; d1 = np.full((n, n), 9.); d2 = d1.copy(); tone = np.zeros((n, n))
    for j in range(nv):
        for i in range(nu):
            cx, cy, t = (i+.5*(j % 2)+g.uniform(.2, .8))/nu, (j+g.uniform(.2, .8))/nv, g.rand(); dx, dy = (x-cx+.5) % 1-.5, (y-cy+.5) % 1-.5
            d = np.hypot(dx*nu, dy*nv); near = d < d1; d2 = np.where(near, d1, np.minimum(d2, d)); tone = np.where(near, t, tone); d1 = np.where(near, d, d1)
    return np.clip((d2-d1)*2.2, 0, 1), tone
def bark(name, fn, n=512):
    """fn(n) -> (height 0..1, colour low, colour high, extra tone or 1)"""
    if LOD or VARIANT > 1: return
    h, lo, hi, tone = fn(n); c = (np.array(lo)+(np.array(hi)-np.array(lo))*h[..., None])*(tone if np.isscalar(tone) else tone[..., None])
    maps(name, np.dstack([np.clip(c, 0, 1), np.ones((n, n))]), h, next(d for d in P["materials"].values() if d.get("texture") == name))
PAINT = not LOD and VARIANT == 1                                       # the textures are the same for every variant and LOD

# ---- branches
def sides(r): return (8 if r > .2 else 5 if r > .11 else 3) if LOD else (14 if r > .2 else 8 if r > .11 else 5 if r > .045 else 3)
def cut(o, k):
    """splits a tube after ring k (same surface and UVs): lower and upper piece"""
    me = o.data; uv = np.array([tuple(x.uv) for x in me.uv_layers[0].data]); v = [x.co.copy() for x in me.vertices]; out = []
    for keep in (lambda z: z < k, lambda z: z >= k):
        f = [p for p in me.polygons if keep(min(p.vertices)//o["sides"])]; used = sorted({i for p in f for i in p.vertices}); m = {i: j for j, i in enumerate(used)}
        q = mesh("half", [v[i] for i in used], [[m[i] for i in p.vertices] for p in f]); q.data.uv_layers[0].data.foreach_set("uv", np.concatenate([uv[list(p.loop_indices)].ravel() for p in f])); out.append(q)
    bpy.data.objects.remove(o); return out
class Skeleton:
    def __init__(s, pts, r, solid, flare=.5, lobes=5, seed="tree"):
        """trunk through pts with radii r; the collision is its part below height `solid`; the base widens by `flare` with `lobes` ribs"""
        s.R = seeded(seed); s.low, s.high = [], []; n = sides(r[0]); pts = [Vector(p) for p in pts]; o = tube_along(pts+[pts[-1]+(pts[-1]-pts[-2]).normalized()*r[-1]*2.2], list(r)+[r[-1]*.2], n); o["sides"] = n; ph = s.R.uniform(0, 6)
        for x in o.data.vertices:
            i = x.index//n; c = pts[min(i, len(pts)-1)]; q = x.co-c; z = max(0, x.co.z)/(3.2*r[0])
            if z < 1: x.co = c+q*(1+flare*(1-z)**2*(.55+.45*cos(lobes*atan2(q.y, q.x)+ph)))
            x.co.z = 0 if i == 0 else x.co.z
        k = max(1, next((i for i, p in enumerate(pts) if p.z > solid), len(pts))-1); a, b = cut(o, k); s.low.append(a); s.high.append(b)
        s.N = [[p, i-1, (pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]).normalized(), 0] for i, p in enumerate(pts)]; s.trunk = len(pts); s.tr = r; s.paths = []
    def roots(s, n, reach, r, h=.35):
        """surface roots: ribs running out of the base into the ground (no collision)"""
        a0 = s.R.uniform(0, 6)
        for i in range(0, n, 3 if LOD else 1):
            a = a0+2*pi*i/n+s.R.uniform(-.25, .25); L = reach*s.R.uniform(.7, 1.1); b = a+s.R.uniform(-.35, .35); c = s.N[0][0]
            o = tube_along([c+rad(a, s.tr[0]*.5, h*1.25), c+rad(a, s.tr[0]+L*.3, h*.42), c+rad((a+b)/2, s.tr[0]+L*.65, h*.12), c+rad(b, s.tr[0]+L, -.03)], [r*.7, r*.9, r*.55, r*.15], 4 if LOD else 5)
            for x in o.data.vertices: x.co.z = max(0, x.co.z)
            s.high.append(o)
    def grow(s, target, lift=.35, only=None, m=4, kink=.05, fall=.6, first=0):
        """a branch to target from the best existing node: near, inside and below it. only(node position) filters the nodes; returns the end node"""
        best = min((i for i, x in enumerate(s.N) if i >= first and (only is None or only(x[0]))), key=lambda i: (target-s.N[i][0]).length*(1.25-.45*max(-.5, (target-s.N[i][0]).normalized().dot((s.N[i][2]+UP*.4).normalized())))+max(0, s.N[i][0].z-target.z)*fall+(.4 if s.N[i][3] else 0))
        a, d = s.N[best][0], s.N[best][2]; L = (target-a).length; c = a+((d+(target-a).normalized()*1.4).normalized()*.45+UP*lift*.5)*L; path = [best]
        for i in range(1, m+1):
            t = i/m; p = (1-t)**2*a+2*(1-t)*t*c+t*t*target+(Vector([s.R.gauss(0, 1) for _ in range(3)])*kink*L if i < m else Vector()); s.N.append([p, path[-1], None, 0]); path.append(len(s.N)-1)
        for i in path[1:]: s.N[i][2] = (s.N[i][0]-s.N[s.N[i][1]][0]).normalized()
        s.paths.append(path); j = path[-1]
        while j >= 0: s.N[j][3] += 1; j = s.N[j][1]
        return path[-1]
    def flesh(s, r1, power=.5, tip=.4, cap=9):
        """branch thickness: r1 for a branch that feeds one pad, times (pads it feeds)^power"""
        for path in s.paths:
            rr = [min(cap, r1*max(1, s.N[i][3])**power)*(1-(1-tip)*(k/(len(path)-1))**1.5*(s.N[i][3] < 2)) for k, i in enumerate(path)]; rr[0] = min(rr[1]*1.12, s.tr[path[0]]*.62) if path[0] < s.trunk else rr[1]*1.12      # starts hidden inside the trunk
            if LOD: path, rr = path[::2]+path[-1:]*(len(path) % 2 == 0), rr[::2]+rr[-1:]*(len(rr) % 2 == 0)      # every other point
            s.high.append(tube_along([s.N[i][0] for i in path], rr, sides(rr[1])))
    def twigs(s, end, points, r):
        """thin branches from the node `end` into its pad"""
        a = s.N[end][0]; back = s.N[s.N[end][1]][0]
        for p in () if LOD else points: s.high.append(tube_along([back.lerp(a, .7), (a+p)/2+UP*(p-a).length*.1, p], [r, r*.7, r*.25], 3))

# ---- leaves
def facing(d, n, R, tries=2):
    """a random roll of a card about its direction d; of a few the one that turns its lit side most towards n, so that fewer backs are seen"""
    side = d.cross(UP); side = side.normalized() if side.length > .05 else Vector((1, 0, 0)); best = None
    for _ in range(tries):
        a = R.uniform(-1.57, 1.57); q = side.copy(); q.rotate(Matrix.Rotation(a, 3, d)); v = abs(q.cross(d).dot(n))
        if best is None or v > best[0]: best = (v, a)
    return best[1]
def seen(p, n):
    """where a card at p should turn its face: outwards and a little down, to somebody on the road. Turned up to the light they lay flat and were seen edge-on, as streaks"""
    o = Vector((p.x, p.y, 0)); o = o.normalized() if o.length > .1 else Vector((1, 0, 0)); return (o*1.1+Vector((n.x, n.y, 0))*.7-UP*.25).normalized()
class Leaves:
    def __init__(s, few=.46, big=1.5): s.v, s.f, s.uv, s.n, s.R, s.few, s.big = [], [], [], [], seeded("leaves"), few, big; s.tumble = 0; s.T = seeded("tumble")
    def spray(s, base, d, L, W, droop=.4, roll=0, dark=False, normal=None, bent=True):
        """one card from base along d, W wide, its outer half bent down by `droop` rad, turned by `roll` about d; normal: the direction it is lit from"""
        d = d.normalized(); side = d.cross(UP); side = side.normalized() if side.length > .05 else Vector((1, 0, 0)); side.rotate(Matrix.Rotation(roll, 3, d)); nf = side.cross(d); nn = (normal or nf).normalized()
        if nf.dot(nn) < 0: side, nf = -side, -nf
        d2 = d.copy(); d2.rotate(Matrix.Rotation(-droop, 3, side)) if d2.cross(UP).length > .01 else None
        if d2.z > d.z: d2 = d.copy(); d2.rotate(Matrix.Rotation(droop, 3, side))
        rows = [base, base+d*L*.5, base+(d+d2)*L*.5] if bent and not LOD else [base, base+(d+d2)*L*.5]
        i0, u0, v0, flip = len(s.v), .5*s.R.randint(0, 1), 0 if dark else .5, s.R.random() < .5
        for k, p in enumerate(rows):
            for e in (-1, 1): s.v.append(p+side*W/2*e); s.uv.append((u0+(.004 if (e < 0) != flip else .496), v0+.004+.492*k/(len(rows)-1))); s.n.append((nn*1.3+nf*.5).normalized())
        s.f += [(i0+2*k, i0+2*k+1, i0+2*k+3, i0+2*k+2) for k in range(len(rows)-1)]
    def pad(s, c, r, n, L, W, stick=.35, droop=.35, out=None, slope=0, span=1.75, under=.2, roll=.3, bent=True, comb=0, stray=.12):
        """a foliage mass: sprays laid like shingles on a dome of radii r = (along out, across, height) around c, tips pointing down the dome and
        sticking out of it by `stick` rad. span: how far down the dome goes (pi/2 = to its rim); slope: the mass drops towards out; under: the share of
        darker flat sprays that close it from below; comb: 0..1 turns the sprays upwards; stray: the share that sticks out of the outline"""
        R = s.R; a0 = R.uniform(0, 6); az = atan2(out.y, out.x) if out else 0; x, y = rad(az), rad(az+pi/2)
        if LOD: n = max(5, round(n*s.few)); L, W = L*(1+(s.big-1)*.55), W*s.big
        nu = round(n*under)
        for i in range(n):
            ln, wd = L*R.uniform(.75, 1.2), W*R.uniform(.8, 1.2); low = i < nu; k, m = (i, nu) if low else (i-nu, n-nu); a = a0+k*GOLD+R.uniform(-.25, .25); g = x*cos(a)+y*sin(a)
            if low:
                q = (x*cos(a)*r[0]+y*sin(a)*r[1])*sqrt((k+.5)/m)*.75; b = c+q-UP*(r[2]*.12+slope*q.dot(x)); s.spray(b-g*ln*.45, g+UP*(R.uniform(-.25, .1)-slope*max(0, g.dot(x))), ln, wd, .15, R.gauss(0, .25), True, UP+g*.3, bent); continue
            t = math.acos(1-(k+.5)/m*(1-cos(span))); q = x*cos(a)*r[0]*sin(t)+y*sin(a)*r[1]*sin(t); N = (x*cos(a)/r[0]*sin(t)+y*sin(a)/r[1]*sin(t)+UP*cos(t)/r[2]).normalized()
            d = (g*cos(t)*(r[0]+r[1])/2-UP*sin(t)*r[2]); d = d.normalized() if d.length > .01 else g; d.rotate(Matrix.Rotation(R.gauss(0, .45), 3, N))
            if comb: d = d.lerp(UP, comb).normalized(); d = (d-N*d.dot(N)*.5).normalized()
            e = stick+R.gauss(0, .18)+(.45 if R.random() < stray else 0); d = d*cos(e)+N*sin(e); b = c+q*R.uniform(.82, 1)+UP*(max(-.2, cos(t))*r[2]*R.uniform(.8, 1.05)-slope*q.dot(x))
            dr, ro, dk = droop*R.uniform(.4, 1.5), R.gauss(0, roll), R.random() < .1
            if s.tumble:                                                           # twigs of a cluster point all ways, so that they form no sheet (0 = shingles, as the older trees)
                d = (d*(1-s.tumble)+N*s.tumble*.8+Vector([s.T.gauss(0, .75*s.tumble) for _ in range(3)])).normalized(); ro = facing(d, seen(b, N), s.T, 4); b = b+Vector([s.T.gauss(0, .10) for _ in range(3)]); dk = s.T.random() < .1+.35*max(0, -d.z)
            s.spray(b-d*ln*.5, d, ln, wd, dr, ro, dk, N+UP*.35+q.normalized()*.3, bent)

def finish(sk, lv, name="Leaves", extra=(), clear=None):
    """parts Trunk, Branches and the leaves, scaled to exactly this variant's size_m; clear: no foliage lower than this (metres)"""
    o = mesh(name, lv.v, lv.f); me = o.data; me.uv_layers[0].data.foreach_set("uv", [c for l in me.loops for c in lv.uv[l.vertex_index]]); nr = [tuple(n) for n in lv.n]
    parts = [part("Trunk", sk.low), part("Branches", sk.high), part(name, [o])]+[part(k, x) for k, x in extra]
    v = np.array([x.co for q in parts for x in q.data.vertices]); lo, hi = v.min(0), v.max(0); f = [SIZE[0]/(hi[0]-lo[0]), SIZE[1]/(hi[1]-lo[1]), SIZE[2]/hi[2]]
    if clear:
        m = 4 if LOD or len(lv.v) == 4*len(lv.f) else 6; g = seeded("clear")            # a spray that hangs too low is lifted whole, each a little differently
        for i in range(0, len(me.vertices), m):
            c = [x.co for x in me.vertices[i:i+m]]; d = clear/f[2]-min(q.z for q in c)
            if d > 0: d += g.uniform(0, .4); [setattr(q, "z", q.z+d) for q in c]
    for q in parts: q.data.transform(Matrix.Diagonal((*f, 1)))
    me.normals_split_custom_set_from_vertices(nr); z = np.array([x.co.z for x in me.vertices]); tr = {q.name: sum(len(p.vertices)-2 for p in q.data.polygons) for q in parts}
    print("BUILT natural %.1f x %.1f x %.1f m, scaled by %.2f %.2f %.2f; lowest foliage %.2f m; triangles %d %s" % (*(hi-lo), *f, z.min(), sum(tr.values()), tr))
