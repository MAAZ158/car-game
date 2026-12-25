# Short helpers for /quick props: closed pieces with many colours in one part, hidden joins made automatically. In <Prop>/build.py:
#   import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
#   from quick import *
#   colours(steel=(30, 30, 33, "metal"), wood=(140, 95, 60, "wood"), red=(170, 30, 25))      # 0..255, optional pattern (PATTERNS below); at most 16
#   B, L = Piece("Body"), Piece("Lamps")                                 # one Piece per part of prop.json
#   B.box("steel", (x0, y0, z0), (x1, y1, z1)); B.bar("wood", a, b, w, h); B.cyl("red", a, b, r, 12, r2); B.prism("steel", [(x, z), ...], y0, y1)
#   L.box(None, ...)                                                     # None: a neon part or any part whose material has no texture
#   finish(B, L)
# prop.json: the coloured parts use the material {"texture": "<Prop>_Colours.png", "colour": [1, 1, 1], "normal": 0.3, "metal": 0}.
# Pieces are closed solids. Let them overlap 1 to 3 cm where they meet; never put two faces in the same plane (they flicker). One part = one mesh.
from lib import *
import bmesh
from mathutils.bvhtree import BVHTree
NAMES, N, CELL = {}, 512, 128                                           # colour -> cell number, 4 x 4 cells
SPAN = 2.0                                                              # metres one cell covers; a larger face takes the whole cell, enlarged evenly
def _noise(s, a, b):
    """smooth tiling noise 0..1, a x b lumps per cell"""
    g = np.random.default_rng(s).random((b, a)); y, x = np.meshgrid(np.arange(CELL)*b/CELL, np.arange(CELL)*a/CELL, indexing="ij"); i, j = y.astype(int), x.astype(int); f, h = y-i, x-j
    f, h = f*f*(3-2*f), h*h*(3-2*h); q = lambda r, c: g[r % b, c % a]
    return (q(i, j)*(1-h)+q(i, j+1)*h)*(1-f)+(q(i+1, j)*(1-h)+q(i+1, j+1)*h)*f
_v, _u = np.meshgrid((np.arange(CELL)+.5)/CELL, (np.arange(CELL)+.5)/CELL, indexing="ij")
_line = lambda t, k, w: (np.abs((t*k) % 1-.5) > .5-w).astype(float)     # k lines per cell, w: half width as a part of the spacing
def _stagger(t, rows, k, w): return _line(t+((_v*rows).astype(int) % 2)*.5/k, k, w)
PATTERNS = {                                                            # name -> (brightness factor, height, roughness, metal)
    "plain": lambda s: (.97+.06*_noise(s, 4, 4), None, .6, 0),
    "metal": lambda s: (.94+.10*_noise(s, 3, 3), None, .4, .8),
    "gloss": lambda s: (np.ones((CELL, CELL)), None, .22, 0),
    "concrete": lambda s: (.86+.2*_noise(s, 5, 5)+.06*_noise(s+1, 32, 32), _noise(s+1, 32, 32), .85, 0),
    "stone": lambda s: ((.8+.3*_noise(s, 6, 6))*(1-.45*np.maximum(_line(_v, 4, .03), _stagger(_u, 4, 2, .02))), 1-np.maximum(_line(_v, 4, .05), _stagger(_u, 4, 2, .03)), .8, 0),
    "brick": lambda s: ((.8+.3*_noise(s, 9, 16))*(1-.4*np.maximum(_line(_v, 16, .08), _stagger(_u, 16, 6, .04))), 1-np.maximum(_line(_v, 16, .1), _stagger(_u, 16, 6, .05)), .85, 0),
    "wood": lambda s: (.78+.34*_noise(s, 3, 40), _noise(s, 3, 40), .65, 0),                     # grain runs along the longer side of a face
    "planks": lambda s: ((.78+.34*_noise(s, 3, 40))*(1-.6*_line(_v, 8, .05)), 1-_line(_v, 8, .08), .65, 0),
    "slats": lambda s: (.75+.4*((_v*12) % 1), (_v*12) % 1, .5, .3),
    "tiles": lambda s: ((.92+.12*_noise(s, 8, 8))*(1-.35*np.maximum(_line(_v, 8, .04), _line(_u, 8, .04))), 1-np.maximum(_line(_v, 8, .06), _line(_u, 8, .06)), .35, 0),
    "stripes": lambda s: (np.where(((_u+_v)*4) % 1 < .5, 1.0, .08), None, .55, 0),              # warning stripes: the colour and black
    "bands": lambda s: (np.ones((CELL, CELL)), None, .5, 0),                                    # the colour and white, across the piece
    "cloth": lambda s: (.88+.2*_noise(s, 48, 48), _noise(s, 48, 48), .95, 0),
}
def colours(**c):
    """writes Textures/<Prop>_Colours.png with its normal, roughness and metal maps"""
    assert len(c) <= 16, "at most 16 colours"; px, hg, ro, me = np.zeros((N, N, 3)), np.full((N, N), .5), np.full((N, N), .6), np.zeros((N, N))
    for i, (k, v) in enumerate(c.items()):
        NAMES[k] = i; y, x = divmod(i, N//CELL); s = np.s_[y*CELL:(y+1)*CELL, x*CELL:(x+1)*CELL]; pat = v[3] if len(v) > 3 else "plain"; b, h, r, m = PATTERNS[pat](i*7+3)
        px[s] = np.clip(np.array(v[:3])/255*b[..., None], 0, 1); ro[s], me[s] = r, m
        if pat == "bands": px[s] = np.where(((_u*4) % 1 < .5)[..., None], np.array(v[:3])/255, .9)
        if h is not None: hg[s] = h
    f = PROP+"_Colours.png"; maps(f, px, hg, next((d for d in P["materials"].values() if d.get("texture") == f), {}), rough=ro, metal=me)

class Piece:
    """collects the solids of one part"""
    def __init__(self, name): self.name, self.v, self.f, self.uv, self.solids = name, [], [], [], []      # solids: (first face, last face + 1)
    def pattern(self, colour, a, b):
        """uv of one face: a, b = metres along and across its longer side (building.py has its own)"""
        k = max(SPAN, max(a)-min(a), max(b)-min(b)); y, x = divmod(NAMES[colour], N//CELL); g = 2/CELL             # 2 px margin
        return [((x+g+(1-2*g)*(s-min(a))/k)*CELL/N, (y+g+(1-2*g)*(t-min(b))/k)*CELL/N) for s, t in zip(a, b)]
    def solid(self, colour, verts, faces):
        """any closed solid; normals are turned outward, every face gets the colour's cell at an even scale, its longer side along the cell"""
        bm = bmesh.new(); vs = [bm.verts.new(tuple(p)) for p in verts]; [bm.faces.new([vs[i] for i in f]) for f in faces]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.verts.index_update(); n0, f0 = len(self.v), len(self.f); self.v += [Vector(p) for p in verts]
        assert all(e.is_manifold for e in bm.edges), "%s: a solid is not closed" % self.name
        if bm.calc_volume(signed=True) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
        for f in bm.faces:
            p = [v.co.copy() for v in f.verts]; e = max((p[(i+1) % len(p)]-p[i] for i in range(len(p))), key=lambda d: d.length).normalized(); w = f.normal.cross(e)
            self.up = abs(e.z) > .7; self.f.append([n0+v.index for v in f.verts]); self.uv.append([(.5, .5)]*len(p) if colour is None else self.pattern(colour, [q.dot(e) for q in p], [q.dot(w) for q in p]))
        bm.free(); self.solids.append((f0, len(self.f)))
    def box(self, colour, lo, hi, turn=0, tilt=0):
        """axis box from corner to corner; turn: degrees round its own upright axis, tilt: degrees round its x axis (before the turn)"""
        lo, hi = Vector(map(min, lo, hi)), Vector(map(max, lo, hi)); m = (lo+hi)/2; h = (hi-lo)/2; R = Matrix.Rotation(radians(turn), 3, 'Z')@Matrix.Rotation(radians(tilt), 3, 'X')
        self.solid(colour, [m+R@Vector((h.x*a, h.y*b, h.z*c)) for c in (-1, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3), (4, 5, 6, 7)]+[(i, (i+1) % 4, (i+1) % 4+4, i+4) for i in range(4)])
    def bar(self, colour, a, b, w, h=None):
        """square bar from point a to b, w wide (level), h high"""
        a, b, h = Vector(a), Vector(b), h or w; d = (b-a).normalized(); s = d.cross((0, 0, 1)); s = s.normalized() if s.length > 1e-4 else Vector((1, 0, 0)); u = s.cross(d)
        self.solid(colour, [p+s*w/2*i+u*h/2*j for p in (a, b) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3), (4, 5, 6, 7)]+[(i, (i+1) % 4, (i+1) % 4+4, i+4) for i in range(4)])
    def cyl(self, colour, a, b, r, sides=12, r2=None):
        """round bar or cone from a to b, radius r at a and r2 at b (0 = a point)"""
        a, b, r2 = Vector(a), Vector(b), r if r2 is None else r2; d = (b-a).normalized(); s = d.orthogonal().normalized(); t = d.cross(s)
        ring = lambda c, q: [c+q*(cos(2*pi*(i+.5)/sides)*s+sin(2*pi*(i+.5)/sides)*t) for i in range(sides)]; k = range(sides)
        if r2 < 1e-6: return self.solid(colour, ring(a, r)+[b], [tuple(k)]+[(i, (i+1) % sides, sides) for i in k])
        self.solid(colour, ring(a, r)+ring(b, r2), [tuple(k), tuple(i+sides for i in k)]+[(i, (i+1) % sides, (i+1) % sides+sides, i+sides) for i in k])
    def turned(self, colour, profile, at=(0, 0, 0), sides=16):
        """round shape about an upright axis: profile [(r, z), ...] from the bottom up, first and last are closed flat (r = 0: a point)"""
        at = Vector(at); vs, rings = [], []
        for r, z in profile:
            rings.append(list(range(len(vs), len(vs)+(1 if r < 1e-6 else sides)))); vs += [at+Vector((0, 0, z))] if r < 1e-6 else [at+Vector((r*cos(2*pi*i/sides), r*sin(2*pi*i/sides), z)) for i in range(sides)]
        fs = [tuple(dict.fromkeys((p[i % len(p)], p[(i+1) % len(p)], q[(i+1) % len(q)], q[i % len(q)]))) for p, q in zip(rings, rings[1:]) for i in range(sides)]
        self.solid(colour, vs, fs+[tuple(r) for r in (rings[0], rings[-1]) if len(r) > 1])
    def prism(self, colour, outline, d0, d1, axis="y"):
        """flat outline pushed from d0 to d1 along axis; outline points: (x, z) for "y", (y, z) for "x", (x, y) for "z". Convex or not, in order"""
        put = {"y": lambda p, d: (p[0], d, p[1]), "x": lambda p, d: (d, p[0], p[1]), "z": lambda p, d: (p[0], p[1], d)}[axis]; n = len(outline); k = range(n)
        self.solid(colour, [put(p, d) for d in (d0, d1) for p in outline], [tuple(k), tuple(i+n for i in k)]+[(i, (i+1) % n, (i+1) % n+n, i+n) for i in k])
    def ring(self, colour, at, r, thick, sides=24, axis="z"):
        """round ring (square section, thick x thick) with its middle at `at`, lying across axis"""
        c = Vector(at); e = {"z": (0, 1, 2), "x": (1, 2, 0), "y": (2, 0, 1)}[axis]; vs = []
        for i in range(sides):
            for q, h in ((r-thick/2, -thick/2), (r+thick/2, -thick/2), (r+thick/2, thick/2), (r-thick/2, thick/2)):
                p = [0, 0, 0]; p[e[0]], p[e[1]], p[e[2]] = q*cos(2*pi*i/sides), q*sin(2*pi*i/sides), h; vs.append(c+Vector(p))
        self.solid(colour, vs, [(i*4+j, i*4+(j+1) % 4, ((i+1) % sides)*4+(j+1) % 4, ((i+1) % sides)*4+j) for i in range(sides) for j in range(4)])
    def mirror(self, axis="x", since=0):
        """copies every solid added since face number `since` (default: all) to the other side of x = 0 or y = 0. Get the number with len(piece.f)"""
        i = "xy".index(axis); new = self.f[since:]; uv = self.uv[since:]; m = {}; by = len(new); self.solids += [(a+by, b+by) for a, b in self.solids if a >= since]
        for f, u in zip(new, uv):
            for v in f:
                if v not in m: m[v] = len(self.v); p = self.v[v].copy(); p[i] *= -1; self.v.append(p)
            self.f.append([m[v] for v in reversed(f)]); self.uv.append(list(reversed(u)))
    def link(self, a, b):
        """3 mm thin hidden triangle from a to the point b"""
        a, b = Vector(a), Vector(b)
        if (b-a).length < 1e-5: return
        b = b+(b-a).normalized()*.004; b.z = max(b.z, min(a.z, 0)); o = (b-a).orthogonal().normalized()*.003; n = len(self.v); self.v += [a, a+o, b]; self.f.append([n, n+1, n+2]); self.uv.append([self.uv[0][0]]*3)

class _Solid:
    def __init__(self, piece, a, b):
        self.piece = piece; self.f = [list(f) for f in piece.f[a:b]]; self.tree = BVHTree.FromPolygons(piece.v, self.f); p = [piece.v[i] for i in sorted({i for f in self.f for i in f})]
        self.p, self.c = p, sum(p, Vector())/len(p); q = np.array(p); self.lo, self.hi = q.min(0)-.011, q.max(0)+.011; self.convex = True
        for f in self.f:                                               # convex: no corner in front of any face
            n = sum(((piece.v[f[i]]-piece.v[f[0]]).cross(piece.v[f[i+1]]-piece.v[f[0]]) for i in range(1, len(f)-1)), Vector())
            if n.length > 1e-12 and max(n.normalized().dot(x-piece.v[f[0]]) for x in p) > 1e-4: self.convex = False; break
    def meet(self, o):
        """(a point where the two solids touch, True if they really cross), or None if they are over 1 cm apart"""
        if (self.lo > o.hi).any() or (o.lo > self.hi).any(): return None
        for s, t in ((self, o), (o, self)):
            for f in s.f:
                for a, b in zip(f, f[1:]+f[:1]):
                    a, b = s.piece.v[a], s.piece.v[b]; h = t.tree.ray_cast(a, (b-a).normalized(), (b-a).length)[0]
                    if h: return h, True
        d, h = min(((t.tree.find_nearest(x)[3], tuple(x)) for s, t in ((self, o), (o, self)) for x in s.p)); return (Vector(h), False) if d <= .009 else None

def join(pieces, clear=()):
    """The factory wants no loose piece in a part. Solids of one part that do not touch are tied by thin links that run INSIDE the solids of the
    whole prop (from middle to touching point to middle), so nobody sees them. No way through: STOP with what to change. clear: see-through pieces"""
    import heapq
    S = [_Solid(p, a, b) for p in pieces for a, b in p.solids]; N = {i: [] for i in range(len(S))}; made = {p.name: 0 for p in pieces}
    for i, s in enumerate(S):
        for j in range(i):
            m = s.meet(S[j])
            if m is not None: N[i].append((j, *m)); N[j].append((i, *m))
    for p in pieces:
        own = [i for i, s in enumerate(S) if s.piece is p]; done, todo = set(), set(own)
        def spread(i):                                                 # everything of this part that touches i already
            st = [i]
            while st:
                k = st.pop()
                if k in todo: todo.discard(k); done.add(k); st += [j for j, _, sure in N[k] if sure and j in todo]
        spread(own[0])
        while todo:
            D = {i: 0 for i in done}; came = {}; h = [(0, i) for i in done]; end = None
            while h:
                d, i = heapq.heappop(h)
                if d > D[i]: continue
                if i in todo: end = i; break
                for j, m, _ in N[i]:
                    if j not in todo and (not S[j].convex or S[j].piece in clear): continue
                    e = d+(m-S[i].c).length+(S[j].c-m).length
                    if e < D.get(j, 1e9): D[j] = e; came[j] = (i, m); heapq.heappush(h, (e, j))
            if end is None:
                a = S[min(todo)]; sys.exit("STOP %s: the solid round %s touches nothing that leads to the rest of its part. Let it overlap a neighbour by 1 to 3 cm, or give it its own part." % (p.name, [round(x, 2) for x in a.c]))
            i = end
            while i in came:
                k, m = came[i]
                for s in (S[k], S[i]):
                    if s.convex: p.link(s.c, m)
                made[p.name] += 1; i = k
            spread(end)
    return made

def finish(*pieces, box=None, clear=()):
    """joins, builds and checks the parts. box: keep-out boxes [((x0, y0, z0), (x1, y1, z1)), ...] in which no corner of the prop may lie (door, passage).
    clear: see-through pieces (glass), no hidden link runs through them"""
    made = join(pieces, clear)
    for p in pieces:
        for lo, hi in box or ():
            bad = [tuple(round(c, 2) for c in v) for v in p.v if all(l+1e-4 < c < h-1e-4 for l, c, h in zip(lo, v, hi))]
            if bad: sys.exit("STOP %s reaches into the free space at %s" % (p.name, bad[0]))
        o = mesh(p.name, p.v, p.f); o.data.uv_layers[0].data.foreach_set("uv", [c for u in p.uv for q in u for c in q]); part(p.name, [o]); print("BUILT", p.name, len(o.data.polygons), "faces,", made[p.name], "hidden joins")
    v = np.array([q for p in pieces for q in p.v]); print("BUILT box", (v.max(0)-v.min(0)).round(3).tolist(), "from", v.min(0).round(3).tolist(), "to", v.max(0).round(3).tolist())
