# Tekko Yard (sizes and rules: TEKKO_BUILDINGS.md): the shared Tekko_Sheet and helpers for factory shapes. Real rooms (12, 16): furniture and Room_Sheet come from _Building/building.py.
# In Tekko_<Name>/build.py:  sys.path.insert(0, <.../_Tekko>); from tekko import *; tekko_sheet(); B = Plant("Body")
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Midtown"))
from midtown import *
import quick
W10, PANE, PANES = 10., .90, 16                                         # metres one strip covers sideways; one window pane is .90 m, 16 panes a strip

def tekko_sheet():
    """Tekko_Sheet: the same file for every model. Never change it once a model is finished"""
    s = Sheet("Tekko_Sheet"); X = lambda h: np.mgrid[0:h, 0:G]; n = lambda h, a, b, k: soft(G, h, a, b, k); C = lambda c: np.array(c)[None, None, :]
    def pool(h, k):                                                     # light of a lamp under the top edge, in the middle of the strip
        y, x = X(h); v, u = y/h, (x-G/2)/G*W10; w = .45+1.25*(1-v); return np.clip(k*np.exp(-(u/w)**2)*np.exp(-((v-.80)/.42)**2)*(v < .97), 0, 1)
    def lit(c, p, tint): k = p[..., None]; return c*(1+1.1*k)+(.12+.75*c[..., :1])*k**1.2*C(tint)
    def ribs(h, period, deep):                                          # upright ribs: light on one flank, shade on the other
        x = X(h)[1] % period/period; return 1+deep*np.sin(2*pi*x)-deep*.9*(x > .88), np.where((x > .18) & (x < .62), .8, .3)
    def rust(h, k):
        y, x = X(h); v = y/h; r, hh = ribs(h, 32, .20); tone = np.random.RandomState(k).rand(G//128)[(x//128) % (G//128)]; st = .55*n(h, 150, 2, k)+.45*n(h, 60, 3, k+1)
        c = C((.375, .135, .100))*(.74+.34*tone[..., None]*.55+.42*st[..., None]); g = np.clip((n(h, 90, 2, k+2)*.7+n(h, 24, 3, k+3)*.5-.66)*3, 0, 1)[..., None]; c = c*(1-.55*g)+C((.27, .225, .205))*.55*g      # bare grey where the paint is gone
        o = np.clip((n(h, 110, 3, k+4)*.6+n(h, 30, 6, k+5)*.6-.80)*4, 0, 1)[..., None]; c = c*(1-.6*o)+C((.50, .235, .105))*.6*o                                       # orange rust runs
        c = c*r[..., None]*(1-.32*np.exp(-v/.10)-.28*np.exp(-(1-v)/.06))[..., None]; return np.where(((x % 128) < 3)[..., None], c*.5, c), hh
    def panel(h, k):                                                    # weathered grey sheet, seams every 1.25 m and two level ones
        y, x = X(h); v = y/h; st = .5*n(h, 120, 2, k)+.5*n(h, 30, 4, k+1); c = C((.400, .345, .295))*(.62+.62*st[..., None]); o = np.clip((n(h, 80, 3, k+2)*.6+n(h, 22, 4, k+3)*.6-.76)*3.5, 0, 1)[..., None]
        c = c*(1-.5*o)+C((.40, .22, .13))*.5*o; r, hh = ribs(h, 64, .05); seam = ((x % 128) < 4) | (np.abs(v-.36) < .014) | (np.abs(v-.72) < .014); c = c*r[..., None]*(1-.40*np.exp(-v/.08)-.25*np.exp(-(1-v)/.06))[..., None]; return np.where(seam[..., None], c*.42, c), np.where(seam, .1, hh)
    H = 128; c, hh = rust(H, 11); p = pool(H, 1.); s.strip("rust", H, W10, c, .8, .1, hh, .05); s.strip("rust_lamp", H, W10, lit(c, p, (1.05, .98, .22)), .8, .1, hh, .05+.75*p)
    H = 88; c, hh = panel(H, 31); p = pool(H, 1.); s.strip("sheet", H, W10, c, .75, .1, hh, .05); s.strip("sheet_lamp", H, W10, lit(c, p, (1.05, .64, .16)), .75, .1, hh, .05+.75*p)
    r, hh = ribs(H, 40, .16); y, x = X(H); s.strip("roofing", H, W10, C((.150, .152, .165))*(r*(.72+.55*n(H, 70, 3, 51)))[..., None]*np.where((x % 256) < 4, .5, 1)[..., None], .75, .2, hh, .04)
    c, hh = panel(H, 61); v = X(H)[0]/H; f = np.clip(1.25*np.exp(-v/(.10+.34*n(H, 26, 2, 62)**1.6)), 0, 1); k = f[..., None]                                          # wall behind the glowing metal: fire light from below
    s.strip("firewall", H, W10, np.clip(c*C((.95, .84, .76))*(1+1.6*k*C((1, .55, .2)))+k**1.3*C((1., .40, .07))+k**4*C((.2, .42, .20)), 0, 1), .8, 0, hh, .05+.95*f)
    H = 104; y, x = X(H); c = C((.41, .395, .37))*(.66+.34*n(H, 40, 5, 71)+.26*n(H, 130, 2, 72)+.10*n(H, 256, 40, 73))[..., None]*(1-.35*np.exp(-(y/H)/.12))[..., None]; j = ((x % 256) < 3) | (np.abs(y/H-.5) < .010); s.strip("concrete", H, W10, np.where(j[..., None], c*.55, c), .9, 0, np.where(j, .2, .6), .05)
    def panes(h, on, k):
        y, x = X(h); w = G//PANES; r = np.random.RandomState(k); a = r.uniform(.78, 1, (2, PANES))[np.clip(2*y//h, 0, 1), x//w]; m = .50*n(h, 90, 3, k)+.5*n(h, 20, 3, k+1); fx, fy = (x % w), (y % (h//2)); b = (fx < 4) | (fx >= w-3) | (fy < 3) | (fy >= h//2-2) | (np.abs(fx-w//2) < 1.5)
        q = a*(.62+.62*m); c = (C((1., .675, .295))*q[..., None]+C((.12, .30, .30))*np.clip(q-.82, 0, 1)[..., None]*3) if on else C((.10, .115, .13))*(.7+.9*m*a)[..., None]
        return np.where(b[..., None], C((.105, .080, .065)), np.clip(c, 0, 1)), np.where(b, .05, np.clip(q, 0, 1) if on else .05), np.where(b, .9, .2)
    c, g, hh = panes(72, 1, 81); s.strip("win", 72, PANE*PANES, c, .35, 0, hh, g); c, g, hh = panes(32, 0, 91); s.strip("win_off", 32, PANE*PANES, c, .2, 0, hh, g)
    def paint(h, c, k, worn=.6):                                        # painted beam: joints every 1.25 m, chips and dark runs
        y, x = X(h); g = np.clip((n(h, 260, 14, k)*.45+n(h, 70, 5, k+1)*.45+n(h, 14, 1, k+3)*.3-.80)*14, 0, 1)[..., None]*worn; a = C(c)*(.72+.45*n(h, 60, 2, k+2))[..., None]; a = a*(1-g)+C((.20, .135, .10))*g; e = np.minimum(y, h-1-y) < 2; return np.where((((x % 128) < 2) | e)[..., None], a*.6, a)
    s.strip("girder", 40, W10, paint(40, (.305, .222, .188), 101, .5), .7, .2, .5, .05); s.strip("ochre", 40, W10, paint(40, (.84, .56, .10), 111, .7), .6, .1, .5, .18)
    y, x = X(32); hz = ((x+y) % 64) < 32; s.strip("hazard", 32, 5., np.where(hz[..., None], C((.80, .55, .09)), C((.085, .080, .075)))*(.62+.5*n(32, 120, 4, 121))[..., None], .65, 0, .5, .16)
    s.strip("band_red", 16, W10, paint(16, (.60, .125, .09), 131, .3), .7, 0, .5, .05); s.strip("band_pale", 16, W10, paint(16, (.80, .77, .71), 141, .3), .7, 0, .5, .05)
    for k, c, r, m, g in (("beacon", (255, 58, 40), .4, 0, 1.), ("lampglow", (255, 206, 132), .4, 0, 1.), ("melt", (255, 128, 36), .5, 0, 1.), ("iron", (84, 74, 68), .7, .3, .06), ("steelbare", (128, 128, 128), .5, .5, .05), ("rubber", (28, 27, 27), .9, 0, .03), ("ore", (84, 52, 38), .95, 0, .04), ("coal", (30, 29, 31), .9, 0, .03),
                          ("pipe_red", (140, 46, 34), .6, .1, .05), ("pipe_blue", (56, 92, 120), .6, .1, .05), ("pipe_green", (72, 104, 78), .6, .1, .05), ("pipe_pale", (168, 162, 148), .6, .1, .05), ("tank", (176, 172, 162), .7, .1, .05), ("loco_red", (142, 42, 32), .5, .1, .05), ("loco_pale", (214, 196, 158), .5, 0, .06), ("wire", (62, 58, 56), .8, 0, .04),
                          ("wreck_red", (138, 50, 40), .7, .1, .05), ("wreck_blue", (62, 86, 116), .7, .1, .05), ("wreck_green", (78, 104, 78), .7, .1, .05), ("wreck_ochre", (176, 130, 48), .7, .1, .05), ("wreck_pale", (178, 174, 164), .7, .1, .05), ("wreck_grey", (104, 106, 110), .7, .1, .05), ("hollow", (17, 16, 16), .9, 0, .02), ("sign", (255, 224, 168), .5, 0, .85)): s.flat(k, c, r, m, g, 32)
    assert s.y >= 64, "Tekko_Sheet: strips reach the flat cells"; s.n = 16; s.write(.45); return s        # room for 40 more 32 px cells; a new one only while no model is finished

def tekko_tones(s):
    """Tekko_Sheet_Red and Tekko_Sheet_Green: other colours for the ribbed wall sheet (strips rust and rust_lamp), all else as in Tekko_Sheet; for "versions" in prop.json (Turbine, Workshop)"""
    q = [np.s_[REG[k][2]:REG[k][2]+REG[k][4]] for k in ("rust", "rust_lamp")]; base = s.px[q[0]]; light = s.px[q[1]]-base; k = base.mean(-1, keepdims=True); k = k/k.mean()
    for name, c in (("Red", (.40, .185, .105)), ("Green", (.215, .275, .235))): px = s.px.copy(); new = np.array(c)*k*.85+base*.15; px[q[0]] = np.clip(new, 0, 1); px[q[1]] = np.clip(new+light, 0, 1); write_png(os.path.join(TEX, "Tekko_Sheet_%s.png" % name), px)

class Plant(Shell):
    """a Shell with upright walls: ribs, seams and lamp light always stand upright"""
    def sheet(self, colour, a, b, z0, z1, mid=None, v=(0, 1), top=None):
        """upright face from ground point a to b (left to right seen from outside). mid: metres from a to the lamp of a *_lamp strip; v: part of the strip's height; top: other heights at a and b"""
        w = (Vector(b)-Vector(a)).length; ta, tb = top or (z1, z1); u0 = .5-mid/W10 if mid is not None else round((a[0]*.7+a[1])/1.25)*.125 % 1
        if colour.startswith("win"): u0, m = round((a[0]*.7+a[1])*1.3) % PANES/PANES, w/max(1, round(w/PANE))*PANES
        else: m = W10
        V = lambda z: self.at(colour, v[0]+(v[1]-v[0])*(z-z0)/(z1-z0)); q = [((*a, z0), (u0, V(z0))), ((*b, z0), (u0+w/m, V(z0))), ((*b, tb), (u0+w/m, V(tb))), ((*a, ta), (u0, V(ta)))]; q = [c for i, c in enumerate(q) if not (i == 2 and tb == z0) and not (i == 3 and ta == z0)]
        return [c[0] for c in q], [c[1] for c in q]
    def at(self, colour, v): _, _, y, _, h, _ = REG[colour]; return (y+1+(h-2)*v)/G
    def slope(self, colour, p, across=None):
        """sloping face p (lower left, lower right, upper right, upper left seen from outside): ribs run up the slope"""
        w = (Vector(p[1])-Vector(p[0])).length; m = w/max(1, round(w/PANE))*PANES if colour.startswith("win") else W10; u = w/m; return list(p), [(0, self.at(colour, 0)), (u, self.at(colour, 0)), (u, self.at(colour, 1)), (0, self.at(colour, 1))]
    def beam(self, colour, a, b, w, h=None, skip=""):
        """bar without its two ends (8 triangles); skip "t": without its top"""
        a, b, h = Vector(a), Vector(b), h or w; d = (b-a).normalized(); s = d.cross((0, 0, 1)); s = s.normalized() if s.length > 1e-4 else Vector((1, 0, 0)); u = s.cross(d); L = (b-a).length
        c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; P = lambda e, k: e+s*w/2*k[0]+u*h/2*k[1]; out = []
        for i in range(4):
            if i == 2 and "t" in skip: continue
            k, l = c[i], c[(i+1) % 4]; t = w if i % 2 == 0 else h; out.append(([P(a, k), P(b, k), P(b, l), P(a, l)][::-1], self.uvs(colour, [0, L, L, 0], [0, 0, t, t])[::-1]))
        n = (out[0][0][1]-out[0][0][0]).cross(out[0][0][2]-out[0][0][0]); mid = (a+b)/2
        if n.dot(out[0][0][0]-mid) < 0 and n.dot(sum(out[0][0], Vector())/4-mid) < 0: out = [(p[::-1], q[::-1]) for p, q in out]
        self.skin(out)
    def rail(self, pts, h=1.05, step=2.2, w=.07, mid=True, colour="ochre"):
        """railing along the points: posts, hand rail, one bar half way up"""
        for a, b in zip(pts, pts[1:]):
            a, b = Vector(a), Vector(b); L = (b-a).length; n = max(1, round(L/step)); d = (b-a).normalized()*.03
            for z in ((h, h*.55) if mid else (h,)): self.beam(colour, a-d+Vector((0, 0, z)), b+d+Vector((0, 0, z)), w*.8)
            for i in range(n+1): p = a+(b-a)*i/n; self.post(colour, p.x, p.y, max(0, p.z-.04), p.z+h+.02, w)
    def post(self, colour, x, y, z0, z1, w, d=None, skip="bt"): d = d or w; self.block(colour, (x-w/2, y-d/2, z0), (x+w/2, y+d/2, z1), skip)
    # ---- round shapes: the middle of a facet looks to the front (-Y); shared corners, so they are shaded smooth. a = angle in degrees, 0 = +X, -90 = front
    def grid(self, rings, uv, closed=True):
        """skin over rings of points, from the bottom up, each anticlockwise seen from above; uv(row, facet) -> four corners"""
        a, n0, n = len(self.f), len(self.v), len(rings[0]); self.v += [Vector(p) for r in rings for p in r]
        for i in range(len(rings)-1):
            for j in range(n if closed else n-1): q = (j+1) % n; self.f.append([n0+i*n+j, n0+i*n+q, n0+(i+1)*n+q, n0+(i+1)*n+j]); self.uv.append(uv(i, j))
        self.solids.append((a, len(self.f)))
    def circle(self, r, z, n, at=(0, 0)): return [(at[0]+r*cos(-pi/2+2*pi*(j-.5)/n), at[1]+r*sin(-pi/2+2*pi*(j-.5)/n), z) for j in range(n)]
    def drum(self, rows, n=20, at=(0, 0)):
        """round wall, open at both ends. rows: (r, z) once, then (r, z, colour, lamps, v): lamps = angles that get the *_lamp strip, 3 facets each"""
        def uv(i, j):
            r, z, c = rows[i+1][:3]; L = rows[i+1][3] if len(rows[i+1]) > 3 else (); lo, hi = rows[i+1][4] if len(rows[i+1]) > 4 else (0, 1); w = 2*pi*max(rows[i][0], r)/n
            if c is None: return [(.5, .5)]*4
            u = j*round(8*W10*max(1, round(w*n/W10))/W10)/8/n
            for a in L:
                d = (j-round((a+90)/360*n)+n//2) % n-n//2
                if abs(d) < 2: c, u, w = c+"_lamp", .5+(d-.5)*w/W10, w; return [(u, self.at(c, lo)), (u+w/W10, self.at(c, lo)), (u+w/W10, self.at(c, hi)), (u, self.at(c, hi))]
            k = round(8*max(1, round(w*n/W10)))/8/n; return [(u, self.at(c, lo)), (u+k, self.at(c, lo)), (u+k, self.at(c, hi)), (u, self.at(c, hi))]
        self.grid([self.circle(r[0], r[1], n, at) for r in rows], uv)
    def deck(self, r0, r1, z, n=20, at=(0, 0), h=.26, rail=True, step=1):
        """round platform with its top at z: skirt, underside, railing; r0 = 0: no hole"""
        I, O = self.circle(r0, z, n, at), self.circle(r1, z, n, at); d = lambda p: (p[0], p[1], z-h); f = []
        if r0: f += [([I[j], O[j], O[(j+1) % n], I[(j+1) % n]]) for j in range(n)]+[([d(I[(j+1) % n]), d(O[(j+1) % n]), d(O[j]), d(I[j])]) for j in range(n)]
        else: f += [O, [d(p) for p in O[::-1]]]
        self.skin([(p, self.uvs("roofing", [c[0] for c in p], [c[1] for c in p])) for p in f]+[([d(O[j]), d(O[(j+1) % n]), O[(j+1) % n], O[j]], self.uvs("girder", [0, 1, 1, 0], [0, 0, h, h])) for j in range(n)])
        if rail: self.round_rail(r1-.06, z, n, at, step)
    def round_rail(self, r, z, n, at=(0, 0), step=1, h=1.05, colour="ochre"):
        """round railing: two flat bars and flat posts, seen from both sides"""
        for a, b in ((h-.10, h), (h*.5-.04, h*.5+.04)):
            A, B = self.circle(r, z+a, n, at), self.circle(r, z+b, n, at); F = [[A[j], A[(j+1) % n], B[(j+1) % n], B[j]] for j in range(n)]; u = self.uvs(colour, [0, 1.3, 1.3, 0], [0, 0, .1, .1]); self.skin([(p, u) for p in F]+[(p[::-1], u[::-1]) for p in F])
        for j in range(0, n, step): x, y, _ = self.circle(r, z, n, at)[j]; d = Vector((at[1]-y, x-at[0])).normalized()*.045; q = [(x-d.x, y-d.y), (x+d.x, y+d.y)]; p = [(*q[0], z-.05), (*q[1], z-.05), (*q[1], z+h), (*q[0], z+h)]; u = self.uvs(colour, [0, .1, .1, 0], [0, 0, 1, 1]); self.skin([(p, u), (p[::-1], u[::-1])])
    def pipe(self, colour, path, r, n=10, r2=None, side=None):
        """round pipe along the points, corners mitred, open at both ends; r2: radius at the last point; side: where its first corner looks. Gives that direction at its end back, so a collar can take over the corners"""
        P = [Vector(p) for p in path]; D = [(b-a).normalized() for a, b in zip(P, P[1:])]; s = side or D[0].orthogonal().normalized(); t = D[0].cross(s); R = []; L = [0]
        for i, p in enumerate(P):
            m = (D[max(i-1, 0)]+D[min(i, len(D)-1)]).normalized(); d = D[max(i-1, 0)]; k = []
            rr = r2 if r2 and i == len(P)-1 else r
            for j in range(n): q = rr*(cos(2*pi*j/n)*s+sin(2*pi*j/n)*t); k.append(p+q-d*(q.dot(m)/d.dot(m)))      # slide along the pipe onto the mitre
            R.append(k)
            if 0 < i < len(D): e = D[i-1].rotation_difference(D[i]); s, t = e@s, e@t
            if i: L.append(L[-1]+(p-P[i-1]).length)
        def uv(i, j): a, b = L[i], L[i+1]; q = [self.at(colour, j/n), self.at(colour, (j+1)/n)]; return [(a/W10, q[0]), (a/W10, q[1]), (b/W10, q[1]), (b/W10, q[0])]
        self.grid(R, uv); return s
    def rib(self, colour, p, q, a, w=.24, d=.2):
        """upright rib on a round wall from p to q, a = angle it looks to: an edge, two faces"""
        o, t = Vector((cos(radians(a)), sin(radians(a)), 0))*d, Vector((-sin(radians(a)), cos(radians(a)), 0))*w/2; p, q = Vector(p), Vector(q); l = (q-p).length; i = o*.4
        self.skin([([p-t-i, p+o, q+o, q-t-i], self.uvs(colour, [0, 0, l, l], [0, .2, .2, 0])), ([p+o, p+t-i, q+t-i, q+o], self.uvs(colour, [0, 0, l, l], [0, .2, .2, 0]))])
    def bend(self, a, r0, z, R, z0, q=1.3):
        """points of a pipe that leaves the furnace at angle a and height z, turns down at radius R and ends at z0"""
        c, s = cos(radians(a)), sin(radians(a)); return [(c*r, s*r, h) for r, h in ((r0, z), (R-q, z), (R-q*.366, z-q*.366), (R, z-q), (R, z0))]
    def turn(self, since=0):
        """copies every solid added since face number `since`, turned half round the middle"""
        new, uv, m, by = self.f[since:], self.uv[since:], {}, len(self.f)-since; self.solids += [(a+by, b+by) for a, b in self.solids if a >= since]
        for f, u in zip(new, uv):
            for i in f:
                if i not in m: m[i] = len(self.v); p = self.v[i]; self.v.append(Vector((-p.x, -p.y, p.z)))
            self.f.append([m[i] for i in f]); self.uv.append(list(u))

class Thick(quick._Solid):
    """hidden links must not run through flat panels: they would show on them"""
    def __init__(self, *a):
        super().__init__(*a); q = np.array(self.p); self.convex = self.convex and np.linalg.svd(q-q.mean(0), compute_uv=False)[-1] > .01
quick._Solid = Thick
def free(pieces, x, z):
    """the lane along Y must stay empty: no face, not only no corner, inside |x| < x below z"""
    for p in pieces:
        for f in p.f: q = [p.v[i] for i in f]; assert min(c.x for c in q) >= x or max(c.x for c in q) <= -x or min(c.z for c in q) >= z, "%s reaches into the lane: %s" % (p.name, q)
# Names of Tekko_Sheet must not be used in Room_Sheet too (yellow, red, blue, grey, black, white, dark, lit ...): both share one list, the later one wins.
