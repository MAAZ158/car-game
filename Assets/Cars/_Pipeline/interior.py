# Fits the shared interior (library.blend) into this car's cabin; called by lowpoly.py. Seats and cockpit (dash, steering wheel, column) stay rigid:
# if they do not fit, scaled down to 75 % at most and lowered until every point has 2 cm of air. Floor, bench and the old roof lining are pulled inside vertex by vertex.
import numpy as np
from mathutils import Vector
GAP, LEAVE, SMALLEST = .02, .015, .75                                  # a piece with 1.5 cm or more already fits and is left alone; one that has to change gets 2 cm
mid = lambda p: Vector((0, max(-1.3, min(.75, p[1])), .45))            # the middle of the cabin at this length
def pieces(me):
    """loose pieces of a mesh: lists of vertex indices"""
    par = list(range(len(me.vertices)))
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for e in me.edges: a, b = map(find, e.vertices); par[a] = b
    r = {}
    for i in par: r.setdefault(find(i), [])
    for i in range(len(par)): r[find(i)].append(i)
    return list(r.values())
def room(bv, pts):
    """smallest gap to the body: outwards from the cabin's middle, up to the roof or windscreen, and sideways (negative = sticks out)"""
    g = 9
    for p in pts:
        p = Vector(p); c = mid(p); d = p-c; L = d.length
        for o, v, l in ((c, d/max(L, 1e-9), L), (Vector((p.x, p.y, c.z)), Vector((0, 0, 1)), p.z-c.z), (Vector((0, p.y, p.z)), Vector((1 if p.x > 0 else -1, 0, 0)), abs(p.x) if p.z > .1 else 0)):                      # sideways only above the floor tunnel
            h = bv.ray_cast(o, v) if l > 1e-4 else (None,)
            if h[0] is not None: g = min(g, h[3]-l)
    return g
def rigid(name, me, idx, bv, anchor, lowest):
    """smallest change that fits: scale about the anchor, then lower"""
    co = np.array([me.vertices[i].co for i in idx]); k = {i: n for n, i in enumerate(idx)}
    more = [[k[i] for i in q] for q in [e.vertices for e in me.edges]+[p.vertices for p in me.polygons] if q[0] in k]          # edge and face middles too
    pts = lambda c: np.r_[c, [c[q].mean(0) for q in more]]; a = np.array(anchor); g0 = room(bv, pts(co))
    if g0 >= LEAVE: print("LP fit", name, "as it is, %.1f cm of air" % (g0*100)); return
    for s, d in sorted(((s, d) for s in np.arange(1, SMALLEST-.01, -.05) for d in np.arange(0, lowest+.001, .01)), key=lambda q: (1-q[0])+q[1]*2):
        c = a+(co-a)*s-[0, 0, d]; g = room(bv, pts(c))
        if g >= GAP:
            for i, p in zip(idx, c): me.vertices[i].co = p
            return print("LP fit %s scaled to %.0f %%, lowered %.0f cm, %.1f cm of air (was %.1f)" % (name, s*100, d*100, g*100, g0*100))
    raise SystemExit("STOP: the %s does not fit this cabin, even at %.0f %% and %.0f cm lower (%.1f cm of air at full size)" % (name, SMALLEST*100, lowest*100, g0*100))
def fit(interior, seats, bv):
    import bmesh
    me = interior.data; quads = [i for q in pieces(me) if len(q) == 4 for i in q]
    def pull(co):
        """how far a point has to come in, and where it ends up"""
        c = mid(co); d = co-c; L = d.length; h = bv.ray_cast(c, d/L, L+.03) if L > 1e-4 else (None,)
        return (0, co) if h[0] is None else (L-max(h[3]-.03, .05), c+d/L*max(h[3]-.03, .05))
    far = max(pull(me.vertices[i].co)[0] for i in quads)
    if far > .15:                                                      # the old lining was made for another roof; doors.py lines this one anyway
        bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in quads], context='VERTS'); bm.to_mesh(me); bm.free(); print("LP fit old roof lining left out (%.0f cm off)" % (far*100))
    cock = [i for q in pieces(me) if len(q) > 4 and np.mean([me.vertices[i].co.y for i in q]) > .4 for i in q]; s = seats.data
    for side, n in ((-1, "left"), (1, "right")):
        idx = [v.index for v in s.vertices if v.co.x*side > 0]; x = np.mean([s.vertices[i].co.x for i in idx]); rigid(n+" seat", s, idx, bv, (x, 0, min(s.vertices[i].co.z for i in idx)), .05)
    rigid("dash and steering wheel", me, cock, bv, (0, .47, .38), .15); skip = set(cock); mv = 0
    for v in me.vertices:
        if v.index in skip: continue
        d, p = pull(v.co.copy())
        if p != v.co: v.co = p; mv += 1
    print("LP Interior pulled in", mv, "of", len(me.vertices))
