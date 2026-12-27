# Kita (sizes and rules: KITA_BUILDINGS.md): the shared Kita_Sheet and helpers for old wooden houses with tiled eaves. Real rooms: furniture and Room_Sheet come from _Building/building.py.
# In Kita_<Name>/build.py:  sys.path.insert(0, <.../_Kita>); from kita import *; kita_sheet(); inside(); B, R, L = Wood("Body"), Wood("Rooms"), Wood("Lamps")
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Tekko"))
from tekko import *                                                     # only Plant and the maths, not Tekko_Sheet
TW = 8.64                                                               # metres of one tile strip: 32 columns of round tiles, .27 m each; 8 rows = 2.16 m up the slope

def kita_sheet():
    """Kita_Sheet: the same file for every model. Never change it once a model is finished; new 32 px cells only at the end (then rebuild the finished models)"""
    s = Sheet("Kita_Sheet"); X = lambda h: np.mgrid[0:h, 0:G]; n = lambda h, a, b, k: soft(G, h, a, b, k); C = lambda c: np.array(c)[None, None, :]
    def mix(c, d, k): k = np.clip(k, 0, 1)[..., None]; return c*(1-k)+C(d)*k
    # ---- roof: round cover tiles running up, flat tiles between them, the lower edge of every row throws a shadow
    H = 128; y, x = X(H); p, q = (x % 32)/32, (y % 16)/16; r = np.random.RandomState(3).rand(8, 32)[y//16, x//32]; rib = np.clip(1-((p-.5)/.24)**2, 0, 1)**.5; pan = 1-np.clip(np.abs(p-.5)*2-.48, 0, 1)*.6
    k = np.where(rib > 0, .74+.44*rib-.16*(p-.5)/.24, .62*pan)*(.82+.24*r)*(.90+.14*n(H, 40, 5, 5))*np.where(q < .10, .55, 1)*np.where((q > .10) & (q < .26), 1.14, 1)*(1.02-.10*q)
    a = C((.300, .348, .405))*k[..., None]; a = mix(a, (.36, .39, .36), np.clip((n(H, 60, 7, 8)-.70)*1.8, 0, .4)); s.strip("tile", H, TW, a, .62, .05, np.clip(.15+.7*rib+.15*(1-q), 0, 1), .05)
    def grain(h, c, k, joint=0, dark=.24):
        """wood, grain along the strip"""
        y, x = X(h); g = .55*n(h, 12, h//2, k)+.30*n(h, 40, h, k+1)+.15*n(h, 5, 3, k+2); a = C(c)*(1-dark+2*dark*g)[..., None]; g2 = np.clip(1-np.abs(n(h, 6, h//4, k+3)-.5)*22, 0, 1); a = a*(1-.22*g2)[..., None]
        return a if not joint else np.where(((y % joint) < 1.5)[..., None], a*.50, a)
    a = C((.905, .815, .655))*(.92+.05*n(48, 12, 2, 21)+.05*n(48, 40, 6, 22)+.05*n(48, 200, 24, 23))[..., None]; a = mix(a, (.62, .53, .41), np.clip((n(48, 30, 2, 24)-.68)*1.2, 0, .20)); s.strip("stucco", 48, 9., a, .92, 0, .5, .06)
    s.strip("oak", 48, 6., grain(48, (.385, .285, .208), 31), .75, 0, .5, .05); s.strip("honey", 48, 6., grain(48, (.560, .405, .270), 41), .7, 0, .5, .06)
    y, x = X(64); a = grain(64, (.430, .315, .230), 51)*(.92+.16*np.random.RandomState(6).rand(3, 32)[np.clip(y*3//64, 0, 2), x//32])[..., None]; f = (x % 64 < 7) | (y % 21 < 4) | (y > 59); lo = (x % 64 == 7) | (x % 64 == 8) | (y % 21 == 20) | (x % 64 == 63)      # wooden panels .5 x .4 m under the windows
    a = np.where(f[..., None], C((.375, .275, .200))*(.9+.2*n(64, 60, 20, 52))[..., None], a*.92); s.strip("wains", 64, 8., np.where(lo[..., None], a*.55, a), .78, 0, np.where(f, .85, .35), .05)
    def paper(h, rows, on, k):
        """sliding paper doors, 8 leaves side by side, each 4 panes wide"""
        y, x = X(h); r = np.random.RandomState(k).uniform(.86, 1, 8)[x//128]; fx, fy = x % 128, y % (h//rows); fr = (fx < 6) | (fx > 121) | (y < 4) | (y > h-5); g = fr | (np.abs((fx-6) % 29-0) < 2.2) | (fy < 2); v = y/h
        m = r*(.84+.10*n(h, 24, 3, k)+.12*np.sin(pi*v)); c = C((.955, .890, .745) if on else (.60, .575, .51))*m[..., None]; return np.where(g[..., None], C((.330, .240, .172))*np.where(fr, 1, 1.12)[..., None], c), np.where(g, .05, m*.92 if on else .05), np.where(g, .9, .3)
    c, e, hh = paper(96, 6, 1, 61); s.strip("shoji", 96, 8., c, .7, 0, hh, e); c, e, hh = paper(48, 4, 0, 71); s.strip("shoji_off", 48, 8., c, .7, 0, hh, e)
    y, x = X(64); b = ((x % 16) < 7) | (y < 5) | (y > 58) | (np.abs(y-45) < 2); v = y/64; m = .74+.26*n(64, 10, 1, 81); c = C((.560, .385, .205))*(m*(.62+.38*np.sin(pi*v)))[..., None]; w = C((.385, .285, .205))*np.where((x % 16 == 0) | (x % 16 == 6), .66, 1)[..., None]*(.9+.2*n(64, 128, 3, 82))[..., None]
    s.strip("bars", 64, 7.68, np.where(b[..., None], w, c*np.where(x % 16 == 7, .55, 1)[..., None]), .75, 0, np.where(b, .9, .2), np.where(b, .05, m))      # upright wooden bars .12 m apart, warm light behind them
    # ---- stone: three rows of rough blocks, 1.05 m high; brick: 8 rows of .14 m
    y, x = X(96); yy = y+3*(n(96, 24, 2, 91)-.5); row = np.clip(yy//32, 0, 2).astype(int); d = np.full((96, G), 99.); t = np.zeros((96, G)); R_ = np.random.RandomState(9)
    for i in range(3):
        e = [0]
        while e[-1] < G-60: e.append(e[-1]+R_.randint(34, 62))
        e[-1] = G; e = np.array(e[:-1])+0.; xx = (x+5*(n(96, 60, 4, 92+i)-.5)) % G; j = np.searchsorted(e, xx, side="right")-1; nx = np.append(e, G)[1:][j]; m = row == i; d[m] = np.minimum(xx-e[j], nx-xx)[m]; t[m] = R_.rand(len(e))[j][m]
    d = np.minimum(d, np.minimum(yy % 32, 32-yy % 32)); z = np.clip(d/5, 0, 1); a = C((.520, .520, .485))*((.78+.34*t)*(.82+.30*n(96, 70, 7, 95)+.08*n(96, 250, 24, 96))*(.36+.64*z))[..., None]; a = mix(a, (.40, .43, .33), np.clip((n(96, 36, 3, 97)-.66)*1.6, 0, .35)); s.strip("ashlar", 96, 11.2, a, .92, 0, .2+.7*z, .04)
    y, x = X(64); o = (y//8 % 2)*8; g = (y % 8 < 1) | ((x+o) % 16 < 1); r = np.random.RandomState(11).rand(8, 64)[y//8, ((x+o)//16) % 64]; a = C((.520, .290, .215))*((.72+.42*r)*(.9+.2*n(64, 50, 3, 101)))[..., None]; s.strip("brickwork", 64, 17.92, np.where(g[..., None], C((.47, .42, .37)), a), .9, 0, np.where(g, .2, .7), .04)
    s.strip("redwood", 32, 6., grain(32, (.610, .215, .175), 111, 0, .16), .6, 0, .5, .08); s.strip("decking", 48, 6., grain(48, (.520, .370, .240), 121, 12), .7, 0, .5, .07)
    y, x = X(48); p = (x % 32)/32; f = np.abs(p-.5) < .20; a = np.where(f[..., None], C((.420, .310, .220)), C((.215, .160, .120)))*(.85+.25*n(48, 90, 4, 131))[..., None]; a = np.where((f & (y < 5))[..., None], C((.80, .72, .58)), a); s.strip("rafter", 48, TW, a, .8, 0, np.where(f, .9, .2), .07)      # under the eaves, pale rafter ends outside
    y, x = X(32); p = ((x % 32)-15.5)/11; q = np.hypot(p, (y-20)/11); a = grain(32, (.300, .222, .165), 141); t = C((.290, .335, .390)); a = np.where((y > 11)[..., None], t*.62, a); a = np.where((q < 1)[..., None], t*np.where(q > .70, 1.12, np.where(q > .52, .62, .98))[..., None], a); s.strip("eavetile", 32, TW, np.where((np.abs(y-10.5) < 1.2)[..., None], a*.45, a), .65, 0, np.where(q < 1, .9, .3), .05)      # edge of the eaves: round tile ends over a wooden board
    y, x = X(32); q = (y % 8)/8; a = C((.288, .332, .386))*((.62+.50*np.sin(pi*q))*(.88+.2*n(32, 90, 4, 151))*np.where((x+(y//8 % 2)*16) % 32 < 1, .7, 1))[..., None]; s.strip("ridge", 32, TW, a, .65, .05, np.sin(pi*q), .05)
    for k, c, r, m, g in (("iron", (52, 50, 49), .7, .2, .04), ("copper", (92, 96, 92), .6, .2, .05), ("meterbox", (150, 146, 134), .6, 0, .05), ("tilecap", (72, 83, 97), .6, 0, .05), ("in_wood", (132, 80, 42), .8, 0, .40), ("in_floor", (186, 122, 64), .7, 0, .45), ("bulb", (255, 206, 132), .4, 0, 1.)): s.flat(k, c, r, m, g, 32)
    y, x = np.mgrid[0:32, 0:32]; v = y/31; e = (y < 3) | (y > 28)          # paper lanterns: thin ribs, dark rings at both ends
    for key, c in (("lantern", (.965, .895, .745)), ("lantern_red", (.80, .20, .13))): m = (.80+.20*np.sin(pi*v))*np.where(y % 4 == 0, .84, 1); s.flat(key, None, .8, 0, np.where(e, .04, m), 32, np.where(e[..., None], C((.14, .115, .10)), C(c)*m[..., None]))
    k = (.62+.46*np.exp(-((v-.55)/.42)**2))*(.90+.10*np.sin(pi*x/31)); s.flat("in_wall", None, .9, 0, np.clip(k*.62, 0, 1), 32, C((.835, .640, .400))*k[..., None])      # lamp-lit plaster of a room
    a = grain(48, (.330, .240, .175), 161)[:32, :32]; q = np.hypot(x-15.5, y-15.5); a = np.where((np.abs(q-11) < 1.6)[..., None], a*.55, a); s.flat("carving", None, .8, 0, .05, 32, np.where((q < 4)[..., None], a*1.5, a))
    # ---- since Kita_Salon: windows of lived-in houses (one sash each, the second sash = the same cell mirrored), plants, wall units
    y, x = np.mgrid[0:32, 0:32]; v = y/31; fr = (x < 2) | (y < 2) | (y > 29) | (x > 30); bar = fr | (np.abs(x-20) < 1) | (np.abs(y-21) < 1); cur = x < 11; fold = (.80+.18*np.sin(x*1.9))[..., None]; warm = C((1., .760, .440))*(.64+.36*np.exp(-((v-.60)/.42)**2-((x-22)/18)**2))[..., None]; dark = C((.250, .285, .285))*(.75+.45*np.clip((x+y)/62, 0, 1))[..., None]; oak = C((.300, .220, .160))
    def cell(key, c, e, b=fr): s.flat(key, None, .35, 0, np.where(b, .05, e), 32, np.where(b[..., None], oak, np.clip(c, 0, 1)))
    cell("sash_lit", np.where(cur[..., None], C((.90, .84, .74))*fold, warm), np.where(cur, .40, .90), bar); cell("sash_curtain", np.where(cur[..., None], C((.80, .77, .70))*fold, dark), np.where(cur, .12, .06)); cell("sash_dark", dark, .06)
    b = fr | (x % 5 < 2); cell("sash_bars", dark*.9, .06, b); cell("sash_bars_lit", warm*.92, .85, b)
    k = (.80+.24*np.exp(-((v-.55)/.45)**2))*(.96+.04*np.sin(x*.7)); s.flat("in_pink", None, .9, 0, np.clip(k*.50, 0, 1), 32, C((.930, .690, .640))*k[..., None])      # lamp-lit pink wall
    s.flat("mirror", None, .1, .1, .42, 32, C((.800, .770, .790))*(.80+.22*np.clip((x*.6+y)/50, 0, 1)+.08*(np.abs(x+y*.7-30) < 4))[..., None])
    q = np.hypot(x-12, y-15.5); a = np.where((q < 10.5)[..., None], C((.23, .235, .23))*(1+.5*(np.abs(q % 3-1.5) < .6))[..., None], C((.800, .785, .735))*(.96+.04*v)[..., None]); a = np.where((q < 2.5)[..., None], C((.70, .69, .65)), a); s.flat("fan", None, .55, 0, .05, 32, np.where(((x == 25) | (y < 1))[..., None], a*.7, a))
    for k, c, r, g in (("unit", (206, 201, 188), .55, .05), ("terracotta", (172, 98, 66), .9, .05), ("potwhite", (214, 208, 196), .7, .05), ("leafa", (74, 112, 58), .9, .06), ("leafb", (104, 142, 74), .9, .06), ("signboard", (198, 148, 98), .75, .45)): s.flat(k, c, r, 0, g, 32)
    a = C((.625, .620, .575))*(.86+.16*n(32, 90, 5, 171)[:, :32]+.10*np.random.RandomState(12).rand(32, 32))[..., None]; s.flat("cement", None, .95, 0, .04, 32, a)
    # ---- since Kita_FireTower: red-framed window, red boards, bronze
    y, x = np.mgrid[0:32, 0:32]; v = y/31; b = (x < 2) | (x > 29) | (y < 1) | (y > 30) | (np.abs(x-15.5) < 1) | (np.abs(y-10.5) < 1) | (np.abs(y-21) < 1); red = C((.520, .200, .170)); k = (.70+.34*np.exp(-((v-.35)/.40)**2-((x-20)/16)**2))*np.where((x > 4) & (x < 9), .90, 1); s.flat("red_sash", None, .45, 0, np.where(b, .06, .92*np.clip(k, 0, 1)), 32, np.where(b[..., None], red, np.clip(C((1., .800, .500))*k[..., None], 0, 1)))
    q = np.random.RandomState(14).rand(2, 8)[:, x//6]; g = n(32, 300, 3, 191)[:, :32]; a = C((.545, .225, .185))*(.80+.22*q[0]+.22*g)[..., None]; a = mix(a, (.66, .42, .36), np.clip(g*2.2-1.45, 0, .45)); s.flat("red_boards", None, .8, 0, .05, 32, np.where((x % 6 == 0)[..., None], a*.55, a)); s.flat("bronze", (112, 104, 68), .5, .3, .05, 32)
    # ---- since Kita_BathHouse: frosted window sash, green copper
    b = (x < 2) | (x > 29) | (y < 2) | (y > 29); k = .80+.22*np.exp(-((v-.45)/.45)**2); s.flat("frost", None, .4, 0, np.where(b, .05, .95*np.clip(k, 0, 1)), 32, np.where(b[..., None], C((.330, .245, .180)), np.clip(C((.900, .690, .390))*k[..., None], 0, 1)))
    s.flat("verdigris", None, .6, .1, .05, 32, C((.330, .440, .450))*(.84+.24*n(32, 90, 5, 211)[:, :32])[..., None])
    H = 32; y, x = X(H); q = np.random.RandomState(13).rand(3, 64)[:, x[0]//16]; w = C((.455, .350, .265))*(.82+.28*q[0]+.16*n(H, 512, 3, 181)-.12*np.clip(1-y/H*2.2, 0, 1)*n(H, 40, 2, 182))[..., None]; w = mix(w, (.500, .335, .250), np.clip(q[1]*1.6-1.10, 0, .4)); w = mix(w, (.420, .385, .340), np.clip(q[2]*1.6-1.05, 0, .5)); j = x % 16 < 1.5      # upright weathered boards .16 m wide, one storey high: the fourth row of cells
    u = np.s_[96:128]; s.px[u] = np.where(j[..., None], w*.55, w); s.r[u] = .85; s.h[u] = np.where(j, .15, .6); s.e[u] = .05; REG["siding"] = (s.name, 0, 96, G, 32, 10.24); assert s.n <= 64, "Kita_Sheet: cells reach the boards"
    w = grain(32, (.560, .235, .195), 201, 0, .22); w = mix(w, (.62, .43, .37), np.clip((n(32, 70, 6, 205)*.6+n(32, 400, 8, 206)*.4-.56)*2.4, 0, .38)); w = mix(w, (.27, .15, .13), np.clip((n(32, 24, 2, 207)-.68)*1.6, 0, .32)); u = np.s_[64:96]; s.px[u] = np.clip(w, 0, 1); s.r[u] = .8; s.h[u] = .5; s.e[u] = .05; REG["oldred"] = (s.name, 0, 64, G, 32, 6.)      # since Kita_FireTower: weathered red paint, the third row of cells
    assert s.y >= 128, "Kita_Sheet: strips reach the flat cells (%d)" % s.y; s.n = 16; s.write(.45); return s      # 2 rows of 32 cells, a row of red paint, a row of boards

F0 = lambda n: ([0]*n, [0]*n)
class Wood(Plant):
    """a Plant with faces of a strip placed by hand"""
    def st(self, key, pts, u, v=(0, 1)):
        """pts: lower left, lower right, upper right, upper left seen from outside; u: metres along the strip for each point, or the width; v: part of the strip's height"""
        m = REG[key][5]; u = u if isinstance(u, (tuple, list)) else (0, u, u, 0); v = (v[0], v[0], v[1], v[1]) if len(v) == 2 else v; return [Vector(p) for p in pts], [(a/m, self.at(key, b)) for a, b in zip(u, v)]
    def fl(self, key, pts): return [Vector(p) for p in pts], self.uvs(key, *F0(len(pts)))
    def art(self, key, pts, flip=False): _, x, y, w, h, _ = REG[key]; a, b, c, d = (x+.5)/G, (x+w-.5)/G, (y+.5)/G, (y+h-.5)/G; a, b = (b, a) if flip else (a, b); return [Vector(p) for p in pts], [(a, c), (b, c), (b, d), (a, d)]
    def tube(self, c, path, r=.05, n=5):
        k = len(self.uv); Plant.pipe(self, "ridge", path, r, n); self.uv[k:] = [self.uvs(c, *F0(4)) for _ in self.uv[k:]]
    def lantern(self, x, y, top, r=.25, h=.54, n=6, key="lantern"):
        """round paper lantern hanging from the height top"""
        rows = ((.46, 0, 0), (1, .27, .27), (1, .72, .72), (.46, 1, 1)); g = [self.circle(r*k, top-h+h*z, n, (x, y)) for k, z, _ in rows]; _, cx, cy, w, hh, _ = REG[key]; V = lambda t: (cy+1+(hh-2)*t)/G; U = lambda j: (cx+1+(w-2)*j/n)/G
        self.grid(g, lambda i, j: [(U(j), V(rows[i][2])), (U(j+1), V(rows[i][2])), (U(j+1), V(rows[i+1][2])), (U(j), V(rows[i+1][2]))]); a = len(self.f); self.f.append(list(range(len(self.v)-4*n, len(self.v)-3*n))[::-1]); self.uv.append(self.uvs("iron", *F0(n))); self.solids[-1] = (self.solids[-1][0], a+1)

class Side:
    """one side of a rectangular storey (half sizes hx, hy). A place is (a, o, z): a = metres from its middle to the right seen from outside, o = metres in front of the wall"""
    def __init__(self, B, face, hx, hy): self.B, self.face, self.hx, self.hy = B, face, hx, hy; self.half, self.deep = (hx, hy) if face in "fk" else (hy, hx)
    def at(self, a, o, z): return {"f": (a, -self.hy-o, z), "k": (-a, self.hy+o, z), "r": (self.hx+o, a, z), "l": (-self.hx-o, -a, z)}[self.face]
    def quad(self, key, a0, a1, z0, z1, o=0, u=None, v=(0, 1)): w = a1-a0; u0 = (a0*.7+len(self.face)*1.3) if u is None else u; return self.B.st(key, [self.at(a, o, z) for a, z in ((a0, z0), (a1, z0), (a1, z1), (a0, z1))], (u0, u0+w, u0+w, u0), v)
    def leaves(self, key, a0, a1, z0, z1, n, first=0, o=0): f, _ = self.quad(key, a0, a1, z0, z1, o); m = REG[key][5]/8; return self.B.st(key, f, (first*m, (first+n)*m, (first+n)*m, first*m))      # n whole paper doors
    def box(self, key, a0, a1, o0, o1, z0, z1, skip="wbt", B=None):
        """box on the wall; skip: w side at the wall, b bottom, t top, e both ends"""
        p, q = self.at(a0, o0, z0), self.at(a1, o1, z1); back = {"f": "k", "k": "f", "l": "r", "r": "l"}[self.face]; ends = "lr" if self.face in "fk" else "fk"; (B or self.B).block(key, tuple(map(min, p, q)), tuple(map(max, p, q)), skip.replace("w", back).replace("e", ends))
