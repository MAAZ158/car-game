import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
colours(rock=(122, 120, 114, "concrete"))
B = Piece("Body")
rng = np.random.default_rng(40+VARIANT)

def lump(sub, c, s):
    """a noisy icosphere, centre c, radii s; below the ground is cut flat later"""
    bm = bmesh.new()
    try: bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    except TypeError: bmesh.ops.create_icosphere(bm, subdivisions=sub, diameter=1)
    bm.verts.index_update(); v = np.array([p.co[:] for p in bm.verts]); v /= np.linalg.norm(v, axis=1)[:, None]
    f = [[p.index for p in q.verts] for q in bm.faces]; bm.free()
    a = rng.normal(size=(3, 3)); ph = rng.random(3)*6.3
    r = 1+.16*np.sin(v@a[0]*2.5+ph[0])+.09*np.sin(v@a[1]*4.5+ph[1])+.05*rng.random(len(v))
    return v*r[:, None]*np.array(s)+np.array(c), f

V = VARIANT
if V == 1: ls = [lump(3, (0, 0, -.3), (1, .85, .75)), lump(3, (.55, .2, -.2), (.55, .6, .6))]          # big boulder of two masses
elif V == 5: ls = [lump(2, (x, rng.normal()*.08, -.3), (.8, .55, h)) for x, h in zip(np.linspace(-3.2, 3.2, 8), rng.uniform(.85, 1.15, 8))]  # upright slabs
else: ls = [lump(3 if V < 4 else 2, (0, 0, -.3), (1, .85, .8))]
T, K = (.45, .2) if V == 5 else (.55, .45)                           # cliff: flat plateau tops; boulders: rounded
lo = np.min([np.maximum(v, [-9, -9, 0]).min(0) for v, f in ls], 0); hi = np.max([v.max(0) for v, f in ls], 0); top = hi[2]; hi = hi.copy(); hi[2] = T*top+(top-T*top)*K
W = np.array(SIZE)
for v, f in ls:
    v[:, 2] = np.maximum(v[:, 2], 0)                                  # flat on the ground
    t = T*top; v[:, 2] = np.where(v[:, 2] > t, t+(v[:, 2]-t)*K, v[:, 2])   # squashed, rounder top
    v = (v-(lo+hi)/2*[1, 1, 0])/(hi-lo)*W                            # footprint centred, exact size
    B.solid("rock", v.tolist(), f)
n = sum(len(f)-2 for f in B.f); assert n <= {1: 700, 2: 500, 3: 350, 4: 200, 5: 700}[V], n
finish(B)
