# Sakura_Tree. Trunk (flared, S-twisting, plus the main limbs below 3 m: the only collision), Branches (4-6 wide limbs forking three times
# into kinked twigs that end inside the crown), Blossom (a full lumpy crown: an outer shell of clumps covering the envelope and a darker inner
# layer that blocks the view through; single-sided cards, DoubleSided in Roblox), Petals (ground ring).
# Variant shapes come from size_m per variant: V1 broad dome, V2 tall oval, V3 wide umbrella, V4 leaning and lopsided.
# LOD run: 40 % of the clumps with fewer, 1.7x bigger cards, two fork levels, fewer sides. Metres, trunk foot at the origin.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from lib import *
from mathutils import Quaternion
from math import atan2, tan, sqrt

# ---- textures (generated, seeded), each with a height channel for its normal and roughness maps
def window(u, v, cx, cy, r):
    n = u.shape[0]; a, b = max(0, int((cy-r)*n)-1), min(n, int((cy+r)*n)+2); c, d = max(0, int((cx-r)*n)-1), min(n, int((cx+r)*n)+2); return slice(a, b), slice(c, d)
PINKS = np.array([(.93, .42, .66), (.82, .24, .52), (1, .78, .88)])
def flower(img, h, u, v, cx, cy, R, col, rot):
    """one five-petal flower: colour, alpha, and height = a dome per petal with a dip at the centre"""
    w = window(u, v, cx, cy, R); uu, vv, px, hh = u[w], v[w], img[w], h[w]; d = np.hypot(uu-cx, vv-cy)
    edge = R*(.55+.45*np.abs(np.cos(2.5*(np.arctan2(vv-cy, uu-cx)+rot)))); p = d < edge; t = d[p]/edge[p]
    px[p] = np.concatenate([col*(.86+.14*t)[:, None], np.ones((p.sum(), 1))], 1); hh[p] = .3+.7*(1-t**2)-.55*np.exp(-(d[p]/(.25*R))**2)
    px[d < R*.2] = (.62, .12, .36, 1)                                  # dark-pink centre
def blossom(u, v):
    """2 x 2 atlas: two clumps about 80 % covered with overlapping flowers (alpha only at the scalloped edge); bottom row the same, darker"""
    g = np.random.RandomState(7); img = np.zeros(u.shape+(4,)); img[..., :3] = (.88, .4, .62); h = np.zeros(u.shape)     # pink under the transparent parts
    for cx in (.25, .75):
        inside = (np.abs(u-cx)/.2)**4+(np.abs(v-.75)/.2)**4 < 1; img[inside] = (.84, .34, .58, 1); h[inside] = .2
        for _ in range(340):
            x, y = g.uniform(-1, 1, 2)
            if x**4+y**4 > 1: continue
            flower(img, h, u, v, cx+.205*x, .75+.205*y, g.uniform(.016, .028), PINKS[g.choice(3, p=[.6, .27, .13])], g.rand()*2*pi)
    n = u.shape[0]//2; img[:n], h[:n] = img[n:], h[n:]; img[:n, :, :3] *= .72; return np.dstack([img, h])
def bark(u, v):
    """vertical grooves, tiling in u (around) and v (along): warm dark brown with variation; height = the ridges"""
    w = u+.015*np.sin(2*pi*3*v)+.01*np.sin(2*pi*(7*v+2*u))
    ridge = np.clip(sum(np.sin(2*pi*k*w+p) for k, p in ((6, .3), (11, 1.7), (19, 4.1), (31, 2.2)))/4+.5, 0, 1)
    tone = .85+.15*np.sin(2*pi*(2*v+u))*np.sin(2*pi*5*u)
    return np.dstack([np.array((.25, .16, .11))*((.6+.55*ridge)*tone)[..., None], np.ones(u.shape+(1,)), ridge])
def petals(u, v):
    """single fallen petals scattered over the ground ring, thinning out towards its edge; height = a soft dome per petal"""
    g = np.random.RandomState(11); img = np.zeros(u.shape+(4,)); img[..., :3] = (.93, .5, .7); h = np.zeros(u.shape)
    for _ in range(900):
        r, a = .5*g.rand()**.7, g.rand()*2*pi; cx, cy, R = .5+r*cos(a), .5+r*sin(a), g.uniform(.004, .007); w = window(u, v, cx, cy, 2*R)
        t = g.rand()*pi; du, dv = u[w]-cx, v[w]-cy; e = ((du*cos(t)+dv*sin(t))/R)**2+((dv*cos(t)-du*sin(t))/(.6*R))**2
        img[w][e < 1] = (*PINKS[g.randint(3)], 1); h[w][e < 1] = 1-e[e < 1]
    return np.dstack([img, h])
if not LOD: texture("Sakura_Blossom.png", 1024, blossom); texture("Sakura_Bark.png", 512, bark); texture("Sakura_Petals.png", 512, petals)

# ---- crown envelope of this variant: an ellipsoid (flatter underneath) with 6-10 big seeded lobes
WX, WY, H = SIZE; R = seeded("tree"); FORK = R.uniform(2.2, 2.8); LOWC = 3.55       # LOWC: lowest clump centre, so blossom stays >= 2.5 m
rx, ry, TOP = WX/2-.75, WY/2-.75, H-.85; Cz = LOWC+.3*(TOP-LOWC); UP, DN = TOP-Cz, Cz-LOWC+.25
lean = Vector((.8 if WX-WY > .5 else 0, 0, 0)); C = Vector((0, 0, Cz))+lean*1.2   # V4: leans and carries its crown to +X
lobes = [Vector((R.gauss(0, 1), R.gauss(0, 1), abs(R.gauss(0, 1))-.3)).normalized() for _ in range(R.randint(6, 10))]
sph = lambda az, el: Vector((cos(el)*cos(az), cos(el)*sin(az), sin(el)))
def at(d, f):
    """point of the envelope in direction d (unit, from C), at fraction f of its radius"""
    k = .86+.28*max(max(0, d.dot(l))**6 for l in lobes); return C+Vector((rx*d.x, ry*d.y, (UP if d.z > 0 else DN)*d.z))*k*f
def curve(a, c, b, n): return [(1-t)**2*a+2*(1-t)*t*c+t*t*b for t in (i/(n-1) for i in range(n))]

# ---- trunk (unchanged): S-twist, lean, root flare with lobes
side = Vector((cos(R.uniform(0, 2*pi)), sin(R.uniform(0, 2*pi)), 0)).normalized()
zs = [0, .35, 1, FORK*.6, FORK, FORK+.3] if LOD else [0, .15, .35, .6, 1, 1.5, 2, FORK, FORK+.3]
tp = [side*.1*sin(2*pi*z/FORK)*min(1, z/.6)+lean*(z/FORK)**2+Vector((0, 0, z)) for z in zs]
trunk = tube_along(tp, [.36-.18*z/(FORK+.3) for z in zs], 10 if LOD else 16)
nl, ph = R.choice((4, 5)), R.uniform(0, 2*pi)
for x in trunk.data.vertices:
    if x.co.z < .7: f = 1+.57*max(0, cos(nl*atan2(x.co.y, x.co.x)+ph))**1.5*(1-x.co.z/.7)**2; x.co.x *= f; x.co.y *= f   # r 0.35 -> 0.55 at the lobes, z = 0
low, high = [trunk], []

# ---- branches: limbs -> three fork levels (2-3 children, r about 0.7 x parent) -> twigs ending inside the crown; every segment kinked
KINK = seeded("kinks")                                                 # own stream: the LOD keeps the same tree shape
def kinked(a, b, n, out, k=.07):
    """n points from a to b, leaving a along out, with a seeded sideways kink at every inner point"""
    pts = curve(a, a+out*(b-a).length*.35, b, n); L = (b-a).length
    return [p+(Vector([KINK.gauss(0, 1) for _ in range(3)])*k*L if 0 < i < n-1 else Vector()) for i, p in enumerate(pts)]
def branch(pts, r, sides, split=False):
    """a tube; with split, the part below 3 m joins the collision (Trunk), the rest (slightly thinner, overlapping one segment) goes to Branches"""
    k = next((i for i, p in enumerate(pts) if p.z >= 3), len(pts)) if split else 0
    if k > 0: low.append(tube_along(pts[:k+1], r[:k+1], sides))
    if k < len(pts)-1: high.append(tube_along(pts[max(0, k-1):], [x*.98 for x in r[max(0, k-1):]], sides))
taper = lambda a, b, n: [a+(b-a)*j/(n-1) for j in range(n)]
LEVELS = [(.12, .09, .55, .6, .5), (.085, .065, .75, .45, .4), (.06, .03, .92, .35, .35)]   # r start, r end, envelope fraction, az spread, el spread
n0 = R.randint(4, 6); flat = set(R.sample(range(n0), R.choice((1, 2)))); a0 = R.uniform(0, 2*pi); top = tp[-2]; nodes = []
for i in range(n0):
    az = a0+2*pi*i/n0+R.uniform(-.3, .3); t = radians(R.uniform(64, 70) if i in flat else R.uniform(35, 55))     # 35-70 deg from vertical, 1-2 nearly level
    s = top-Vector((0, 0, .15)); d = Vector((sin(t)*cos(az), sin(t)*sin(az), cos(t))); e = s+d*R.uniform(.45, .6)*min(rx, ry)/sin(t)+lean*.5
    branch(kinked(s, e, 4 if LOD else 5, Vector((0, 0, 1)), .04), taper(.17, .13, 4 if LOD else 5), 6 if LOD else 10, True)
    nodes.append((e, (e-s).normalized(), az, R.uniform(-.2, .3)))
for lv, (r0, r1, f, sa, se) in enumerate(LEVELS[:2 if LOD else 3]):
    if lv < 2: count = lambda: R.choice((2, 3))
    else: T = R.randint(125, 145); per = [T//len(nodes)+(j < T % len(nodes)) for j in range(len(nodes))]; count = iter(per).__next__   # ~130 twig ends
    nxt = []
    for e, out, az, el in nodes:
        for _ in range(count()):
            az1, el1 = az+R.uniform(-sa, sa), min(1.3, max(-.55, el+R.uniform(-se*.4, se)))
            e1 = at(sph(az1, el1), f*R.uniform(.95, 1.05)); pts = kinked(e, e1, 3, out)
            high.append(tube_along(pts, taper(r0, r1, 3), 4 if lv == 2 else 6)); nxt.append((e1, (e1-pts[1]).normalized(), az1, el1))
    nodes = nxt

# ---- blossom: outer shell of clumps covering the whole envelope + a darker inner layer; small gaps only underneath
Q, K = seeded("clumps"), seeded("cards"); clumps = []
for layer, N, frac, dark in (("outer", Q.randint(155, 175), (.88, .97), False), ("inner", Q.randint(60, 80), (.6, .85), True)):
    for i in range(N):
        z = 1-2*(i+.5)/N; d = Vector((sqrt(1-z*z)*cos(i*2.39996+Q.uniform(-.15, .15)), sqrt(1-z*z)*sin(i*2.39996+Q.uniform(-.15, .15)), z))   # even spread over the sphere
        if z < (-.1 if dark else -.4) and Q.random() < .8: continue    # the underside stays open: limbs and branches show under the dome
        p = at(d.normalized(), Q.uniform(*frac)); p.z = max(p.z, LOWC+Q.uniform(0, .15)+.65*LOD)   # LOD: bigger cards, lifted
        clumps.append((p, dark, Q.uniform(.55, .8), Q.randint(0, 1)))
cards = []
for n, (c, dark, rb, tile) in enumerate(clumps):
    for _ in range(K.randint(7, 9) if LOD else K.randint(10, 16)):
        s = K.uniform(.7, 1.3)*(1.7 if LOD else 1); pos = c+Vector([K.gauss(0, 1) for _ in range(3)]).normalized()*rb*K.uniform(0, .6)
        q = Vector((0, -1, 0)).rotation_difference(((pos-C).normalized()+Vector([K.gauss(0, .5) for _ in range(3)])).normalized())@Quaternion((0, 1, 0), K.uniform(0, 2*pi))
        if LOD and n % 5 not in (0, 2): continue                       # LOD: 40 % of the clumps
        o = card(s, s); o.data.transform(Matrix.Translation((0, 0, -s/2))); o.location = pos; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q
        o.data.uv_layers[0].data.foreach_set("uv", [x*.5+off for x, off in zip((0, 0, 1, 0, 1, 1, 0, 1), (.5*tile, 0 if dark else .5)*4)]); cards.append(o)

# ---- fallen petals: flat ring on the ground
RP = min(rx, ry)+.4; ring = lathe([(RP, .02), (.45, .02)], 12 if LOD else 24)
ring.data.uv_layers[0].data.foreach_set("uv", [c for l in ring.data.loops for c in (ring.data.vertices[l.vertex_index].co.x/(2*RP)+.5, ring.data.vertices[l.vertex_index].co.y/(2*RP)+.5)])

parts = [part("Trunk", low), part("Branches", high), part("Blossom", cards), part("Petals", [ring])]
v = np.array([x.co for o in parts for x in o.data.vertices]); lo, hi = v.min(0), v.max(0)
for o in parts: o.data.transform(Matrix.Diagonal((WX/(hi[0]-lo[0]), WY/(hi[1]-lo[1]), H/hi[2], 1)))   # exactly this variant's size
b = parts[2].data; bv = np.array([x.co for x in b.vertices]); mid, half = (bv.min(0)+bv.max(0))/2, (bv.max(0)-bv.min(0))/2
b.normals_split_custom_set_from_vertices([tuple(n/np.linalg.norm(n)) for n in (bv-mid)/half**2])    # outward from the crown: it shades as one volume
print("BUILT clumps %d, twig ends %d, lowest blossom %.2f m" % (len(clumps), len(nodes), bv[:, 2].min()))
