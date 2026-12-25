# Building kit: a front made of bays, REAL furnished rooms behind the windows, warm glow at night. Used by /building.  In <Prop>/build.py:
#   import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Building"))
#   from building import *
#   b = Building(16.8, 15.68, [5.3, 4.5, 4.5, 4.5], parapet=1.7)          # width x, depth y, floor heights from the ground up, wall above the last floor
#   b.face("front", 0, [("stone", .8), ("fins", .9), ("glass", 5, 3), ("door", 3.2), ("glass", 5, 3)])      # floor 0, bays from left to right seen from the street
#   b.face("front", "1-3", [("stone", 1), ("panel", 1.6), ("glass", 4, 3), ("panel", 2.6), ("glass", 5, 3)])   # the same for floors 1 to 3
#   b.face("right", ...); b.face("left", "0-3", [("stone", 1)]); b.face("back", ...)       # widths are proportions; the face is always filled exactly
#   b.room(0, "showroom", colour="red"); b.room(1, "lounge"); b.room(2, "boutique", "office")           # one theme, or several side by side from left to right
#   b.finish()                                                            # in V2: b.finish(mirror=VARIANT == 2)
# BAYS  glass (3rd value: panes) - door (glass double door in a bronze portal, open view inside) - stone (closed wall) - panel (bronze with glowing holes; the same
#       bay on neighbouring floors becomes one tall panel) - fins (bronze ribs with a light line) - win (small flat window, for backs and plain sides; 3rd value: how many)
# ROOMS showroom, lobby, boutique, jewellery, lounge, gallery, salon, restaurant, cafe, office, hotel, home, empty
# LOOK  default: cream marble and bronze (shared Gin_Sheet). Another look: own(wall=(170, 80, 60, "brick"), trim=(40, 40, 42), base=(90, 88, 84, "stone"), roof=(60, 60, 62)) before Building(...).
# MORE  b.body / b.rooms / b.light are quick.py Pieces for extra shapes (balcony, clock, crown ...): b.body.box("trim", lo, hi), b.light.box(None, lo, hi), b.rooms.box("red", lo, hi).
#       b.on(face, piece, colour, u0, u1, out0, out1, z0, z1): box on a face; u from its middle to the right seen from outside, out = metres in front of the wall.
# prop.json parts (always these four; no other names needed): Body box, Panels none, Rooms none, Trim_Light none + neon. See the /building skill.
import sys, os; HERE_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE_, "..", "_Pipeline"))
from quick import *
import quick, shutil
T_, OUT = .28, .10                                                      # wall thickness; space kept free in front of the walls for edges, so nothing passes the size
G = 1024; Q4 = ((0, 0), (1, 0), (1, 1), (0, 1))
OWN = {}
def own(**c): OWN.update(c)

# ---- marble pattern of the dealerships (copied from _Deal/deal.py)
def soft(w, h, nu, nv, seed):
    """smooth noise 0..1, nu x nv patches, periodic both ways"""
    r = np.random.RandomState(seed).rand(nv, nu); y, x = np.mgrid[0:h, 0:w]; x, y = x*nu/w, y*nv/h; i, j = x.astype(int), y.astype(int); f, g = x-i, y-j; f, g = f*f*(3-2*f), g*g*(3-2*g)
    a = lambda dj, di: r[(j+dj) % nv, (i+di) % nu]; return (a(0, 0)*(1-f)+a(0, 1)*f)*(1-g)+(a(1, 0)*(1-f)+a(1, 1)*f)*g
def veins(w, h, k, seed, density=1.):
    """0..1 marble veins: broken diagonal lines, about k of them across, bent by noise that is too weak to close them into loops; even line width; periodic sideways"""
    q = max(1, round(k*h/w)); n = lambda f, s: soft(w, h, max(2, round(f*k)), max(2, round(f*k*h/w)), seed+s)-.5; y, x = np.mgrid[0:h, 0:w]; x, y = x/w, y/h; out = np.zeros((h, w))
    for a, b, s, wd, amt in ((k, -q, 0, 1.5, 1), (k, -2*q, 5, 1.0, .65), (2*k, q, 9, .8, .5), (2*k, -3*q, 13, .7, .4)):
        p = a*x+b*y+1.0*n(1, 1+s)+.55*n(2.5, 2+s)+.24*n(6, 3+s)+.10*n(15, 4+s)+s*.137; gy, gx = np.gradient(p); t = np.abs(p % 1-.5)/np.maximum(np.hypot(gx, gy), .4*a/w)      # distance to the line in px
        m = .6*soft(w, h, max(2, round(1.3*k)), max(2, round(1.3*q)), seed+20+s)+.4*soft(w, h, 4*k, 4*q, seed+30+s); g = np.clip((m-.47/density)*4.5, 0, 1)      # g: where the vein shows
        out = np.maximum(out, amt*g*(.85*np.exp(-(t/wd)**2)+.32*np.exp(-(t/(wd*6))**2)))
    return np.clip(out, 0, 1)

# ---- two shared sheets. REG: name -> (texture, x, y from the bottom, w, h in px, metres across or None for one flat colour)
REG = {}
class Sheet:
    def __init__(self, name): self.name = name; self.px = np.ones((G, G, 3))*.5; self.h = np.full((G, G), .5); self.r = np.full((G, G), .5); self.m = np.zeros((G, G)); self.e = np.zeros((G, G)); self.y = G; self.n = 0
    def strip(self, key, h, metres, c, rough=.5, metal=0., height=.5, glow=0.):
        self.y -= h; q = np.s_[self.y:self.y+h]; self.px[q] = np.clip(c, 0, 1); self.r[q] = rough; self.m[q] = metal; self.h[q] = height; self.e[q] = glow; REG[key] = (self.name, 0, self.y, G, h, metres)
    def flat(self, key, c, rough=.6, metal=0., glow=0., size=64, art=None):
        """small cell in the lowest rows; art: (64, 64, 3) picture, bottom row first"""
        y, x = divmod(self.n, G//size); self.n += 1; q = np.s_[y*size:(y+1)*size, x*size:(x+1)*size]; self.px[q] = np.array(c)/255 if art is None else art
        self.r[q] = rough; self.m[q] = metal; self.e[q] = glow; REG[key] = (self.name, x*size, y*size, size, size, None if art is None else -1)
    def write(self, normal=.3):
        assert self.y >= -(-self.n//16)*64, "sheet full"; d = {"normal": normal, "metal": 0}; maps(self.name+".png", self.px, self.h, d, rough=self.r, metal=self.m)
        if self.e.any():
            for f in (TEX, os.path.join(ROOT, "Build")): os.makedirs(f, exist_ok=True); write_png(os.path.join(f, self.name+"_Emissive.png"), self.e[..., None])
def _marble(w, h, base, dark, k, seed, cloud=.10):
    v = veins(w, h, k, seed)[..., None]; c = (.6*soft(w, h, 5, 3, seed+40)+.4*soft(w, h, 14, 8, seed+41))[..., None]; return np.array(base)*(1-cloud*c)*(1-.8*v)+np.array(dark)*.8*v
def _brushed(w, h, base, seed):
    g = np.random.RandomState(seed).rand(h, 1)*.5+np.repeat(np.random.RandomState(seed+1).rand(h, w//32), 32, 1)*.5; return np.array(base)*(.88+.14*soft(w, h, 9, 2, seed)+.10*g)[..., None]
def outside():
    """the outside of the building: Gin_Sheet (marble, bronze; the same file for every building), or <Prop>_Outside from own()"""
    if OWN:
        s = Sheet(PROP+"_Outside"); u = {"wall": (190, 180, 165, "plain"), "trim": (50, 50, 52, "metal"), "base": (110, 105, 98, "stone"), "roof": (70, 70, 72, "plain"), "wall2": None, **OWN}
        for i, (k, v) in enumerate((k, v) for k, v in u.items() if v):
            b, h, r, m = PATTERNS[v[3] if len(v) > 3 else "plain"](i*7+3); n = 192 if k.startswith("wall") else 128; t = lambda a: np.tile(a, (2, 8))[:n]
            s.strip(k, n, 16., t(b)[..., None]*np.array(v[:3])/255, r, m, .5 if h is None else t(h))
    else:
        s = Sheet("Gin_Sheet"); s.strip("wall", 384, 6., _marble(G, 384, (.93, .855, .745), (.52, .44, .37), 5, 11), .22, glow=.13); s.strip("trim", 64, 4., _brushed(G, 64, (.60, .44, .25), 7), .34, .6, glow=.20)
        s.strip("base", 128, 6., _marble(G, 128, (.62, .53, .44), (.40, .33, .28), 5, 91, .16), .35, glow=.13); s.strip("roof", 128, 8., (.42+.05*soft(G, 128, 40, 5, 3))[..., None]*np.array((1, .96, .9)), .85)
        s.strip("wall2", 192, 6., _marble(G, 192, (.36, .29, .23), (.62, .52, .42), 4, 61, .2), .25, glow=.13)
    s.flat("pane", (22, 24, 30), .12); s.flat("pane_lit", (255, 205, 135), .4, glow=.7); s.flat("black", (14, 14, 15), .4); s.flat("grey", (120, 122, 124), .6); s.flat("dark", (38, 33, 28), .5); s.flat("gold", (190, 135, 62), .3, .6)
    s.write(.3); return s.name
def inside():
    """the rooms: Room_Sheet, the same file for every building of every district, with its glow map (rooms look lit without lamps)"""
    s = Sheet("Room_Sheet"); y, x = np.mgrid[0:G, 0:G]
    s.strip("floor", 192, 6., _marble(G, 192, (.86, .80, .71), (.55, .48, .42), 4, 23), .18, glow=.30)
    pl = lambda h, c, k, n: np.array(c)*((.80+.3*soft(G, h, 4, 40, n))*(1-.45*((y[:h]*k/h) % 1 < .06)))[..., None]
    s.strip("boards", 128, 4., pl(128, (.50, .33, .19), 6, 5), .4, glow=.30); s.strip("ceiling", 64, 8., (.95+.03*soft(G, 64, 20, 2, 9))[..., None]*np.array((.98, .93, .84)), .8, glow=.42)
    s.strip("plaster", 128, 6., (.95+.05*soft(G, 128, 9, 2, 13))[..., None]*np.array((.93, .85, .73)), .8, glow=.42)
    sl = (x[:128] % 16 < 11); s.strip("slats", 128, 4., np.array((.46, .29, .16))*(.35+.65*sl)[..., None]*(.9+.15*soft(G, 128, 30, 2, 17))[..., None], .5, height=.3+.6*sl, glow=.34)
    for k, c, r, g in (("white", (238, 232, 222), .5, .34), ("cream", (222, 206, 182), .7, .32), ("black", (20, 19, 19), .4, .1), ("dark", (52, 42, 35), .5, .2), ("wood", (112, 74, 44), .5, .26), ("gold", (200, 145, 70), .3, .35),
                       ("red", (176, 22, 20), .22, .30), ("yellow", (226, 158, 20), .22, .30), ("blue", (22, 62, 150), .22, .30), ("silver", (182, 186, 192), .22, .30), ("orange", (214, 88, 18), .22, .30), ("green", (28, 92, 58), .3, .28),
                       ("teal", (32, 88, 86), .9, .28), ("cognac", (142, 74, 34), .6, .28), ("rose", (196, 140, 134), .9, .28), ("leaf", (52, 98, 40), .9, .30), ("leaf2", (84, 130, 52), .9, .32), ("glass", (58, 62, 70), .1, .16),
                       ("lampshade", (255, 214, 150), .6, .95), ("tyre", (24, 24, 25), .8, .08), ("rim", (170, 172, 176), .3, .2), ("navy", (30, 38, 62), .8, .22), ("grey", (128, 124, 118), .6, .28), ("lit", (255, 236, 200), .5, 1.)): s.flat(k, c, r, 0, g)
    r = np.random.RandomState(4); yy, xx = np.mgrid[0:64, 0:64]
    def goods(rows, cols, pal, back):
        a = np.ones((64, 64, 3))*np.array(back)/255; H, W = 64//rows, 64//cols
        for i in range(rows):
            a[i*H:i*H+2] = np.array((120, 82, 48))/255
            for j in range(cols):
                h, w = int(H*r.uniform(.45, .8)), int(W*r.uniform(.5, .8)); x0 = j*W+(W-w)//2; a[i*H+2:i*H+2+h, x0:x0+w] = np.array(pal[r.randint(len(pal))])/255
        return a
    bags = ((150, 40, 34), (30, 30, 32), (196, 150, 90), (60, 92, 86), (222, 206, 184), (120, 74, 42)); s.flat("goods", 0, .6, 0, .42, art=goods(4, 5, bags, (236, 214, 176)))
    s.flat("bottles", 0, .3, 0, .45, art=goods(4, 11, ((70, 110, 60), (150, 80, 30), (200, 160, 80), (110, 30, 30), (210, 220, 220)), (196, 140, 76)))
    s.flat("books", 0, .7, 0, .34, art=goods(5, 13, ((130, 40, 36), (40, 66, 96), (200, 180, 140), (56, 84, 60), (190, 130, 50), (50, 44, 42)), (92, 60, 38)))
    sun = np.hypot(xx-40, yy-42) < 10; hill = yy < 20+9*np.sin(xx/9); a = np.ones((64, 64, 3))*np.array((226, 196, 150))/255; a[sun] = np.array((190, 60, 40))/255; a[hill] = np.array((44, 62, 74))/255; s.flat("art1", 0, .6, 0, .42, art=a)
    a = np.ones((64, 64, 3))*np.array((236, 226, 208))/255; a[(xx-22)**2+(yy-30)**2 < 230] = np.array((36, 84, 88))/255; a[(np.abs(xx-42) < 9) & (yy > 14) & (yy < 50)] = np.array((206, 146, 62))/255; s.flat("art2", 0, .6, 0, .42, art=a)
    a = np.ones((64, 64, 3))*np.array((18, 30, 48))/255; a[(yy % 9 < 4) & (xx > 8) & (xx < 20+(yy*7) % 36)] = np.array((110, 190, 230))/255; s.flat("screen", 0, .2, 0, .8, art=a)
    s.write(.3); return s.name

class Part(Piece):
    """a quick.py Piece whose patterns come from the shared sheets"""
    def __init__(self, name, fix=None): super().__init__(name); self.fix = fix or {}
    def pattern(self, colour, a, b):
        if self.up and colour in ("wall", "wall2", "base"): a, b = b, a                              # walls: rows of bricks stay level on narrow pillars too
        t, x, y, w, h, m = REG[self.fix.get(colour, colour)]; a0, b0 = min(a), min(b); da, db = max(a)-a0, max(b)-b0
        if m is None: return [((x+w/2)/G, (y+h/2)/G)]*len(a)
        if m < 0: return [((x+1+(w-2)*(s-a0)/da)/G, (y+1+(h-2)*(q-b0)/db)/G) for s, q in zip(a, b)]
        high = m*(h-4)/G; k = max(1, db/high); o = (a0*.37+b0*.61) % 1*(high*k-db); return [(s/m/k, (y+2+(q-b0+o)/k*G/m)/G) for s, q in zip(a, b)]      # strips repeat along the longer side
    def picture(self, colour, p):
        """a picture (goods, bottles, books, art1, art2, screen) on the flat corner points p: lower left, lower right, upper right, upper left as seen"""
        _, x, y, w, h, _ = REG[colour]; n = len(self.v); f = len(self.f); self.v += [Vector(q) for q in p]; self.f.append([n, n+1, n+2, n+3]); self.uv.append([((x+1+(w-2)*u)/G, (y+1+(h-2)*v)/G) for u, v in Q4]); self.solids.append((f, f+1))

class Building:
    def __init__(self, w, d, floors, parapet=1.2, sill=.55, head=.70, plinth=.12, glow_lines=True):
        self.w, self.d = w/2-OUT, d/2-OUT; self.z = [0]
        for h in floors: self.z.append(self.z[-1]+h)
        self.top, self.n, self.sill, self.head, self.plinth, self.lines = self.z[-1]+parapet, len(floors), sill, head, plinth, glow_lines; self.faces, self.themes, self.depth = {}, {}, {}
        self.tex = outside(); inside(); self.body, self.rooms, self.light = Part("Body"), Part("Rooms"), Part("Trim_Light"); self.panels = Part("Panels"); self.runs = {}
    # ---- faces: u to the right seen from outside, out in front of the wall
    def half(self, face): return self.w if face in ("front", "back") else self.d
    def at(self, face, u, out, z): return {"front": (u, -self.d-out, z), "back": (-u, self.d+out, z), "right": (self.w+out, u, z), "left": (-self.w-out, -u, z)}[face]
    def on(self, face, piece, colour, u0, u1, o0, o1, z0, z1): piece.box(colour, self.at(face, u0, o0, z0), self.at(face, u1, o1, z1))
    def face(self, face, floors, bays):
        a, b = (int(floors), int(floors)) if "-" not in str(floors) else map(int, str(floors).split("-")); W = 2*self.half(face); k = W/sum(x[1] for x in bays)
        for f in range(a, b+1):
            u, out = -W/2, []
            for x in bays: out.append((x[0], u, u+x[1]*k, x[2] if len(x) > 2 else None)); u += x[1]*k
            self.faces[face, f] = out
    def room(self, floor, *themes, depth=None, **kw): self.themes[floor] = (themes, kw); self.depth[floor] = depth
    def _shell(self):
        B, L = self.body, self.light
        for face in ("front", "right", "back", "left"):
            H = self.half(face)
            for f in range(self.n):
                z0, z1 = self.z[f], self.z[f+1]; bays = self.faces.get((face, f)) or [("stone", -H, H, None)]; lo, hi = (z0+self.plinth, z1-self.head*.75) if f == 0 else (z0+self.sill, z1-self.head)
                run = None; inset = T_ if face in ("right", "left") else 0                       # corners: the side walls end behind the front and back walls
                cut = lambda u: max(-H+inset-.02, min(H-inset+.02, u))
                for kind, u0, u1, n in bays+[("end", 0, 0, None)]:                               # wall bands over and under the windows, one piece per row of bays
                    if kind in ("glass", "door"): run = (run[0] if run else u0, u1)
                    elif run:
                        a, b = cut(run[0]), cut(run[1]); g = "trim" if f == 0 else "wall"
                        self.on(face, B, g, a, b, -T_, 0, hi, z1+.01)
                        if f: self.on(face, B, "wall", a, b, -T_, 0, z0, lo); self.on(face, B, "trim", a, b, -T_-.03, .06, lo-.07, lo+.02)
                        self.on(face, B, "trim", a, b, -T_-.03, .06, hi-.02, hi+.08); run = None
                for kind, u0, u1, n in bays:
                    a, b = cut(u0), cut(u1); w = b-a
                    if kind == "stone": self.on(face, B, "wall", a, b, -T_, 0, z0, z1+.01)
                    elif kind == "win":
                        self.on(face, B, "wall", a, b, -T_, 0, z0, z1+.01); k = n or max(1, round(w/3)); s = w/k
                        for i in range(k):
                            c = a+s*(i+.5); q = min(.62, s*.32); r = np.random.RandomState(f*31+i*7+len(face)).rand()
                            self.on(face, B, "trim", c-q-.07, c+q+.07, -.05, .05, z0+(z1-z0)*.30, z0+(z1-z0)*.76); self.on(face, B, "pane_lit" if r < .4 else "pane", c-q, c+q, 0, .065, z0+(z1-z0)*.30+.07, z0+(z1-z0)*.76-.07)
                    elif kind == "fins":
                        self.on(face, B, "trim", a, b, -T_, -.06, z0, z1); k = max(2, round(w/.32)); s = w/k
                        for i in range(k+1): c = min(max(a+s*i, a+.05), b-.05); self.on(face, B, "trim", c-.05, c+.05, -.08, .05, z0, z1-(self.head*.75 if f == 0 else 0))
                        c = a+s*(k//2+.5); self.on(face, L, None, c-.03, c+.03, -.07, -.03, z0+.25, z1-self.head)
                    elif kind == "panel":
                        key = (face, round(u0, 3), round(u1, 3)); old = self.runs.get(key, []); 
                        if old and abs(old[-1][1]-z0) < .01: old[-1][1] = z1
                        else: old.append([z0, z1])
                        self.runs[key] = old
                    elif kind in ("glass", "door"):
                        k = n or max(1, round(w/1.5)); door = kind == "door"; r = -.14                 # the pane line lies 14 cm behind the wall
                        if door:
                            self.on(face, B, "trim", a, a+.28, -T_, .08, z0, hi); self.on(face, B, "trim", b-.28, b, -T_, .08, z0, hi); dz = z0+min(3.3, (hi-z0)*.80); self.on(face, B, "trim", a+.2, b-.2, r-.06, r+.06, dz, dz+.16)
                            for q in (a+.32, b-.32): self.on(face, L, None, q-.035, q+.035, r-.02, r+.10, z0+.2, hi-.05)
                            a, b = a+.36, b-.36; k = n or 4; s = (b-a)/k
                            for i in range(k):                                                         # leaves: frame, handle
                                for q in (a+s*i+.045, a+s*(i+1)-.045): self.on(face, B, "trim", q-.04, q+.04, r-.03, r+.03, z0+.01, dz+.02)
                                self.on(face, B, "trim", a+s*i+.04, a+s*(i+1)-.04, r-.03, r+.03, z0+.01, z0+.16); q = a+s*(i+1)-.095 if i % 2 == 0 else a+s*i+.095; self.on(face, B, "black", q-.02, q+.02, r+.02, r+.10, z0+.9, z0+2.1)
                            continue
                        for i in range(k+1): q = a+w*i/k; q = min(max(q, a+.04), b-.04); self.on(face, B, "trim", q-.04, q+.04, r-.05, r+.05, lo-.02, hi)
                        if f == 0: self.on(face, B, "trim", a, b, -T_, .03, z0, lo)
                        if self.lines: self.on(face, L, None, a+.06, b-.06, -T_-.10, -T_-.015, hi-.07, hi+.03)            # warm line behind the top of the glass
                if f == 0: self.on(face, B, "trim", cut(-H), cut(H), -.05, .09, z1-.20, z1+.14); [self.on(face, B, "base", cut(u0), cut(u1), -.05, .06, 0, .35) for kind, u0, u1, n in bays if kind in ("stone", "win")]
                elif any(x[0] in ("stone", "win") for x in bays):
                    for kind, u0, u1, n in bays:
                        if kind in ("stone", "win"): self.on(face, B, "trim", cut(u0), cut(u1), -.05, .06, z0-.05, z0+.04)
            zt = self.z[-1]; self.on(face, B, "wall", cut(-H), cut(H), -T_, 0, zt, self.top-.06); self.on(face, B, "trim", cut(-H), cut(H), -T_-.02, .07, self.top-.08, self.top); self.on(face, B, "trim", cut(-H), cut(H), -.05, .06, zt-.02, zt+.07)
        for (face, u0, u1), rows in self.runs.items():                                             # tall bronze panels, one per row of floors
            H = self.half(face); inset = T_ if face in ("right", "left") else 0; u0, u1 = max(u0, -H+inset), min(u1, H-inset)
            for z0, z1 in rows:
                if abs(z1-self.z[-1]) < .01: z1 += (self.top-z1)*.62
                self.on(face, B, "dark", u0, u1, -T_, .02, z0, z1); self.on(face, B, "trim", u0, u0+.10, -.05, .095, z0, z1); self.on(face, B, "trim", u1-.10, u1, -.05, .095, z0, z1)
                self.on(face, B, "trim", u0+.08, u1-.08, -.05, .09, z1-.12, z1-.004); self.on(face, B, "trim", u0+.08, u1-.08, -.05, .09, z0+.004, z0+.12)
                n, f = len(self.panels.v), len(self.panels.f); self.panels.v += [Vector(self.at(face, u, .026, z)) for u, z in ((u0+.09, z0+.1), (u1-.09, z0+.1), (u1-.09, z1-.1), (u0+.09, z1-.1))]
                self.panels.f.append([n, n+1, n+2, n+3]); s = 2.97; m = 2.395; self.panels.uv.append([(.03+u/s*.94, v/m*.8) for u, v in ((0, 0), (min(u1-u0-.18, s), 0), (min(u1-u0-.18, s), z1-z0-.2), (0, z1-z0-.2))]); self.panels.solids.append((f, f+1))
        w, d = self.w, self.d; zr = self.z[-1]+.10; B.box("roof", (-w+.1, -d+.1, zr-.12), (w-.1, d-.1, zr)); h = self.top-zr
        for x, y, a, b in ((-.45, .35, 1.5, 1.1), (.05, .45, 1.1, .8), (.5, .1, 1.3, 1.3)):          # roof units, below the wall's top
            if w > 3: B.box("grey", (x*w-a/2, y*d-b/2, zr-.03), (x*w+a/2, y*d+b/2, zr+max(.35, h*.72))); B.cyl("black", (x*w, y*d, zr+max(.35, h*.72)-.02), (x*w, y*d, zr+max(.35, h*.72)+.03), min(a, b)*.36, 10)
        if self.body.f: B.box("base", (-w+.05, -d+.05, .0), (w-.05, d-.05, .03))
    # ---- rooms
    def _rooms(self):
        R, L = self.rooms, self.light; w, d = self.w-T_, self.d-T_
        self.backs = []
        for f in range(self.n):
            lit = {k: [x for x in self.faces.get((k, f), []) if x[0] in ("glass", "door")] for k in ("front", "right", "left", "back")}
            if not any(lit.values()): continue
            if lit["back"]: sys.exit("STOP: windows with a room at the back are not possible; use win or stone on the back")
            z0, z1 = self.z[f]+(.03 if f == 0 else .10), self.z[f+1]-.06; ht = z1-z0; y0 = -d
            need = max([x[2]+self.d for x in lit["right"]]+[-x[1]+self.d for x in lit["left"]]+[0]); y1 = min(d, -self.d+max(self.depth.get(f) or (7.5 if f == 0 else 5.5), need+.1)); self.backs.append(y1); themes, kw = self.themes.get(f, (("lounge",), {}))
            R.box("floor" if f == 0 else "boards", (-w-.02, y0-.10, max(.004, z0-.08)), (w+.02, y1+.05, z0)); R.box("ceiling", (-w-.02, y0-.02, z1), (w+.02, y1+.05, z1+.05)); R.box("plaster", (-w-.02, y1, z0-.02), (w+.02, y1+.12, z1+.02))
            for face, s in (("right", 1), ("left", -1)):                                            # side walls where there is no window
                cuts = sorted((min(x[1]*s, x[2]*s), max(x[1]*s, x[2]*s)) for x in lit[face]); y = y0
                for a, b in cuts+[(y1, y1)]:
                    if a-y > .15: R.box("plaster", (s*(w-.05), y, z0-.02), (s*(w+.01), min(a, y1)+.01, z1+.02))
                    y = max(y, b)
            k = len(themes); W = 2*w
            for i, t in enumerate(themes):
                a, b = -w+W*i/k, -w+W*(i+1)/k
                if i: R.box("slats", (a-.06, y0+1.2, z0-.02), (a+.06, y1+.02, z1+.02))
                Room(self, f, a+.12, b-.12, y0+.25, y1, z0, z1, i).fill(t, **kw)
    def _prune(self):
        """leaves out faces nobody can see: undersides on the floor, insides of the walls, backs of the rooms"""
        side = any(x[0] in ("glass", "door") for k in ("right", "left") for f in range(self.n) for x in self.faces.get((k, f), [])); w, d = self.w-T_+.012, self.d-T_+.012
        def drop(piece, hide):
            f2, u2, s2 = [], [], []
            for a, b in piece.solids:
                n = len(f2)
                for i in range(a, b):
                    p = [piece.v[j] for j in piece.f[i]]; q = (p[1]-p[0]).cross(p[2]-p[0]); c = sum(p, Vector())/len(p)
                    if q.length < 1e-12 or not hide(q.normalized(), c, p): f2.append(piece.f[i]); u2.append(piece.uv[i])
                if len(f2) > n: s2.append((n, len(f2)))
            piece.f, piece.uv, piece.solids = f2, u2, s2
        base = lambda z: max((q for q in self.z[:-1] if q <= z+.03), default=0)
        def body(n, c, p):
            if n.z < -.9 and c.z < .06: return True
            return (n.y > .9 and abs(c.y+d) < .05) or (n.y < -.9 and abs(c.y-d) < .05) or (n.x > .9 and abs(c.x+w) < .05) or (n.x < -.9 and abs(c.x-w) < .05)
        def rooms(n, c, p):
            if n.z < -.9 and c.z-base(c.z) < .11: return True
            if n.z > .9 and any(abs(c.z-z+.01) < .035 for z in self.z[1:]): return True                  # top of the ceiling
            return n.y > .9 and (not side or any(abs(c.y-y) < .14 and c.y > y-.03 for y in self.backs))
        drop(self.body, body); drop(self.rooms, rooms)
    def finish(self, mirror=False):
        self._shell(); self._rooms(); self._prune(); P4 = [self.body, self.panels, self.rooms, self.light]; src = os.path.join(HERE_, "..", "Deal_LightPanel", "Export")
        if not self.panels.f:                                                                       # no panel in this design: a small one on the roof side keeps the part
            z = self.top-.3; self.panels.v += [Vector((x, self.d-T_-.025, q)) for x, q in ((.2, z-.2), (-.2, z-.2), (-.2, z), (.2, z))][::-1]; self.panels.f.append([0, 1, 2, 3]); self.panels.uv.append([(.4, .4), (.5, .4), (.5, .5), (.4, .5)]); self.panels.solids.append((0, 1))
        for k in ("", "_Normal", "_Rough", "_Metal", "_Emissive"):
            shutil.copy(os.path.join(src, "Deal_LightPanel%s.png" % k), TEX); k == "_Emissive" and shutil.copy(os.path.join(src, "Deal_LightPanel_Emissive.png"), os.path.join(ROOT, "Build"))
        if mirror:
            for p in P4: p.v = [Vector((-q.x, q.y, q.z)) for q in p.v]; p.f = [f[::-1] for f in p.f]; p.uv = [u[::-1] for u in p.uv]
        want = next(m["texture"] for m in P["materials"].values() if m.get("texture") and m["texture"] not in ("Room_Sheet.png", "Deal_LightPanel.png"))
        if want != self.tex+".png": sys.exit("STOP: prop.json must use %s.png as the outside texture" % self.tex)
        finish(*P4)

class Room:
    """furniture for the space x0..x1, y0 (window) .. y1 (back wall), floor z0, ceiling z1. Low polygon, seen from the street."""
    def __init__(self, b, f, x0, x1, y0, y1, z0, z1, i): self.R, self.L, self.f, self.x0, self.x1, self.y0, self.y1, self.z0, self.z1, self.r = b.rooms, b.light, f, x0, x1, y0, y1, z0, z1, np.random.RandomState(f*10+i+1); self.w, self.d, self.cx = x1-x0, y1-y0, (x0+x1)/2
    def b(self, c, x0, y0, z0, x1, y1, z1): self.R.box(c, (x0, y0, self.z0+z0-(.01 if z0 == 0 else 0)), (x1, y1, self.z0+z1))
    def cyl(self, c, x, y, z0, z1, r, r2=None, n=10): self.R.cyl(c, (x, y, self.z0+z0-(.01 if z0 == 0 else 0)), (x, y, self.z0+z1), r, n, r2)
    def spread(self, step, edge=.6): n = max(1, int((self.w-2*edge)//step)+1); s = (self.w-2*edge)/n; return [self.x0+edge+s*(i+.5) for i in range(n)]
    def plant(self, x, y, h=1.7):
        self.cyl("white", x, y, 0, h*.30, .20, .27, 8); self.cyl("wood", x, y, h*.28, h*.55, .03, n=4)
        for i, (dx, dy, q, s) in enumerate(((0, 0, .72, .36), (.16, -.10, .52, .26), (-.17, .08, .58, .27))): z = self.z0+h*q; k = h*s; self.R.turned("leaf" if i % 2 else "leaf2", [(0, -k*.55), (k*.62, -k*.05), (k*.42, k*.45), (0, k*.75)], (x+dx*h*.6, y+dy*h*.6, z), 6)
    def sofa(self, x, y, c="teal", w=2.0, face=-1):
        """face -1: looks to the window, 1: to the back wall"""
        s = face; self.b(c, x-w/2, y-.42, .12, x+w/2, y+.42, .42); self.R.box(c, (x-w/2, y-s*.45, self.z0+.13), (x+w/2, y-s*.20, self.z0+.86))
        for q in (-1, 1): self.R.box(c, (x+q*(w/2-.02), y-.43, self.z0+.11), (x+q*(w/2+.17), y+.43, self.z0+.62))
        self.b("dark", x-w/2+.1, y-.34, 0, x+w/2-.1, y+.34, .14)
    def table(self, x, y, c="white", r=.45, h=.42): self.cyl("gold", x, y, 0, h, r*.35, r*.12, 8); self.cyl(c, x, y, h-.02, h+.05, r, n=12)
    def chair(self, x, y, c="cognac", s=1): self.b(c, x-.23, y-.23, .40, x+.23, y+.23, .50); self.R.box(c, (x-.23, y+s*.17, self.z0+.46), (x+.23, y+s*.24, self.z0+.95)); self.cyl("black", x, y, 0, .42, .20, .04, 6)
    def art(self, x, k=0, w=1.5, h=1.1, z=1.35):
        y = self.y1; self.b("gold", x-w/2-.05, y-.05, z-.05, x+w/2+.05, y+.02, z+h+.05); self.R.picture(("art1", "art2")[k % 2], [(x-w/2, y-.056, self.z0+z), (x+w/2, y-.056, self.z0+z), (x+w/2, y-.056, self.z0+z+h), (x-w/2, y-.056, self.z0+z+h)])
    def wall_shelf(self, x, w=1.6, h=2.2, pic="goods"):
        y = self.y1; self.b("wood", x-w/2-.06, y-.36, 0, x+w/2+.06, y+.02, h+.08); q = [(x-w/2, y-.366), (x+w/2, y-.366)]; n = max(1, round(w/1.6))
        for i in range(n): a, b = x-w/2+w*i/n, x-w/2+w*(i+1)/n; self.R.picture(pic, [(a, y-.366, self.z0+.12), (b, y-.366, self.z0+.12), (b, y-.366, self.z0+h), (a, y-.366, self.z0+h)])
    def pendant(self, x, y, drop=1.1, r=.22): z = self.z1; self.R.box("black", (x-.012, y-.012, z-drop-.05), (x+.012, y+.012, z+.01)); self.R.turned("lampshade", [(r, -drop-.26), (r*.45, -drop)], (x, y, z), 8)
    def lamp(self, x, y): self.cyl("gold", x, y, 0, 1.45, .13, .02, 6); self.cyl("lampshade", x, y, 1.40, 1.72, .22, .14, 8)
    def car(self, x, y, c="red", turn=0):
        """sports car of our own on a marble step, 4.3 m, nose to the left; turn in degrees"""
        n = len(self.R.v); z = .30; self.b("white", x-2.45, y-1.15, 0, x+2.45, y+1.15, .30); m = len(self.R.v); X = lambda q: [(x+a, self.z0+z+b) for a, b in q]
        self.R.prism(c, X(((-2.12, .22), (-2.16, .46), (-1.75, .66), (-.95, .80), (1.30, .88), (2.02, .84), (2.12, .62), (2.08, .24))), y-.90, y+.90)
        self.R.prism("glass", X(((-1.02, .76), (-.22, 1.17), (.52, 1.20), (1.50, .84))), y-.70, y+.70); self.R.prism(c, X(((-.30, 1.15), (-.20, 1.195), (.52, 1.235), (.78, 1.13), (.55, 1.15))), y-.66, y+.66)
        for a in (-1.32, 1.34):
            for s in (-1, 1): self.R.cyl("tyre", (x+a, y+s*.70, self.z0+z+.32), (x+a, y+s*.925, self.z0+z+.32), .33, 12); self.R.cyl("rim", (x+a, y+s*.90, self.z0+z+.32), (x+a, y+s*.94, self.z0+z+.32), .22, 8)
        self.R.prism("black", X(((-2.17, .26), (-2.185, .38), (-2.0, .40), (-2.0, .26))), y-.55, y+.55)
        for s in (-1, 1): self.R.box("lit", (x-2.05, y+s*.58, self.z0+z+.49), (x-1.80, y+s*.82, self.z0+z+.60)); self.R.box("red" if c != "red" else "orange", (x+2.05, y+s*.45, self.z0+z+.62), (x+2.13, y+s*.82, self.z0+z+.72))
        if turn:
            q = Matrix.Rotation(radians(turn), 3, 'Z'); o = Vector((x, y, 0))
            for i in range(m, len(self.R.v)): self.R.v[i] = q@(self.R.v[i]-o)+o
    def desk(self, x, y, w=2.6): self.b("white", x-w/2, y-.35, 0, x+w/2, y+.35, 1.02); self.b("gold", x-w/2-.03, y-.38, .98, x+w/2+.03, y+.38, 1.06); self.b("gold", x-w/2-.02, y-.37, .05, x+w/2+.02, y+.37, .12)
    def coves(self):
        z = self.z1; y = self.y1-.10; self.L.box(None, (self.x0+.2, y, z-.12), (self.x1-.2, y+.115, z-.06)); self.L.box(None, (self.x0+.5, self.y0+self.d*.45, z-.03), (self.x1-.5, self.y0+self.d*.45+.07, z+.01))
    def fill(self, theme, colour="red", **kw):
        if theme not in Room.THEMES: sys.exit("STOP: no room called %s; there are %s" % (theme, ", ".join(Room.THEMES)))
        self.coves(); Room.THEMES[theme](self, colour)
    # ---- themes; everything adapts to the width of the room
    def showroom(s, c):
        s.R.box("slats", (s.x0+.3, s.y1-.06, s.z0), (s.x1-.3, s.y1+.02, s.z1-.3)); n = max(1, int(s.w//7.5)); cols = [c]+[k for k in ("silver", "yellow", "blue") if k != c]
        xs = [s.x0+3.0]+([s.x1-3.0] if n > 1 else []); [s.car(x, s.y0+1.75, cols[i % 4]) for i, x in enumerate(xs)]; s.desk(s.cx, s.y1-1.4); s.art(s.cx, 0, 2.2, 1.3, 1.6)
        for x in (s.x0+.6, s.x1-.6): s.plant(x, s.y0+.5, 2.0) if s.w > 9 else None
        if s.w > 9: s.sofa(s.x0+2.2, s.y1-1.0, "teal"); s.sofa(s.x1-2.2, s.y1-1.0, "cognac"); s.pendant(s.cx-.5, s.y1-1.5); s.pendant(s.cx+.5, s.y1-1.5)
    def lobby(s, c):
        s.R.box("slats", (s.cx-2.2, s.y1-.06, s.z0), (s.cx+2.2, s.y1+.02, s.z1-.3)); s.desk(s.cx, s.y1-1.5, min(3.2, s.w*.5)); s.art(s.cx, 1, 2.2, 1.3, 1.6)
        for x in (s.x0+.7, s.x1-.7): s.plant(x, s.y1-.7, 2.2)
        if s.w > 6:
            for q, k in ((-1, "teal"), (1, "cognac")): x = s.cx+q*(s.w/2-1.7); s.sofa(x, s.y0+2.6, k, 1.9); s.table(x, s.y0+1.5)
        [s.pendant(s.cx+q, s.y1-1.6, .9) for q in (-.8, 0, .8)]
    def boutique(s, c):
        [s.wall_shelf(x, 1.6) for x in s.spread(2.6)]
        for i, x in enumerate(s.spread(2.4, .4)):
            if i % 2: s.b("white", x-.55, s.y0+1.3, 0, x+.55, s.y0+2.0, .82); [s.b(k, x+o-.13, s.y0+1.5, .81, x+o+.13, s.y0+1.72, .81+h) for k, o, h in (("cognac", -.33, .26), ("red", 0, .34), ("navy", .33, .24))]
            else:                                                          # clothes rail
                y = s.y0+1.2; [s.b("gold", x+q-.02, y-.02, 0, x+q+.02, y+.02, 1.55) for q in (-.6, .6)]; s.b("gold", x-.62, y-.018, 1.52, x+.62, y+.018, 1.56)
                for j, k in enumerate(("navy", "cream", "red", "teal", "black", "rose")): q = x-.45+j*.18; s.b(k, q-.05, y-.22, .62 if j % 2 else .5, q+.05, y+.22, 1.53)
        s.pendant(s.cx, s.y0+2.4)
    def jewellery(s, c):
        s.R.box("slats", (s.x0+.2, s.y1-.06, s.z0), (s.x1-.2, s.y1+.02, s.z1-.3)); s.art(s.cx, 1, 1.4)
        for x in s.spread(1.9, .3): s.b("dark", x-.65, s.y0+1.2, 0, x+.65, s.y0+1.75, .80); s.b("lit", x-.58, s.y0+1.27, .78, x+.58, s.y0+1.68, .84); [s.cyl("gold", x+q, s.y0+1.45, .83, 1.0, .05, .02, 6) for q in (-.35, 0, .35)]; s.pendant(x, s.y0+1.45, 1.3, .15)
    def lounge(s, c):
        for i, x in enumerate(s.spread(3.6, .3)): s.sofa(x, s.y0+2.7, ("teal", "cognac", "rose")[(i+s.f) % 3]); s.table(x, s.y0+1.55); s.lamp(x+1.45, s.y0+2.8) if i % 2 == 0 else s.plant(x+1.5, s.y0+2.4); s.art(x, i+s.f)
        s.plant(s.x0+.5, s.y0+.6, 1.5); s.plant(s.x1-.5, s.y0+.6, 1.5)
    def gallery(s, c):
        [s.art(x, i, 1.7, 1.4, 1.1) for i, x in enumerate(s.spread(2.6))]
        for i, x in enumerate(s.spread(3.0)): s.b("white", x-.3, s.y0+1.5, 0, x+.3, s.y0+2.1, .95); s.R.turned(("gold", "teal", "white")[i % 3], [(.05, .93), (.22, 1.2), (.08, 1.5), (.16, 1.72), (0, 1.85)], (x, s.y0+1.8, s.z0), 8)
    def salon(s, c):
        for i, x in enumerate(s.spread(1.7, .3)): s.b("gold", x-.42, s.y1-.06, .75, x+.42, s.y1+.02, 2.25); s.b("silver", x-.36, s.y1-.075, .81, x+.36, s.y1+.02, 2.19); s.b("white", x-.5, s.y1-.42, .72, x+.5, s.y1+.02, .80); s.chair(x, s.y1-1.05, ("rose", "cream")[i % 2], -1)
        s.sofa(s.x0+1.4, s.y0+1.4, "rose", 1.7); s.plant(s.x1-.6, s.y0+.8); s.pendant(s.cx, s.y0+2.0)
    def restaurant(s, c):
        w = min(4.0, s.w*.6); s.wall_shelf(s.cx, w, 2.3, "bottles"); s.b("dark", s.cx-w/2, s.y1-1.55, 0, s.cx+w/2, s.y1-1.1, 1.05); s.b("gold", s.cx-w/2-.04, s.y1-1.6, 1.03, s.cx+w/2+.04, s.y1-1.05, 1.09)
        for i, x in enumerate(s.spread(2.1, .3)): s.table(x, s.y0+1.4, "white", .42, .74); s.chair(x-.72, s.y0+1.4, "cognac"); s.chair(x+.72, s.y0+1.4, "cognac"); s.pendant(x, s.y0+1.4, 1.0, .18)
    def cafe(s, c): s.restaurant(c); s.plant(s.x0+.4, s.y0+.5, 1.4); s.plant(s.x1-.4, s.y0+.5, 1.4)
    def office(s, c):
        for i, x in enumerate(s.spread(2.3, .3)):
            y = s.y0+1.6; s.b("wood", x-.8, y-.38, .70, x+.8, y+.38, .76); [s.b("black", x+q-.03, y-.33, 0, x+q+.03, y+.33, .72) for q in (-.72, .72)]; s.b("black", x-.33, y-.02, .86, x+.33, y+.02, 1.28); s.b("black", x-.04, y, .74, x+.04, y+.04, .9)
            s.R.picture("screen", [(x-.31, y+.026, s.z0+.88), (x+.31, y+.026, s.z0+.88), (x+.31, y+.026, s.z0+1.26), (x-.31, y+.026, s.z0+1.26)][::-1]); s.chair(x, y+.75, "navy")
        for i, x in enumerate(s.spread(3.4)): s.wall_shelf(x, 1.6, 2.0, "books") if i % 2 == 0 else s.art(x, i)
        s.plant(s.x1-.5, s.y1-.8)
    def hotel(s, c):
        for i, x in enumerate(s.spread(4.0, .2)):
            s.R.box("slats", (x-1.5, s.y1-.06, s.z0), (x+1.5, s.y1+.02, s.z0+1.7)); s.b("dark", x-.95, s.y1-2.15, 0, x+.95, s.y1, .32); s.b("white", x-.92, s.y1-2.12, .30, x+.92, s.y1-.1, .58); s.b("teal" if i % 2 else "cognac", x-.94, s.y1-2.14, .55, x+.94, s.y1-1.35, .62)
            [s.b("cream", x+q-.38, s.y1-.55, .56, x+q+.38, s.y1-.15, .74) for q in (-.46, .46)]; [(s.b("wood", x+q-.2, s.y1-.45, 0, x+q+.2, s.y1, .5), s.cyl("lampshade", x+q, s.y1-.22, .49, .85, .15, .10, 8)) for q in (-1.25, 1.25)]
        s.sofa(s.x0+1.4, s.y0+1.1, "rose", 1.4)
    def home(s, c): s.sofa(s.cx-s.w*.2, s.y0+2.6, "teal"); s.table(s.cx-s.w*.2, s.y0+1.5); s.wall_shelf(s.x1-1.3, 1.6, 2.0, "books"); s.art(s.cx-s.w*.2, s.f); s.plant(s.x0+.5, s.y0+.7); s.lamp(s.cx+s.w*.1, s.y1-.6)
    def empty(s, c): pass
    THEMES = {f.__name__: f for f in (showroom, lobby, boutique, jewellery, lounge, gallery, salon, restaurant, cafe, office, hotel, home, empty)}
