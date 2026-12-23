# Shinbaya towers (rules and sizes: SHINBAYA_BUILDINGS.md). sheet(), cell(), Hub and check() are shared with Shin_ScreenBlock; build() is Shin_NeonTower: V1 glass front, V2 single windows, after Maaz's two pictures. Metres, front -Y.
# DRAFT sheet: the shared Shinbaya_Sheet.png comes with the owner's Shin_SlimShops. Until then sheet() makes a stand-in; to change over, only CELL and cell() change.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriLamps"))
from kit import *
import bmesh, random
DRAFT, N = "Shin_Tower_Draft.png", 1024
CELL = {"glass": (0, 512, 512, 512), "wall": (512, 512, 512, 512), "stone": (0, 256, 512, 256), "roof": (512, 256, 256, 256), "fan": (768, 256, 256, 256),      # x, y from the bottom left, width, height in pixels
        "metal": (0, 128, 512, 128), "shutter": (512, 128, 256, 128), "door": (768, 128, 128, 128), "vent": (896, 128, 128, 128), "dark": (0, 0, 256, 128), "louvre": (256, 0, 256, 128), "shop": (512, 0, 512, 128)}
def cell(name, a, b): x, y, w, h = CELL[name]; return ((x+1+min(max(a, 0), 1)*(w-2))/N, (y+1+min(max(b, 0), 1)*(h-2))/N)
import kit; kit.S = lambda s, a, b: cell(s, abs(a)*.12 % 1, .2+.6*b)      # the kit's bars take their pattern from this sheet too
Q4 = ((0, 0), (1, 0), (1, 1), (0, 1))
W, H, FLOOR, SHOP = 8.96, 78.40, 3.50, 4.20                            # half width and height of the walls, floors
R = 8.76                                                               # half width of the shaft: a little inside the walls, so its neon stays inside the limits
LIMIT = {"side": .12, "back": .40, "low": .30, "front": 1.20, "up": 4.00}

def sheet():
    g = np.random.RandomState(4); px, hgt, rgh = np.ones((N, N, 4)), np.full((N, N), .5), np.full((N, N), .7)
    def c(name): x, y, w, h = CELL[name]; return (slice(y, y+h), slice(x, x+w)), *np.meshgrid((np.arange(w)+.5)/w, (np.arange(h)+.5)/h)
    def put(q, col, h, r): px[q][..., :3] = col; hgt[q] = h; rgh[q] = r
    def grain(shape, a): return (1-a+2*a*g.rand(*shape))[..., None]
    q, x, y = c("glass"); i, k = (x*12).astype(int), (y*5).astype(int); fx, fz = x*12 % 1, y*5 % 1*FLOOR      # 12 panes by 5 floors: spandrel below, window above
    tone = g.uniform(.8, 1.25, (5, 12))[k, i][..., None]; pane = np.array((.085, .135, .175))*tone*(.8+.45*(fz/FLOOR))[..., None]; pane = np.where((g.rand(5, 12) < .16)[k, i][..., None], pane*np.array((.8, 1.5, 1.45)), pane)
    span = fz < .95; line = (fx < .035) | (fx > .965) | (np.abs(fz-.95) < .05) | (fz < .05) | (fz > FLOOR-.05); col = np.where(span[..., None], np.array((.095, .115, .14))*(.9+.2*tone), pane); col = np.where(line[..., None], np.array((.20, .22, .25)), col)
    put(q, col*grain(x.shape, .02), .4+.3*line+.1*span, np.where(line, .5, np.where(span, .4, .2)))
    q, x, y = c("wall"); i, k = (x*6).astype(int), (y*5).astype(int); fx, fz = (x*6 % 1-.5)*2.92, y*5 % 1*FLOOR      # 6 windows by 5 floors, each 1.3 x 2.05 with frame and sill
    win = (np.abs(fx) < .65) & (fz > .9) & (fz < 2.95); fr = (np.abs(fx) < .77) & (fz > .78) & (fz < 3.07) & ~win; sill = (np.abs(fx) < .88) & (fz > .62) & (fz <= .78); sash = win & (np.abs(fz-1.925) < .05)
    joint = (np.abs(np.abs(fx)-1.46) < .025) | (fz < .035) | (fz > FLOOR-.035); tone = g.uniform(.75, 1.3, (5, 6))[k, i]; col = np.array((.165, .178, .205))*grain(x.shape, .05)*(1-.35*joint)[..., None]
    gl = np.array((.075, .105, .135))*(tone*(.75+.25*fz))[..., None]; col = np.where(win[..., None], gl, col); col = np.where((fr | sash)[..., None], np.array((.095, .10, .115)), col); col = np.where(sill[..., None], np.array((.27, .285, .31)), col)
    put(q, col, .5-.35*win+.12*fr+.4*sill-.25*joint+.1*sash, np.where(win & ~sash, .22, .85))
    q, x, y = c("stone"); j = (np.abs(x*8 % 1-.5) > .485) | (np.abs(y*4 % 1-.5) > .48); t = g.uniform(.88, 1.12, (4, 8))[(y*4).astype(int), (x*8).astype(int)]; put(q, np.array((.205, .215, .235))*(t*(1-.4*j))[..., None]*grain(x.shape, .04), .6-.4*j, .75)
    q, x, y = c("roof"); j = (np.abs(x*4 % 1-.5) > .485) | (np.abs(y*4 % 1-.5) > .485); put(q, np.array((.225, .23, .24))*(1-.25*j)[..., None]*grain(x.shape, .08), .5-.2*j, .92)
    q, x, y = c("fan"); a, b = x*2 % 1-.5, y*2 % 1-.5; d = np.hypot(a, b); bl = np.sin(5*np.arctan2(b, a)+6*d) > .1; col = np.where((d < .38)[..., None], np.where(bl[..., None], np.array((.16, .165, .17)), np.array((.05, .05, .055))), np.array((.46, .475, .49)))
    col = np.where((d < .08)[..., None] | ((np.abs(d-.38) < .02)[..., None]), np.array((.30, .31, .32)), col); put(q, col, .5+.3*(d > .38), .6)
    q, x, y = c("metal"); put(q, np.array((.42, .435, .45))*grain(x.shape, .03)*(1-.3*(np.abs(x*6 % 1-.5) > .485))[..., None], .5, .5)
    q, x, y = c("shutter"); s = np.sin(2*pi*y*14); put(q, np.array((.30, .315, .33))*(1+.22*s)[..., None], .5+.4*s, .55)
    q, x, y = c("door"); e = (x < .06) | (x > .94) | (y > .95) | (np.abs(x-.5) < .015); kn = (np.abs(np.abs(x-.5)-.07) < .02) & (np.abs(y-.48) < .07); col = np.where(e[..., None], .09, np.array((.24, .26, .285))); put(q, np.where(kn[..., None], .6, col), .5-.3*e+.3*kn, .5)
    q, x, y = c("vent"); s = np.sin(2*pi*y*9); e = (np.minimum(x, 1-x) < .08) | (np.minimum(y, 1-y) < .08); put(q, np.where(e[..., None], .33, (.17+.13*s)[..., None])*np.ones(3), .5+.4*s*~e, .5)
    q, x, y = c("dark"); put(q, np.array((.075, .08, .092))*grain(x.shape, .03), .5, .45)
    q, x, y = c("louvre"); s = np.sin(2*pi*y*16); e = np.abs(x*4 % 1-.5) > .485; put(q, (np.array((.115, .122, .135))*(1+.5*s)[..., None])*(1-.4*e)[..., None], .5+.4*s, .55)
    q, x, y = c("shop"); e = (np.abs(x*6 % 1-.5) > .47) | (y > .95) | (y < .05); put(q, np.where(e[..., None], np.array((.19, .20, .215)), np.array((.07, .095, .115))*(.7+.6*y)[..., None]), .4+.3*e, np.where(e, .5, .2))
    maps(DRAFT, px, hgt, P["materials"]["sheet"], rough=rgh)
    # screen pictures, invented: _A light beams from the middle, _B soft colour clouds
    x, y = np.meshgrid((np.arange(1024)+.5)/512-1, (np.arange(512)+.5)/256-1); y *= .56; d = np.hypot(x, y); a = np.arctan2(y, x); r = np.random.RandomState(3); col = np.zeros(x.shape+(3,))
    C = np.array(((1, .25, .75), (.25, .5, 1), (.75, .3, 1), (.3, .85, 1), (1, .55, .9)))
    for _ in range(230): t, w, s, l = r.uniform(-pi, pi), r.uniform(.006, .035), r.uniform(.08, .7), r.uniform(.2, .7); da = np.abs((a-t+pi) % (2*pi)-pi); col += (np.clip(1-da/w, 0, 1)*np.clip(1-np.abs(d-s-l/2)/(l/2), 0, 1)**.7)[..., None]*C[r.randint(5)]*.8
    col += np.exp(-(d/.16)**2)[..., None]*np.array((1, .85, 1))+np.exp(-(d/.5)**2)[..., None]*np.array((.75, .2, .7))*.6+np.array((.09, .05, .22)); texs("Shin_Screen_A.png", col)
    x, y = (x+1)/2, y/1.12+.5; t = .5+.5*np.sin(3.2*x+2.6*y+1.3*np.sin(3*y+1)+1.1*np.sin(4*x-2*y)); t = (t*t*(3-2*t))[..., None]; texs("Shin_Screen_B.png", np.array((1, .56, .80))*t+np.array((.45, .80, .97))*(1-t))
def texs(name, col): maps(name, np.dstack([np.clip(col, 0, 1), np.ones(col.shape[:2])]), None, {"rough": .4})

class Hub(Faces):
    """glowing pieces: thin slivers (one triangle each) run from every piece to points on the middle axis inside the building, so the part is one connected piece"""
    LEVELS, ROOF = (10, 28, 46, 64, 77), 77.6
    def hub(s, a, b):
        if a[2] > s.ROOF-.2:                                           # above the roof: first down inside the parapet, or the sliver would lie on the roof
            c = Vector((0, 0, a[2]))-a; m = a+c.normalized()*.15; m.z = s.ROOF-.6; s.add([a, b, m], [(0, 0)]*3, (b-a).cross(m-a)); a, b = m, m+Z*.006
        z = (a[2]+b[2])/2; s.add([a, b, Vector((0, 0, min(s.LEVELS, key=lambda l: abs(l-z))))], [(0, 0)]*3, (b-a).cross(Z+X*.3))
    def chain(s): s.wire(*[(0, 0, z) for z in s.LEVELS])

def build(v):
    sheet(); rnd = random.Random(40+v); B, L, SH, A, C, SC = Faces(), Hub(), Hub(), Hub(), Hub(), Faces()      # Body, Windows, Shops, Neon_A, Neon_B, Screen
    side = [(Matrix.Rotation(k*pi/2, 3, 'Z')@-Y, Matrix.Rotation(k*pi/2, 3, 'Z')@X) for k in range(4)]      # outward and right-hand direction: 0 front, 1 right, 2 back, 3 left
    pt = lambda k, x, z, d: side[k][0]*d+side[k][1]*x+Z*z             # x to the right seen from outside, d from the middle axis
    def quad(F, k, x0, x1, z0, z1, d, name=None, uv=(0, 0, 1, 1)):
        q = [pt(k, x0, z0, d), pt(k, x1, z0, d), pt(k, x1, z1, d), pt(k, x0, z1, d)]
        F.add(q, [cell(name, uv[0]+(uv[2]-uv[0])*a, uv[1]+(uv[3]-uv[1])*b) for a, b in Q4] if name else Q4, side[k][0]); return q
    def glow(F, k, x0, x1, z0, z1, d): q = quad(F, k, x0, x1, z0, z1, d); F.hub(q[0], q[0]+Z*.006)
    def box(F, k, x0, x1, z0, z1, d0, d1, name=None, skip="", front=None):
        """box on side k between depths d0 and d1; skip: l r b t f k (left, right, bottom, top, front, back)"""
        n, r = side[k]; p = lambda a, b, c: pt(k, (x0, x1)[a], (z0, z1)[b], (d0, d1)[c]); u, w, t = x1-x0, z1-z0, d1-d0
        for c, q, m, (a, b) in (("f", (p(0, 0, 1), p(1, 0, 1), p(1, 1, 1), p(0, 1, 1)), n, (u, w)), ("k", (p(0, 0, 0), p(1, 0, 0), p(1, 1, 0), p(0, 1, 0)), -n, (u, w)), ("l", (p(0, 0, 0), p(0, 0, 1), p(0, 1, 1), p(0, 1, 0)), -r, (t, w)),
                                ("r", (p(1, 0, 0), p(1, 0, 1), p(1, 1, 1), p(1, 1, 0)), r, (t, w)), ("b", (p(0, 0, 0), p(1, 0, 0), p(1, 0, 1), p(0, 0, 1)), -Z, (u, t)), ("t", (p(0, 1, 0), p(1, 1, 0), p(1, 1, 1), p(0, 1, 1)), Z, (u, t))):
            if c in skip: continue
            nm = front if c == "f" and front else name; m1 = 1 if c == "f" and front else 1/max(a, b, 4); F.add(q, [cell(nm, i*(1 if m1 == 1 else a*m1), j*(1 if m1 == 1 else b*m1)) for i, j in Q4] if nm else Q4, m)
    def panel(k, x0, x1, z0, z1, name): box(B, k, x0, x1, z0, z1, W-.31, W-.26, "dark", "k", front=name)      # door, shutter, vent on the ground floor wall
    def tube(F, k, x0, x1, z0, z1, d, t=.11): box(F, k, x0, x1, z0, z1, d, d+t, skip="k"); p = pt(k, x0, z0, d); F.hub(p, p+Z*.006)      # starts at a corner of the tube
    def ring(z0, z1, d0, d1, name, bot=True, top=True):               # square frame round the building, mitred
        for k in range(4):
            f = lambda z, d: [pt(k, -d, z, d), pt(k, d, z, d)]; o0, o1, i0, i1 = f(z0, d1), f(z1, d1), f(z0, d0), f(z1, d0); u = lambda q: [cell(name, a, b) for a, b in q]
            B.add([*o0, o1[1], o1[0]], u(((0, .3), (1, .3), (1, .6), (0, .6))), side[k][0])
            if bot: B.add([*i0, o0[1], o0[0]], u(((0, .1), (1, .1), (1, .2), (0, .2))), -Z)
            if top: B.add([*i1, o1[1], o1[0]], u(((0, .7), (1, .7), (1, .8), (0, .8))), Z)
    z0 = SHOP+FLOOR if v == 1 else SHOP; floors = round((77.7-z0)/FLOOR); tile, cols = (("glass", 12), ("wall", 6))[v-1]; pitch = 2*R/cols
    # shaft, five floors a tile
    for k in range(4):
        for i in range(0, floors, 5): n = min(5, floors-i); quad(B, k, -R, R, z0+i*FLOOR, z0+(i+n)*FLOOR, R, tile, (0, 0, 1, n/5) if k % 2 == 0 else (1, 0, 0, n/5))
        quad(B, k, -R, R, 77.7, H if v == 1 else 77.75, R, "stone", (0, 0, 1, .1))
    # screen on the front: box, frame and picture
    sx, s0, s1 = ((7.3, 66.3, 75.6), (6.3, 65.8, 73.3))[v-1]; box(B, 0, -sx, sx, s0, s1, R-.02, 9.50, "dark", "k"); m = .30
    for a in ((-sx, sx, s0, s0+m), (-sx, sx, s1-m, s1), (-sx, -sx+m, s0+m, s1-m), (sx-m, sx, s0+m, s1-m)): box(B, 0, *a, 9.50, 9.62, "dark", "k")
    q = [pt(0, a*(sx-m), z, 9.55) for a, z in ((-1, s0+m), (1, s0+m), (1, s1-m), (-1, s1-m))]; SC.add(q, Q4, -Y)
    # windows
    hidden = lambda k, zf: k == 0 and zf+FLOOR > s0-.2 and zf < s1+.2
    for k in range(4):
        long_ = set(rnd.sample(range(1, floors-1), 4))
        for f in range(floors):
            zf = z0+f*FLOOR
            if v == 1:
                if hidden(k, zf): continue
                runs, x = [], 0
                if f in long_: a = rnd.choice((0, 0, 2, 4)); runs = [(a, min(12, a+rnd.choice((8, 9, 12))), L)]
                else:
                    x = rnd.randint(0, 5)
                    while x < 11: w = rnd.choice((1, 2, 2, 3)); runs.append((x, min(12, x+w), A if rnd.random() < .26 else L)); x += w+rnd.randint(2, 7)
                for a, b, F in runs: glow(F, k, -R+a*pitch+.05, -R+b*pitch-.05, zf+1.0, zf+3.44, R+.04)
            else:
                for c in range(6):
                    xm = -R+(c+.5)*pitch
                    if hidden(k, zf) and abs(xm) < sx+.9 or rnd.random() > .42: continue
                    F = A if rnd.random() < .30 else L; a = quad(F, k, xm-.63, xm+.63, zf+.93, zf+1.875, R+.04); b = quad(F, k, xm-.63, xm+.63, zf+1.975, zf+2.93, R+.04); F.hub(a[3], b[0])
        if v == 1:                                                     # upright bars between the panes, the full height
            for j in range(1, 12): box(B, k, -R+j*pitch-.05, -R+j*pitch+.05, z0+.1, s0+.02 if k == 0 and abs(-R+j*pitch) < sx else 77.72, R, R+.10, "metal", "kbt")
    # neon: each side has the first colour at its left edge, the second at its right, so every corner shows both
    top = 77.35 if v == 1 else 77.45
    for k in range(4):
        tube(A, k, -R+.03, -R+.27, z0+.35, top, R); tube(C, k, R-.27, R-.03, z0+.35, top, R)
        if v == 1: tube(C, k, -R, R, 77.86, 78.12, R)
        else: tube(C, k, -R+.42, -R+.62, z0+.35, top, R); tube(A, k, R-.62, R-.42, z0+.35, top, R); tube(A, k, -W, W, 78.0, 78.2, W, .10); tube(C, k, -R, R, 77.5, 77.68, R)
    # roof with a low wall round it
    if v == 2: ring(77.75, H, R, W, "stone")
    B.add([pt(k, -(R-.3), 77.6, R-.3) for k in range(4)], [cell("roof", *a) for a in Q4], Z)
    for k in range(4): quad(B, k, -(R-.3), R-.3, 77.6, H, R-.3, "stone", (0, 0, 1, .15)); f = B.f.pop(); u = B.uv[-4:]; B.f.append(f[::-1]); B.uv[-4:] = u[::-1]      # faces inwards
    for k in range(4): B.add([pt(k, -(R-.3), H, R-.3), pt(k, R-.3, H, R-.3), pt(k, R, H, R), pt(k, -R, H, R)], [cell("stone", a, .1*b) for a, b in Q4], Z)
    def kit_(x0, x1, y0, y1, h, top_="metal"):
        box(B, 0, x0, x1, 77.6, 77.6+h, -y1, -y0, "metal", "bt"); B.add([(x0, y0, 77.6+h), (x1, y0, 77.6+h), (x1, y1, 77.6+h), (x0, y1, 77.6+h)], [cell(top_, *a) for a in Q4], Z)
    bar = lambda p, q, t=.14: B.beam(p, q, (t, t), caps="", strip="metal")
    if v == 1:
        kit_(-6.4, -3.2, .5, 5.6, 2.6); kit_(-3.2, -2.0, 1.2, 2.6, 1.4); kit_(2.4, 6.2, 2.6, 5.4, 2.0, "fan"); kit_(3.0, 5.4, -4.0, -1.8, 1.5, "fan")
        for x in (-5.6, 0, 5.6): bar((x, -6.6, 77.6), (x, -6.6, 82.0), .18)      # steel frame behind the screen
        for z in (80.6, 82.0): bar((-5.7, -6.6, z), (5.7, -6.6, z), .16)
        for a, b in ((-5.6, 0), (5.6, 0)): bar((a, -6.6, 80.6), (b, -6.6, 82.0), .10)
        for x in (-5.6, 5.6): bar((x, -4.6, 77.6), (x, -6.6, 81.9), .14)
    else:
        kit_(-6.2, -2.2, .6, 4.6, 2.3, "fan"); kit_(-6.0, -2.8, -5.6, -3.6, 1.5); kit_(2.6, 4.4, -5.4, -4.0, 1.2)
        for a in (pi/4, 3*pi/4, 5*pi/4, 7*pi/4): bar((4.6+1.0*cos(a), 2.8+1.0*sin(a), 77.6), (4.6+1.0*cos(a), 2.8+1.0*sin(a), 79.3), .14)
        B.rev([(1.35, 79.2), (1.35, 81.5), (0.05, 82.2)], 10, (4.6, 2.8), "metal", cap0=True, uv=lambda a, z: cell("metal", a, (z-79)/4))
        bar((-2.2, 2.0, 78.6), (3.4, 2.0, 78.6), .22); bar((-2.2, 2.6, 78.2), (3.6, 2.6, 78.2), .22)
    # ground floors
    lo, hi = .02, z0
    def bay(k, x0, x1, a, b, bars, shut=False):
        """one shop window: lit pane (or shutter) between a and b with upright bars in front"""
        if shut: panel(k, x0, x1, a, b, "shutter"); return
        glow(SH, k, x0, x1, a, b, W-.25)
        for i in range(1, bars): x = x0+(x1-x0)*i/bars; box(B, k, x-.05, x+.05, a-.09, b+.09, W-.32, W-.14, "dark", "kbt")
    def entrance(): box(B, 0, -1.9, 1.9, 2.62, 2.74, W-.3, W-.13, "dark", "k"); box(B, 0, -.26, .26, 1.0, 1.45, W-.16, W-.08, "metal", "k")      # beam over the double door, door handles
    if v == 1:
        P4 = (-W+.55, -2.95, 2.95, W-.55); I = W-.3
        for k in range(4): quad(B, k, -I, I, 0, SHOP, I, "stone", (0, 0, 1, .5) if k != 2 else (0, 0, 1, .5)); quad(B, k, -I, I, SHOP, hi, I, "shop" if k == 2 else "stone")
        ring(0, .45, I, W, "stone", bot=False); ring(3.55, 4.35, I, W, "stone"); ring(7.0, 7.95, R-.02, W, "stone")
        for k in range(4):
            for x in P4[1:3]: box(B, k, x-.4, x+.4, .4, 7.05, I, W-.02, "stone", "kbt")
            for s in (1, -1): a, b = sorted((s*W, s*(W-.95))); box(B, k, a, b, .4, 7.05, I, W, "stone", "kbt"+("r" if s > 0 else "l"))
            if k == 2: panel(k, -1.3, 1.3, .45, 3.3, "door"); panel(k, 4.4, 7.0, 1.2, 3.2, "vent"); panel(k, -7.0, -4.2, .45, 3.3, "shutter"); continue
            for i, (x0, x1) in enumerate(((-7.96, -3.4), (-2.5, 2.5), (3.4, 7.96))):
                bay(k, x0, x1, .5, 3.5, 4 if (k, i) == (0, 1) else 3, shut=(k, i) in ((1, 2), (3, 0))); bay(k, x0, x1, 4.4, 6.95, 4)
        box(B, 0, -3.3, 3.3, 3.75, 4.0, W-.02, W+.28, "metal", "k"); tube(A, 0, -W+.02, W-.02, 4.12, 4.24, W-.01, .11); entrance()      # flat roof over the door: only 0.30 m is allowed below 5 m
    else:
        I = W-.3
        for k in range(4): quad(B, k, -I, I, 0, hi, I, "stone")
        ring(0, .4, I, W, "stone", bot=False); ring(3.45, 4.35, R-.02, W, "stone")
        for k in range(4):
            for s in (1, -1): a, b = sorted((s*W, s*(W-1.1))); box(B, k, a, b, .35, 3.5, I, W, "stone", "kbt"+("r" if s > 0 else "l"))
        for x in (-2.35, 2.35): box(B, 0, x-.45, x+.45, .35, 3.5, I, W-.02, "stone", "kbt")
        for x0, x1, n in ((-7.6, -3.0, 3), (-1.8, 1.8, 2), (3.0, 7.6, 3)): bay(0, x0, x1, .45, 3.4, n)
        for k in (1, 3): panel(k, -6.8, -2.4, .4, 3.3, "shutter"); panel(k, -.9, .9, .4, 2.9, "door"); panel(k, 3.0, 4.8, 1.4, 2.9, "vent"); panel(k, 5.4, 7.2, 1.4, 2.9, "vent")
        panel(2, -5.6, -3.0, .4, 3.1, "door"); panel(2, -.6, 1.4, 1.2, 2.9, "vent"); box(B, 2, 2.6, 4.0, .4, 1.9, I, W+.2, "metal", "k"); box(B, 2, 4.8, 5.8, .4, 1.7, I, W+.2, "metal", "k")
        bar((3.3, W+.0, 1.9), (3.3, W+.0, 3.5), .16); bar((5.3, W+.0, 1.7), (5.3, W+.0, 3.5), .16)
        box(B, 0, -W, W, 3.45, 3.65, W-.02, W+.28, "metal", "k"); tube(A, 0, -W+.02, W-.02, 3.95, 4.07, W-.01, .11); entrance()
    for F in (L, SH, A, C): F.chain()
    check(B, L, SH, A, C, SC)
    finish_(Body=B, Windows=L, Shops=SH, Neon_A=A, Neon_B=C, Screen=SC)

def finish_(**parts):
    for n, F in parts.items():
        o = part(n, [F.obj(n)]); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(o.data); bm.free()
        if n == "Body": o.data.set_sharp_from_angle(angle=radians(40))
        print("BUILT", n, len(o.data.polygons))

def check(*parts, hx=W, hy=W, h=H):
    """the owner's fixed limits for walls 2 hx by 2 hy, h high; the factory's 5 % would let a building grow into its neighbour (0.33 m away)"""
    v = np.array([p for F in parts for p in F.v]); e = 1e-4; foot = v[v[:, 2] < .01]; assert v[:, 2].min() > -e
    assert np.allclose([foot[:, 0].min(), foot[:, 0].max(), foot[:, 1].min(), foot[:, 1].max()], [-hx, hx, -hy, hy], atol=e), "walls on the ground"
    assert np.abs(v[:, 0]).max() <= hx+LIMIT["side"]+e, "left, right"; assert v[:, 1].max() <= hy+LIMIT["back"]+e, "back"
    assert -v[v[:, 2] < 5][:, 1].min() <= hy+LIMIT["low"]+e, "front, low"; assert -v[:, 1].min() <= hy+LIMIT["front"]+e, "front, high"; assert v[:, 2].max() <= h+LIMIT["up"]+e, "roof"
    print("BUILT limits ok; box", (v.max(0)-v.min(0)).round(4).tolist())
