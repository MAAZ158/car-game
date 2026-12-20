# Sakura_Tree. Trunk (flared, S-twisting, plus the main limbs below 3 m: the only collision), Branches (limbs above 3 m, forking twice,
# r 0.18 -> 0.04), Blossom (25-40 clusters at the branch tips: balls of two-sided cards facing out, gaps between them), Petals (ground ring).
# Variant shapes come from size_m per variant: V1 broad dome, V2 tall oval, V3 wide umbrella, V4 leaning and lopsided.
# LOD run: half the clusters, cards 1.6x bigger and fewer, branches 6 sides, no last fork. Metres, trunk foot at the origin.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from lib import *
from mathutils import Quaternion
from math import atan2, tan

# ---- textures (generated, seeded)
def window(u, v, cx, cy, r):
    n = u.shape[0]; a, b = max(0, int((cy-r)*n)-1), min(n, int((cy+r)*n)+2); c, d = max(0, int((cx-r)*n)-1), min(n, int((cx+r)*n)+2); return slice(a, b), slice(c, d)
def blossom(u, v):
    """2 x 2 atlas: two dense flower clumps (top row) and the same two darker (bottom row, for inner clusters)"""
    g = np.random.RandomState(7); img = np.zeros(u.shape+(4,)); img[..., :3] = (.9, .45, .66)        # pink under the transparent parts: no dark fringe
    pinks = np.array([(.93, .42, .66), (.82, .24, .52), (1, .78, .88)])
    for ox in (.25, .75):
        for _ in range(190):
            r, a = .21*g.rand()**.5, g.rand()*2*pi; cx, cy, R = ox+r*cos(a), .75+r*sin(a), g.uniform(.016, .027); w = window(u, v, cx, cy, R)
            uu, vv, px = u[w], v[w], img[w]; d = np.hypot(uu-cx, vv-cy); th = np.arctan2(vv-cy, uu-cx)+g.rand()*2*pi
            petal = d < R*(.55+.45*np.abs(np.cos(2.5*th))); col = pinks[g.choice(3, p=[.6, .27, .13])]
            px[petal] = np.concatenate([col*(.86+.14*np.clip(d[petal]/R, 0, 1))[:, None], np.ones((petal.sum(), 1))], 1)
            px[d < R*.2] = (.62, .12, .36, 1)                          # dark-pink centre
    h = u.shape[0]//2; img[:h] = img[h:]; img[:h, :, :3] *= .72; return img
def bark(u, v):
    """vertical grooves, tiling in u (around) and v (along): warm dark brown with variation"""
    w = u+.015*np.sin(2*pi*3*v)+.01*np.sin(2*pi*(7*v+2*u))
    ridge = sum(np.sin(2*pi*k*w+p) for k, p in ((6, .3), (11, 1.7), (19, 4.1), (31, 2.2)))/4
    tone = .85+.15*np.sin(2*pi*(2*v+u))*np.sin(2*pi*5*u)
    return np.dstack([np.array((.25, .16, .11))*((.6+.55*np.clip(ridge+.5, 0, 1))*tone)[..., None], np.ones(u.shape+(1,))])
def petals(u, v):
    """single fallen petals scattered over the ground ring, thinning out towards its edge"""
    g = np.random.RandomState(11); img = np.zeros(u.shape+(4,)); img[..., :3] = (.93, .5, .7)
    for _ in range(900):
        r, a = .5*g.rand()**.7, g.rand()*2*pi; cx, cy, R = .5+r*cos(a), .5+r*sin(a), g.uniform(.004, .007); w = window(u, v, cx, cy, 2*R)
        t = g.rand()*pi; du, dv = u[w]-cx, v[w]-cy; e = ((du*cos(t)+dv*sin(t))/R)**2+((dv*cos(t)-du*sin(t))/(.6*R))**2
        img[w][e < 1] = (*[(.93, .42, .66), (1, .78, .88), (.82, .24, .52)][g.randint(3)], 1)
    return img
if not LOD: texture("Sakura_Blossom.png", 1024, blossom); texture("Sakura_Bark.png", 512, bark); texture("Sakura_Petals.png", 512, petals)

# ---- shape of this variant
WX, WY, H = SIZE; R = seeded("tree"); FORK = R.uniform(2.2, 2.8); TALL = H/max(WX, WY)
el_lo, el_hi = (-.5, 1.4) if TALL < 1.4 else (-.35, 1.5)              # canopy shell elevations the branch tips reach
if WX >= H: el_lo, el_hi = -.3, .85                                    # umbrella: wide and flat
rx, ry = WX/2-.8, WY/2-.8; rz = (H-.8-3.1)/(sin(el_hi)+sin(-el_lo)); C = Vector((0, 0, 3.1+rz*sin(-el_lo)))
lean = Vector((.8 if WX-WY > .5 else 0, 0, 0)); C += lean*1.2              # V4: leans and carries its crown to +X
shell = lambda az, el, f: C+Vector((rx*cos(el)*cos(az), ry*cos(el)*sin(az), rz*sin(el)))*f
def curve(a, c, b, n): return [(1-t)**2*a+2*(1-t)*t*c+t*t*b for t in (i/(n-1) for i in range(n))]

# ---- trunk: S-twist, lean, root flare with lobes
side = Vector((cos(R.uniform(0, 2*pi)), sin(R.uniform(0, 2*pi)), 0)).normalized()
zs = [0, .35, 1, FORK*.6, FORK, FORK+.3] if LOD else [0, .15, .35, .6, 1, 1.5, 2, FORK, FORK+.3]
tp = [side*.1*sin(2*pi*z/FORK)*min(1, z/.6)+lean*(z/FORK)**2+Vector((0, 0, z)) for z in zs]
trunk = tube_along(tp, [.36-.18*z/(FORK+.3) for z in zs], 10 if LOD else 16)
lobes, ph = R.choice((4, 5)), R.uniform(0, 2*pi)
for x in trunk.data.vertices:
    if x.co.z < .7: f = 1+.57*max(0, cos(lobes*atan2(x.co.y, x.co.x)+ph))**1.5*(1-x.co.z/.7)**2; x.co.x *= f; x.co.y *= f   # r 0.35 -> 0.55 at the lobes, z = 0
low, high, tips, inner = [trunk], [], [], []
top = tp[-2]
def branch(pts, r, sides, split):
    """a tube; with split, the part below 3 m joins the collision (Trunk), the rest (slightly thinner, overlapping one segment) goes to Branches"""
    k = next((i for i, p in enumerate(pts) if p.z >= 3), len(pts)) if split else 0
    if k > 0: low.append(tube_along(pts[:k+1], r[:k+1], sides))
    if k < len(pts)-1: high.append(tube_along(pts[max(0, k-1):], [x*.98 for x in r[max(0, k-1):]], sides))
n0 = R.randint(3, 5); a0 = R.uniform(0, 2*pi)
for i in range(n0):
    az = a0+2*pi*i/n0+R.uniform(-.3, .3); out = Vector((cos(az), sin(az), 0)); s = top-Vector((0, 0, .15))
    t = radians(R.uniform(32, 52)); h = R.uniform(.5, .62)*min(rx, ry); e = s+out*h+Vector((0, 0, h/tan(t)))+lean*.5      # 30-55 deg from vertical
    branch(curve(s, s+Vector((0, 0, .5))+(e-s)*.2, e, 4 if LOD else 6), [.18-.07*j/(3 if LOD else 5) for j in range(4 if LOD else 6)], 6 if LOD else 8, True)
    for _ in range(R.choice((2, 2, 3))):
        az1 = az+R.uniform(-.65, .65); e1 = shell(az1, R.uniform(el_lo*.4, el_hi*.6), R.uniform(.68, .8)); inner.append(e1)
        p1 = curve(e, e+(e-s).normalized()*.5, e1, 3 if LOD else 5); high.append(tube_along(p1, [.11-.04*j/(len(p1)-1) for j in range(len(p1))], 6))
        for _ in range(R.choice((2, 2, 3))):
            e2 = shell(az1+R.uniform(-.5, .5), R.uniform(el_lo, el_hi), R.uniform(.88, 1)); tips.append((e2, e1))
            if not LOD: high.append(tube_along(curve(e1, e1+(e1-e).normalized()*.4, e2, 4), [.07, .06, .05, .04], 5))

# ---- blossom clusters at the tips (outer) and at the first forks (inner, darker)
Q = seeded("clusters"); spots = [(p, False) for p, _ in tips]; Q.shuffle(spots); spots = spots[:30]
spots += [(p, True) for p in inner][:40-len(spots)]
while len(spots) < 25: e2, e1 = tips[len(spots) % len(tips)]; spots.append((e1.lerp(e2, .6), False))
K = seeded("cards"); cards = []
for n, (c, dark) in enumerate(spots):
    rb, tile = Q.uniform(.4, .8), Q.randint(0, 1)
    if LOD and n % 2: continue
    for _ in range(K.randint(6, 8) if LOD else K.randint(8, 14)):
        d = Vector([K.gauss(0, 1) for _ in range(3)]).normalized(); s = rb*K.uniform(.9, 1.3)*(1.6 if LOD else 1)
        q = Vector((0, -1, 0)).rotation_difference(d)@Quaternion((0, 1, 0), K.uniform(0, 2*pi))     # facing out of the cluster, random roll
        for back in (0, 1):                                            # the same plane facing both ways (Roblox draws one side)
            o = card(s, s); o.data.transform(Matrix.Translation((0, 0, -s/2))); o.location = c+d*rb*K.uniform(.3, .8)
            o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q@Quaternion((0, 0, 1), pi*back)
            o.data.uv_layers[0].data.foreach_set("uv", [x*.5+off for x, off in zip((0, 0, 1, 0, 1, 1, 0, 1), (.5*tile, 0 if dark else .5)*4)])
            cards.append(o)

# ---- fallen petals: flat ring on the ground
RP = min(rx, ry)+.4; ring = lathe([(RP, .02), (.45, .02)], 12 if LOD else 24)
ring.data.uv_layers[0].data.foreach_set("uv", [c for l in ring.data.loops for c in (ring.data.vertices[l.vertex_index].co.x/(2*RP)+.5, ring.data.vertices[l.vertex_index].co.y/(2*RP)+.5)])

parts = [part("Trunk", low), part("Branches", high), part("Blossom", cards), part("Petals", [ring])]
v = np.array([x.co for o in parts for x in o.data.vertices]); lo, hi = v.min(0), v.max(0)
for o in parts: o.data.transform(Matrix.Diagonal((WX/(hi[0]-lo[0]), WY/(hi[1]-lo[1]), H/hi[2], 1)))   # exactly this variant's size
b = parts[2].data; bv = np.array([x.co for x in b.vertices]); mid, half = (bv.min(0)+bv.max(0))/2, (bv.max(0)-bv.min(0))/2
b.normals_split_custom_set_from_vertices([tuple(n/np.linalg.norm(n)) for n in (bv-mid)/half**2])    # outward from the canopy: it shades as one volume
