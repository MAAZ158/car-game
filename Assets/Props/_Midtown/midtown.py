# Midtown towers (sizes and rules: MIDTOWN_BUILDINGS.md): the shared Mid_Sheet and a rounded glass shell. Furniture and Room_Sheet come from _Building/building.py.
# In Mid_<Name>/build.py:  sys.path.insert(0, <.../_Midtown>); from midtown import *
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Building"))
from building import *
from building import _marble, _brushed
BAYS, FH = 16, 144                                                      # one glass strip = 16 windows side by side, one floor high

def _glass(lit, tone, seed):
    """one floor of 16 windows. lit: {bay: "warm" or "cool"}: only light behind the glass, no furniture (Maaz); tone: dark and light blue of the glass -> colour, glow, roughness"""
    r = np.random.RandomState(seed); w = G//BAYS; v = (np.arange(FH)/FH)[:, None]; x = (np.arange(w)/w)[None, :]; c, e, ro = np.zeros((FH, G, 3)), np.full((FH, G), .07), np.full((FH, G), .12)
    up = lambda a, b: np.clip((v-a)/(b-a), 0, 1)
    for i in range(BAYS):
        s = np.s_[:, i*w:(i+1)*w]; a = r.uniform(.1, .7); t = .26+.24*v+.24*r.uniform()+.55*np.exp(-((x-a)/.13)**2)*r.uniform(.3, 1); g = np.array(tone[0])*(1-t[..., None])+np.array(tone[1])*t[..., None]      # blue glass with soft upright reflections
        c[s] = g
        if i in lit:
            warm = lit[i] == "warm"; edge = 1-(.35*(1-x) if (i-1) % BAYS not in lit else 0)-(.35*x if (i+1) % BAYS not in lit else 0)              # a lit room fades at its ends
            glow = up(.02, .42)*(1-.35*up(.90, .97))*edge*r.uniform(.82, 1); b = np.clip(.74*glow, 0, 1)                                         # soft light, darker towards the floor
            for z, k in ((.82, .55), (.66, .30)): b = b+k*np.exp(-((v-z)/.022)**2)*edge+k*.35*np.exp(-((v-z)/.08)**2)*edge                        # two rows of ceiling lights
            b = np.clip(b, 0, 1)*np.ones((1, w)); hot = np.clip((b-.72)/.28, 0, 1)[..., None]; k = np.clip(b*1.5, 0, 1)[..., None]
            col = np.array((1, .765, .47) if warm else (.45, .62, .85))*(1-hot)+np.array((1, .92, .74) if warm else (.80, .90, 1))*hot
            c[s] = g*(1-k)+col*(.45+.55*b[..., None])*k; e[s] = .07+(.88 if warm else .55)*b; ro[s] = .2
        c[:, i*w:i*w+2] *= .5; c[:, (i+1)*w-2:(i+1)*w] *= .5
    return c, e, ro
def mid_sheet():
    """Mid_Sheet: the same file for every tower. Never change it once a tower is finished"""
    s = Sheet("Mid_Sheet"); dark, pale = ((.016, .034, .078), (.125, .225, .385)), ((.10, .17, .26), (.42, .56, .70)); run = lambda **k: {i: n for n, l in k.items() for i in l}
    for key, lit, tone, seed in (("floor_a", run(warm=(3, 4, 5, 6), cool=(12,)), dark, 1), ("floor_b", run(warm=(1, 2, 8, 9, 10)), dark, 2), ("floor_c", run(cool=(5, 6), warm=(11, 12, 13)), dark, 3), ("floor_pale", run(warm=(2, 3, 4, 12, 13), cool=(9,)), pale, 4)):
        c, e, r = _glass(lit, tone, seed); s.strip(key, FH, 22., c, r, .25, glow=e)
    y, x = np.mgrid[0:160, 0:G]; joint = ((x % 128) < 2) | (y < 2)
    s.strip("wall", 160, 11., _marble(G, 160, (.85, .805, .735), (.66, .60, .52), 5, 33, .12)*np.where(joint, .62, 1)[..., None], .55, height=np.where(joint, .2, .6), glow=.07)      # pale stone, slabs 1.4 x 1.7 m
    s.strip("alu", 64, 6., _brushed(G, 64, (.66, .69, .73), 7), .30, .7, glow=.06); s.strip("roof", 96, 8., (.20+.03*soft(G, 96, 40, 5, 3))[..., None]*np.array((.95, .98, 1.05)), .85)
    for k, c, r, m, g in (("frame", (34, 36, 41), .35, .5, .03), ("steel", (120, 126, 134), .3, .7, .05), ("deck", (206, 208, 208), .6, 0, .08), ("rail", (120, 160, 190), .1, 0, .10),
                          ("pad", (62, 66, 72), .8, 0, .03), ("mark", (214, 216, 214), .6, 0, .15), ("warm", (255, 205, 135), .4, 0, .9), ("cool", (150, 195, 235), .4, 0, .8), ("bronze", (120, 92, 62), .35, .5, .1)): s.flat(k, c, r, m, g)
    s.write(.3)

class Shell(Part):
    """a Part that also takes open skins, so no hidden face is ever made"""
    def skin(self, faces):
        """faces: (corner points anticlockwise seen from outside, uvs); all of them together count as one solid"""
        a = len(self.f)
        for p, uv in faces: n = len(self.v); self.v += [Vector(q) for q in p]; self.f.append(list(range(n, n+len(p)))); self.uv.append(uv)
        self.solids.append((a, len(self.f)))
    def uvs(self, colour, a, b): self.up = False; return [(.5, .5)]*len(a) if colour is None else self.pattern(colour, a, b)
    def loft(self, colour, path, profile, cap=None, closed=True):
        """band round the building. path(o): outline o metres in front of the glass; profile: [(o, z), ...] from the bottom up; cap: colour of a flat top"""
        L, out = [path(o) for o, _ in profile], []; n = len(L[0]); s = [0]
        for i in range(n): s.append(s[-1]+(Vector(L[0][(i+1) % n])-Vector(L[0][i])).length)
        for (p, (o0, z0)), (q, (o1, z1)) in zip(zip(L, profile), zip(L[1:], profile[1:])):
            h = ((o1-o0)**2+(z1-z0)**2)**.5
            for i in range(n if closed else n-1): j = (i+1) % n; out.append(([(*p[i], z0), (*p[j], z0), (*q[j], z1), (*q[i], z1)], self.uvs(colour, [s[i], s[i+1], s[i+1], s[i]], [0, 0, h, h])))
        if cap: p = L[-1]; out.append(([(*c, profile[-1][1]) for c in p], self.uvs(cap, [c[0] for c in p], [c[1] for c in p])))
        self.skin(out)
    def block(self, colour, lo, hi, skip="b"):
        """axis box without the sides named in skip: l r (x), f k (front, back), b t (bottom, top)"""
        (x0, y0, z0), (x1, y1, z1) = lo, hi; F = {"f": ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)), "k": ((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)), "r": ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)),
             "l": ((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)), "t": ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), "b": ((x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0))}
        def uv(p): d, e = Vector(p[1])-Vector(p[0]), Vector(p[3])-Vector(p[0]); a, b = d.length, e.length; return self.uvs(colour, [0, a, a, 0], [0, 0, b, b]) if a >= b or colour == "wall" else self.uvs(colour, [0, 0, b, b], [0, a, a, 0])
        self.skin([(p, uv(p)) for k, p in F.items() if k not in skip])
    def glass(self, path, bays, z0, floor, count, strips, seed):
        """window floors from z0 up. bays: how many windows each side of the outline has"""
        r = np.random.RandomState(seed); p = path(0); n = len(p); out = []
        for f in range(count):
            _, _, y, _, h, _ = REG[strips[f % len(strips)]]; u = int(r.randint(BAYS)); lo, hi = (y+1)/G, (y+h-1)/G; a, b = z0+f*floor, z0+(f+1)*floor
            for i in range(n): q, s = p[i], p[(i+1) % n]; out.append(([(*q, a), (*s, a), (*s, b), (*q, b)], [(u/BAYS, lo), ((u+bays[i])/BAYS, lo), ((u+bays[i])/BAYS, hi), (u/BAYS, hi)])); u += bays[i]
        self.skin(out)
    def mullions(self, path, bays, z0, z1, w=.07, d=.08, colour="frame"):
        """upright bars between the windows, two faces each"""
        p = path(0); n = len(p); C = Vector((sum(q[0] for q in p)/n, sum(q[1] for q in p)/n))
        for i in range(n):
            a, b = Vector(p[i]), Vector(p[(i+1) % n]); t = (b-a).normalized()
            for k in range(bays[i]):
                c = a+(b-a)*k/bays[i]; m = t if k else (t+(a-Vector(p[i-1])).normalized()).normalized(); o = Vector((m.y, -m.x)); l, f, e = c-m*w/2-o*.01, c+o*d, c+m*w/2-o*.01
                self.skin([([(*l, z0), (*f, z0), (*f, z1), (*l, z1)], self.uvs(colour, [0, 1, 1, 0], [0, 0, 1, 1])), ([(*f, z0), (*e, z0), (*e, z1), (*f, z1)], self.uvs(colour, [0, 1, 1, 0], [0, 0, 1, 1]))])

def rounded(w, d, r, n=4):
    """path(o) of a rectangle with round corners (half width w, half depth d, radius r, n pieces a corner), anticlockwise from the front left; the straight sides are pieces 0, n+1, 2n+2, 3n+3"""
    def path(o=0):
        out = []
        for cx, cy, a0 in ((w-r, -d+r, -pi/2), (w-r, d-r, 0), (-w+r, d-r, pi/2), (-w+r, -d+r, pi)): out += [(cx+(r+o)*cos(a), cy+(r+o)*sin(a)) for a in np.linspace(a0, a0+pi/2, n+1)]
        return [out[-1]]+out[:-1]
    return path
def ring(piece, path, z, o=.22, h=.68): piece.loft("alu", path, [(-.02, z-h/2), (o, z-h/2+.14), (o, z+h/2-.14), (-.02, z+h/2)])
def floor_line(piece, path, z, o=.07, h=.14): piece.loft("alu", path, [(-.01, z-h/2), (o, z+h/2)])      # one sloping face: seen from below only
def glow_line(piece, path, z, o=.05, h=.09): piece.loft(None, path, [(o, z-h), (o, z)])

class Tower:
    """the parts of a tower; room() gives furniture helpers for the lobby"""
    def __init__(self): mid_sheet(); inside(); self.body, self.rooms, self.light = Shell("Body"), Shell("Rooms"), Shell("Trim_Light")
    def room(self, x0, x1, y0, y1, z0, z1): return Room(self, 0, x0, x1, y0, y1, z0, z1, 0)
    def finish(self, floor=.05, *more):
        """leaves out the undersides of the furniture and builds"""
        R = self.rooms; f2, u2, s2 = [], [], []
        for a, b in R.solids:
            n = len(f2)
            for i in range(a, b):
                p = [R.v[j] for j in R.f[i]]; q = (p[1]-p[0]).cross(p[2]-p[0]).normalized()
                if not (q.z < -.9 and max(c.z for c in p) < floor+.03): f2.append(R.f[i]); u2.append(R.uv[i])
            if len(f2) > n: s2.append((n, len(f2)))
        used = sorted({i for g in f2 for i in g}); new = {i: k for k, i in enumerate(used)}; R.v = [R.v[i] for i in used]; R.f, R.uv, R.solids = [[new[i] for i in g] for g in f2], u2, s2
        finish(self.body, R, self.light, *more)
# Names of Mid_Sheet must not be used in Room_Sheet too (silver, black, white ...): both share one list, the later one wins.
