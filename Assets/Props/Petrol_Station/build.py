# Petrol_Station: Japanese self-service station after Maaz's photos (blue-grey and white, neon lines), with a second island so it has four lanes. 20 x 26 x 6.8 m.
# x runs along the road and the lanes, y from the road (0) to the shop's back wall. Lettering: signs_art.png (art.py) on Signs, letters.json (letters.py) as neon shapes.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriLamps"))
import kit
from kit import *
N = 1024; COL = {"conc": (.57, .58, .59), "slate": (.27, .37, .47), "white": (.86, .87, .88), "dark": (.095, .095, .105), "metal": (.66, .68, .70), "red": (.78, .10, .11), "blue": (.10, .38, .70), "floor": (.80, .80, .78), "paint": (.93, .93, .91), "yellow": (.94, .72, .08), "green": (.09, .55, .29), "grey": (.40, .42, .45), "roof": (.33, .35, .37), "black": (.03, .03, .035)}
REG = {}; top = N
for s in COL: h = 128 if s == "conc" else 64; top -= h; REG[s] = (top, h)      # strips from the top down, 2 m across, repeating sideways
def sheet():
    px, hgt, rgh = np.ones((N, N, 4)), np.full((N, N), .5), np.full((N, N), .5)
    for k, (s, (y0, h)) in enumerate(REG.items()):
        g = np.random.RandomState(40+k); u, y = np.meshgrid((np.arange(N)+.5)/N, (np.arange(h)+.5)/h); soft = sum(np.sin(2*pi*(g.randint(1, 6)*u+g.randint(0, 2)*y)+g.uniform(0, 6))/(i+2) for i in range(6)); soft = (soft-soft.min())/np.ptp(soft)
        t = .985+.02*soft; r = .42; z = .5+.02*soft
        if s in ("conc", "roof"): fine = np.repeat(g.rand(h, N//8), 8, 1); big = np.repeat(np.repeat(g.rand(h//8, N//64), 8, 0), 64, 1); t = .93+.05*fine+.03*big; r = .85; z = .5+.1*fine
        if s == "conc": e = np.clip(1-np.minimum(np.minimum(y, 1-y)*2, np.minimum(u, 1-u)*2)/.022, 0, 1); t = t*(1-.35*e); z = z-.3*e      # joints between 2 m slabs
        if s == "floor": e = np.clip(1-np.minimum(np.abs((u*4+.5) % 1-.5), np.minimum(y, 1-y))/.02, 0, 1); t = t*(1-.18*e); r = .3
        if s == "metal": r = .3; t = t*(.95+.08*np.repeat(g.rand(h, 1), N, 1))
        q = slice(y0, y0+h); px[q, :, :3] = np.array(COL[s])*t[..., None]; hgt[q] = z; rgh[q] = r
    maps("Petrol_Sheet.png", px, hgt, P["materials"]["sheet"], rough=rgh)
def S(strip, a, b): y0, h = REG[strip]; return (a/2, (y0+2+min(max(b, 0), 1)*(h-4))/N)
kit.S = S; sheet()
im = bpy.data.images.load(os.path.join(ROOT, "signs_art.png")); im.colorspace_settings.name = "Non-Color"; art = np.array(im.pixels[:]).reshape(N, N, 4); bpy.data.images.remove(im); maps("Petrol_Signs.png", art, None, P["materials"]["signs"])
u, v = np.meshgrid((np.arange(64)+.5)/64, (np.arange(64)+.5)/64); gl = np.ones((64, 64, 4)); gl[..., :3] = (.72, .88, .95); gl[..., 3] = .16+.16*((np.abs(u*.6+v*.4-.42) < .05) | (np.abs(u*.6+v*.4-.56) < .02)); maps("Petrol_Glass.png", gl, None, P["materials"]["glass"])

class Fx(Faces):
    """Faces placed through a matrix, so one pump can be built once and set down four times"""
    M = Matrix()
    def add(s, pts, uvs, n): Faces.add(s, [Fx.M@Vector(p) for p in pts], uvs, Fx.M.to_3x3()@Vector(n))
B, G, I, GL, C, K, W = (Fx() for _ in range(7)); LET = json.load(open(os.path.join(ROOT, "letters.json"))); GZ = .10
zero = lambda n: [(0, 0)]*n
def box(F, x0, x1, y0, y1, z0, z1, strip="white", faces="xXyYZ"):
    """box with the listed faces: x X y Y z Z = left right front back bottom top"""
    for f in faces:
        i = "xyz".index(f.lower()); a = (x0, y0, z0)[i] if f.islower() else (x1, y1, z1)[i]; n = [0, 0, 0]; n[i] = -1 if f.islower() else 1
        p = [(a, y0, z0), (a, y1, z0), (a, y1, z1), (a, y0, z1)] if i == 0 else [(x0, a, z0), (x1, a, z0), (x1, a, z1), (x0, a, z1)] if i == 1 else [(x0, y0, a), (x1, y0, a), (x1, y1, a), (x0, y1, a)]
        w, h = (y1-y0, z1-z0) if i == 0 else (x1-x0, z1-z0) if i == 1 else (x1-x0, y1-y0)
        F.add(p, [S(strip, a, b) for a, b in ((0, .06), (w, .06), (w, .94), (0, .94))] if F in (B, G) else zero(4), n)
def rr(x0, x1, y0, y1, r, n=4, off=0):
    """outline of a rounded rectangle, grown by off"""
    r2 = r+off; return [Vector((cx+r2*cos(a), cy+r2*sin(a), 0)) for cx, cy, q in ((x1-r, y1-r, 0), (x0+r, y1-r, 1), (x0+r, y0+r, 2), (x1-r, y0+r, 3)) for a in ((q+i/n)*pi/2 for i in range(n+1))]
def loft(F, a, z0, b, z1, strip="white", inward=False):
    """wall between outline a at z0 and outline b at z1"""
    c = sum(a, Vector())/len(a); run = 0
    for i in range(len(a)):
        j = (i+1) % len(a); L = (a[j]-a[i]).length; e = a[j]-a[i] if L > 1e-6 else b[j]-b[i]; n = Vector((e.y, -e.x, 0)).normalized()*(z1-z0); w = ((b[i]-a[i])+(b[j]-a[j])).length/2; m = (a[i]+a[j])/2-c; n = n if n.dot(m) > 0 or z0 == z1 else -n
        n = n-(m.normalized()*0)+Z*(((a[i]+a[j]).length-(b[i]+b[j]).length)/2 if abs(z1-z0) > 1e-6 else 0); n = -n if inward else n
        if abs(z1-z0) < 1e-6: n = Z if not inward else -Z
        F.add([a[i]+Z*z0, a[j]+Z*z0, b[j]+Z*z1, b[i]+Z*z1], [S(strip, run, .1), S(strip, run+L, .1), S(strip, run+L, .9), S(strip, run, .9)] if F in (B, G) else zero(4), n); run += L
def cap(F, a, z, strip="white", up=True): F.add([p+Z*z for p in a], [S(strip, p.x, .5) for p in a] if F in (B, G) else zero(len(a)), Z if up else -Z)
def tube(pts, r, sides=5, strip="black"):
    o = tube_along(pts, r, sides); m = o.data; vs = [v.co.copy() for v in m.vertices]
    for f in m.polygons: q = [vs[i] for i in f.vertices]; c = sum(q, Vector())/4; k = min(range(len(pts)-1), key=lambda k: ((Vector(pts[k])+Vector(pts[k+1]))/2-c).length); B.add(q, [S(strip, .1, .3), S(strip, .3, .3), S(strip, .3, .6), S(strip, .1, .6)], c-(Vector(pts[k])+Vector(pts[k+1]))/2)
    bpy.data.objects.remove(o)
def root(F, p, n, level=.05, hub=None, deep=.03, via=()):
    """each neon and sign part must hang together: a sliver 6 mm wide from p back into the wall, then inside solid pieces to the ground slab (level .05) or the canopy (5.95) and to the hub"""
    m3 = Fx.M.to_3x3()@Vector(n); p = Fx.M@Vector(p); q = [p-m3*deep]+[Fx.M@Vector(k) for k in via]; p = p if deep > .03 else p+m3*.003; r = Vector((q[-1].x, q[-1].y, level)); hx, hy = hub or HUB; m, Fx.M = Fx.M, Matrix()
    F.wire(p, *q, r, Vector((hx, hy, level))); Fx.M = m
def sign(x0, y0, x1, y1, a, b, c, n, level=.05, hub=None, via=()):
    """picture region (pixels, from the top left) on the rectangle a (bottom left), b (bottom right), c (top right)"""
    a, b, c = Vector(a), Vector(b), Vector(c); e = 1; t = lambda x, y: (x/N, 1-y/N); I.add([a, b, c, a+c-b], [t(x0+e, y1-e), t(x1-e, y1-e), t(x1-e, y0+e), t(x0+e, y0+e)], n); root(I, a, n, level, hub, .1, via)
def word(F, w, h, o, right, n, depth=.05, level=None, hub=None, uv=None):
    """neon word h metres high centred on o (a point of the wall): raised by depth, joined behind the wall face"""
    L = LET[w]; o, r, n = Vector(o), Vector(right), Vector(n); up = n.cross(r); P2 = [o+r*(x*h)+up*(y*h) for x, y in L["v"]]; U = uv or (lambda k: zero(k))
    for f in L["f"]: F.add([P2[i]+n*depth for i in f], U(len(f)), n)
    if uv: return
    for i, j, f in L["e"]:
        m = (P2[i]+P2[j])/2-sum((P2[k] for k in L["f"][f]), Vector())/3; F.add([P2[i]-n*.012, P2[j]-n*.012, P2[j]+n*depth, P2[i]+n*depth], zero(4), m-n*m.dot(n)-(P2[j]-P2[i]).normalized()*m.dot((P2[j]-P2[i]).normalized()))
    seen, group = {}, 0                                                 # one back corner of every separate stroke, joined by slivers behind the wall face
    for f in L["f"]:
        g = {seen[i] for i in f if i in seen}; k = min(g) if g else (group := group+1)
        for i in list(seen): seen[i] = k if seen[i] in g else seen[i]
        for i in f: seen[i] = k
    first = {}; [first.setdefault(seen[i], i) for i, _, _ in L["e"]]; q = [P2[i]-n*.012 for i in first.values()]; q.sort(key=lambda p: p.dot(r)); F.wire(*q)
    if level is not None: root(F, q[0], n, level, hub)

# ---- plan: road verge, lane 1, island A, lanes 2 and 3, island B, lane 4, shop
IA, IB, SF, SB, XG = 6.15, 14.65, 19.2, 25.2, 10.0; CX = 1.9; HUB = (CX, IA); HUBC = 5.95
# ---- concrete ground, edges sloped so cars roll over them; painted lines, arrows and lane numbers
for i in range(10):
    for j in range(13):
        x0, x1, y0, y1 = -XG+2*i, -XG+2*i+2, 2*j, 2*j+2; q = lambda x, y: (min(max(x, -XG+.4), XG-.4), min(max(y, .4), 25.6), GZ)
        G.add([q(x0, y0), q(x1, y0), q(x1, y1), q(x0, y1)], [S("conc", 0, 0), S("conc", 2, 0), S("conc", 2, 1), S("conc", 0, 1)], Z)
o, t = [(-XG, 0), (XG, 0), (XG, 26), (-XG, 26)], [(-XG+.4, .4), (XG-.4, .4), (XG-.4, 25.6), (-XG+.4, 25.6)]
for i in range(4): j = (i+1) % 4; G.add([(*o[i], 0), (*o[j], 0), (*t[j], GZ), (*t[i], GZ)], [S("conc", .1, .1), S("conc", 1.9, .1), S("conc", 1.9, .4), S("conc", .1, .4)], Z)
PZ = GZ+.008; G.wire((9.4, 1.6, PZ+.002), (9.4, 1.6, .02)); mark = lambda *p: G.add([(x, y, PZ) for x, y in p], [S("paint", .5, .5)]*len(p), Z)
for i in range(7): x = -8.6+2.7*i; mark((x, 10.33), (x+1.3, 10.33), (x+1.3, 10.47), (x, 10.47))
mark((-9.4, 1.54), (9.4, 1.54), (9.4, 1.66), (-9.4, 1.66))
for k, y in enumerate((3.6, 8.6, 12.2, 17.2)):
    for x in (-7.6, 6.4): mark((x, y-.09), (x+1.1, y-.09), (x+1.1, y+.09), (x, y+.09)); mark((x+1.1, y-.32), (x+1.75, y), (x+1.1, y+.32))
    for s in (-1, 1): word(G, str(k+1), .9, (s*8.75+(.15 if s < 0 else -.0), y, GZ), Y*-s, Z, .008, uv=lambda n: [S("paint", .5, .5)]*n)

# ---- pumps
def nozzle(x, y, z, s, strip, side=False):
    """holder and nozzle on a wall whose outside is direction s; coloured grip: red regular, yellow high-octane, green diesel"""
    n = Vector(s); c = Vector((x, y, z)); r = n.cross(Z)
    B.beam(c-Z*.20+n*.03, c+Z*.20+n*.03, (.15, .08), strip="dark", caps="1", up=n)
    B.beam(c-Z*.20+n*.15, c+Z*.12+n*.12, (.055, .075), (.075, .10), strip=strip, caps="01", up=n); B.beam(c+Z*.09+n*.14, c+Z*.17+n*.0, (.075, .085), (.05, .05), strip=strip, caps="", up=Z); B.beam(c-Z*.13+n*.198, c+Z*.07+n*.178, (.03, .012), strip="metal", caps="", up=n)
def pump(k):
    """double-sided pump, front and back alike; k: number plate"""
    base = Fx.M.copy(); loft(B, rr(-.66, .66, -.44, .44, .12, 2), .10, rr(-.66, .66, -.44, .44, .12, 2, -.02), .34, "grey"); cap(B, rr(-.66, .66, -.44, .44, .12, 2, -.02), .34, "grey")
    box(B, -.46, .46, -.26, .26, .34, 1.67, "white", "xXZ"); o, o2 = rr(-.68, .68, -.46, .46, .14, 3), rr(-.68, .68, -.46, .46, .14, 3, -.05)
    loft(B, o, 2.20, o, 2.36, "blue"); loft(B, o, 2.36, o, 2.52, "blue"); loft(B, o, 2.52, o2, 2.56, "white"); cap(B, o2, 2.56); cap(B, o, 2.20, "grey", False)
    for x in (-.545, .545):
        for y in (-.32, .32): B.rev([(.072, .34), (.072, 2.21)], 8, (x, y), "red")
    C.add([(-.50, -.467, 2.225), (.50, -.467, 2.225), (.50, -.467, 2.25), (-.50, -.467, 2.25)], zero(4), -Y); root(C, (-.40, -.467, 2.24), -Y, via=[(-.545, -.32, 2.24)])
    C.add([(-.50, .467, 2.225), (.50, .467, 2.225), (.50, .467, 2.25), (-.50, .467, 2.25)], zero(4), Y); root(C, (.40, .467, 2.24), Y, via=[(.545, .32, 2.24)])
    for t in (0, 1):
        Fx.M = base@Matrix.Rotation(pi*t, 4, 'Z'); c = lambda x, z: ((x+.46)/.92*420, 560-(z-.34)/1.33*560)
        f = lambda x0, x1, z0, z1, y: sign(*c(x0, z1), *c(x1, z0), (x0, y, z0), (x1, y, z0), (x1, y, z1), -Y)
        f(-.46, .46, .34, .957, -.26); f(.21, .46, .957, 1.67, -.26); box(B, -.46, .20, -.31, -.26, .957, 1.67, "dark", "xXzZ"); f(-.46, .20, .957, 1.67, -.31)
        sign(420, 0, 1024, 96, (-.50, -.462, 2.27), (.50, -.462, 2.27), (.50, -.462, 2.45), -Y, via=[(-.545, -.32, 2.3)])
        nozzle(.335, -.26, 1.27, (0, -1, 0), "red"); tube([(.335, -.41, 1.09), (.335, -.43, .85), (.30, -.42, .55), (.20, -.37, .44), (.08, -.30, .50), (.04, -.24, .60)], .018)
        col = ("yellow", "green")[t]; box(B, .46, .50, -.12, .12, .957, 1.67, "dark", "yYXzZ"); nozzle(.50, 0, 1.30, (1, 0, 0), col); a = 820+100*t; sign(a, 96, a+100, 196, (.502, -.09, 1.51), (.502, .09, 1.51), (.502, .09, 1.65), X)
        tube([(.60, -.10, 2.22), (.72, -.12, 1.85), (.76, -.11, 1.30), (.76, -.07, .75), (.72, -.03, .50), (.68, .0, .50), (.655, .01, .75), (.65, 0, 1.12)], .018)
    Fx.M = base; box(B, -.17, .17, -.02, .02, 2.55, 2.90, "white", "xXyYZ")
    for s in (1, -1): sign(420+100*k, 96, 520+100*k, 196, (-.17*s, -.021*s, 2.56), (.17*s, -.021*s, 2.56), (.17*s, -.021*s, 2.90), -Y*s, via=[(0, 0, 2.4), (-.545, -.32, 2.4)])
    Fx.M = Matrix()
for j, y in enumerate((IA, IB)):
    isl = lambda off=0: rr(-5.2, 5.2, y-.65, y+.65, .6, 4, off)
    loft(B, isl(), .05, isl(), .20, "white"); loft(B, isl(), .20, isl(-.03), .28, "white"); cap(B, isl(-.03), .28, "floor"); loft(C, isl(.006), .15, isl(.006), .19); root(C, (0, y-.656, .17), -Y, hub=(CX, y)); C.wire((CX, y, .05), (CX, IA, .05))
    for x in (-3.6, 3.6): Fx.M = Matrix.Translation((x, y, .12)); pump(2*j+(x > 0))
    for x in (-CX, CX):                                                # canopy columns with a bent neon line on both sides
        q = rr(x-.38, x+.38, y-.26, y+.26, .10, 2); loft(B, q, .26, q, 5.32, "white"); loft(B, rr(x-.38, x+.38, y-.26, y+.26, .10, 2, .03), .26, rr(x-.38, x+.38, y-.26, y+.26, .10, 2, .03), .42, "slate")
        for s in (-1, 1):
            e = y+s*.275; m = s*(1 if x > 0 else -1); X_ = lambda a: x+a*m; pts = [(-.02, .42), (-.02, 3.05), (.08, 3.22), (.26, 3.28)]; wd = .035
            L = [(-.02-wd, .42), (-.02-wd, 3.08), (.05, 3.27), (.28, 3.33)]; R = [(-.02+wd, .42), (-.02+wd, 3.02), (.11, 3.17), (.28, 3.23)]
            for a in range(3): C.add([(X_(L[a][0]), e, L[a][1]), (X_(R[a][0]), e, R[a][1]), (X_(R[a+1][0]), e, R[a+1][1]), (X_(L[a+1][0]), e, L[a+1][1])], zero(4), Y*s)
            w = x+m*.395; C.add([(X_(.28), e, 3.23), (X_(.28), e, 3.33), (w, y+s*.17, 3.33), (w, y+s*.17, 3.23)], zero(4), X*m+Y*s); C.add([(w, y+s*.17, 3.23), (w, y+s*.17, 3.33), (w, y, 3.33), (w, y, 3.23)], zero(4), X*m); root(C, (x-.02*m, e, .5), Y*s, hub=(x, y)); C.wire((x, y, .05), (CX, y, .05))
        for s in (-1, 1): e = y+s*.266; c = x+(.2 if x < 0 else -.2); sign(420, 326, 520, 726, (c+s*.1, e, 1.25), (c-s*.1, e, 1.25), (c-s*.1, e, 2.05), Y*s)
    box(B, -.38, .38, y-.24, y+.24, .26, 1.25, "slate"); box(B, -.40, .40, y-.26, y+.26, 1.25, 1.31, "white"); B.beam((.22, y, 1.30), (.22, y, 1.62), (.05, .05), strip="blue", caps="1")      # service bin with a wiper
    for s in (-1, 1): e = y+s*.246; box(B, -.02, .28, min(e, y+s*.24), max(e, y+s*.24), 1.0, 1.12, "black", "yY"); C.add([(-.27*-s, e, .30), (-.22*-s, e, .30), (-.22*-s, e, 1.2), (-.27*-s, e, 1.2)], zero(4), Y*s); root(C, (.25*s, e, .4), Y*s, hub=(CX, y))

# ---- canopy
cn = lambda off=0: rr(-8.5, 8.5, 1.3, 20.4, .7, 4, off); cap(B, cn(.05), 5.30, "white", False)
for a, z0, b, z1, s in ((.05, 5.30, .05, 5.40, "white"), (.05, 5.40, -.02, 5.40, "white"), (-.02, 5.40, -.02, 5.52, "white"), (-.02, 5.52, 0, 5.52, "slate"), (0, 5.52, 0, 6.36, "slate"), (0, 6.36, .05, 6.36, "white"), (.05, 6.36, .05, 6.50, "white"), (.05, 6.50, -.25, 6.50, "white"), (-.25, 6.50, -.25, 6.38, "white")):
    loft(B, cn(a), z0, cn(b), z1, s, inward=(b > a and z0 == z1) or (a == b == -.25 or (a, z1) == (-.25, 6.38)))
cap(B, cn(-.25), 6.38, "roof"); loft(C, cn(.02), 5.41, cn(.02), 5.51); root(C, (CX, 1.28, 5.46), -Y, HUBC); C.wire((CX, IA, HUBC), (CX, IA, .05)); loft(C, cn(.012), 6.29, cn(.012), 6.33); C.wire((CX, 1.28, 6.31), (CX, 1.4, 6.31), (CX, 1.4, HUBC), (CX, IA, HUBC))
for y in (3.6, 8.6, 12.2, 17.2):
    for x in (-6.2, -2.1, 2.1, 6.2):                                   # flat lights over every lane
        box(W, x-.95, x+.95, y-.22, y+.22, 5.285, 5.32, faces="xXyYz"); W.wire((x, y-.22, 5.31), (x, y, HUBC), (x, IA, HUBC), (CX, IA, HUBC))
        box(B, x-1.03, x+1.03, y-.30, y+.30, 5.29, 5.31, "metal", "xXyYz")
FY = 1.3; word(K, "ガソリンスタンド", .60, (-3.4, FY, 5.94), X, -Y, level=HUBC); word(W, "24時間", .52, (4.9, FY, 5.94), X, -Y, level=HUBC)
for s in (-1, 1): word(K, "ガソリン", .60, (s*8.5, 10.85, 5.94), Y*s, X*s, level=HUBC)
K.wire((CX, IA, HUBC), (CX, IA, .05)); W.wire((CX, IA, HUBC), (CX, IA, .05))

# ---- shop: rounded walls, glass front, open sliding door, lit inside
FL = .20; WT = 3.05; x0, x1 = -6, 6; mull = (-4.6, -2.7, -.8, 1.3, 4.1)
loft(B, rr(x0, x1, SF, SB, .35, 3), .05, rr(x0, x1, SF, SB, .35, 3), FL, "dark"); cap(B, rr(x0, x1, SF, SB, .35, 3), FL, "floor")
def walls(off, strip, inward):
    r = rr(x0+off, x1-off, SF+off, SB-off, .35-off*.8, 3); c = [Vector((-4.6, SF+off, 0))]+r[4:12][::-1]+r[0:4][::-1]+[Vector((x1-off, SF+1.75, 0))]
    run = 0
    for a, b in zip(c, c[1:]):
        L = (b-a).length; n = Vector((-(b-a).y, (b-a).x, 0)); n = n if n.dot((a+b)/2-Vector((0, 22.2, 0))) > 0 else -n; n = -n if inward else n
        if L > 1e-5: B.add([a+Z*FL, b+Z*FL, b+Z*WT, a+Z*WT], [S(strip, run, .1), S(strip, run+L, .1), S(strip, run+L, .9), S(strip, run, .9)], n)
        run += L
walls(0, "white", False); walls(.16, "white", True); box(B, -4.6, -4.52, SF, SF+.16, FL, WT, "dark", "xXyY"); box(B, x1-.16, x1, SF+1.68, SF+1.76, FL, WT, "dark", "xXyY")
for x in mull[1:]: box(B, x-.04, x+.04, SF+.02, SF+.14, FL, WT, "dark", "xXyY")
box(B, x1-.09, x1, SF, SF+.09, FL, WT, "dark", "xXyY"); box(B, 1.3, 4.1, SF, SF+.14, 2.42, 2.54, "dark", "yYzZ")
for a, b in ((-4.6, 1.3), (4.1, 6)): box(B, a, b, SF+.02, SF+.14, FL, FL+.09, "dark", "yYZ"); box(B, a, b, SF+.02, SF+.14, WT-.08, WT, "dark", "yYz")
box(B, x1-.13, x1-.01, SF, SF+1.7, FL, FL+.09, "dark", "xXZ")
g = SF+.08; gz = FL+.05
for a, b, c, n in (((-4.55, g, gz), (1.3, g, gz), WT, Y), ((1.3, g, 2.5), (4.1, g, 2.5), WT, Y), ((4.1, g, gz), (x1-.06, g, gz), WT, Y), ((x1-.06, g, gz), (x1-.06, SF+1.7, gz), WT, X), ((.0, g-.009, gz), (1.28, g-.009, gz), 2.4, Y)):
    for s in (-1, 1): a_, b_ = Vector(a), Vector(b); L = (b_-a_).length; GL.add([p+n*s*.003 for p in (a_, b_, b_+Z*(c-a_.z), a_+Z*(c-a_.z))], [(0, 0), (L/2.5, 0), (L/2.5, 1), (0, 1)], n*s)
fs = lambda off=0: rr(x0-.28, x1+.28, SF-.35, SB+.12, .4, 3, off); cap(B, fs(), WT, "white", False)
for a, z0, b, z1, s, i in ((0, WT, 0, WT+.16, "slate", 0), (0, WT+.16, 0, 4.08, "slate", 0), (0, 4.08, .03, 4.10, "white", 0), (.03, 4.10, .03, 4.22, "white", 0), (.03, 4.22, -.25, 4.22, "white", 0), (-.25, 4.02, -.25, 4.22, "white", 1)): loft(B, fs(a), z0, fs(b), z1, s, inward=bool(i))
cap(B, fs(-.25), 4.02, "roof"); loft(C, fs(.015), WT+.17, fs(.015), WT+.23); SP = 19.95
for x in (-CX, CX): B.rev([(.27, 4.0), (.27, 4.10), (.20, 4.12), (.20, 5.32)], 12, (x, SP), "white")
C.wire((CX, SF-.37, WT+.2), (CX, SP, 3.6), (CX, SP, HUBC), (CX, IA, HUBC))
word(K, "ショップ", .52, (4.2, SF-.35, 3.68), X, -Y, level=3.6, hub=(CX, SP)); K.wire((CX, SP, 3.6), (CX, SP, HUBC), (CX, IA, HUBC))
for x in (-3.6, 0, 3.6): box(W, x-1.0, x+1.0, 21.9, 22.15, WT-.02, WT+.03, faces="xXyYz"); W.wire((x, 22, WT-.024), (x, 22, 3.6), (CX, SP, 3.6))
W.wire((CX, SP, 3.6), (CX, SP, HUBC), (CX, IA, HUBC)); hs = dict(hub=(CX, IB))
I.wire((CX, IB, .05), (CX, IA, .05))
# inside: goods on the back wall, drinks fridges, two shelves, counter with the poster above it
yb = SB-.16
box(B, -5.4, -1.2, yb-.30, yb, FL, 2.35, "grey", "xXZ"); [sign(0, 560, 420, 1024, (a, yb-.30, FL), (a+2.1, yb-.30, FL), (a+2.1, yb-.30, 2.35), -Y, **hs) for a in (-5.4, -3.3)]
box(B, -.9, 3.6, yb-.45, yb, FL, 2.35, "dark", "xXZ"); sign(520, 786, 1024, 1024, (-.9, yb-.45, FL), (3.6, yb-.45, FL), (3.6, yb-.45, 2.35), -Y, **hs)
for y in (21.2,):
    box(B, -3.9, -.6, y-.28, y+.28, FL, 1.45, "grey", "xXZ")
    for s in (-1, 1):
        for a in (-3.9, -2.25): b = a+1.65; p, q = (a, b) if s < 0 else (b, a); sign(0, 560, 420, 792, (p, y+s*.28, FL), (q, y+s*.28, FL), (q, y+s*.28, 1.45), Y*s, **hs)
box(B, 4.4, 5.84, 21.6, 22.2, FL, 1.2, "slate", "xyYZ"); box(B, 4.34, 5.84, 21.54, 22.26, 1.2, 1.25, "white", "xyYzZ"); box(B, 4.8, 5.15, 21.7, 22.0, 1.25, 1.52, "dark")
sign(820, 326, 1024, 626, (5.838, 23.9, 1.2), (5.838, 22.8, 1.2), (5.838, 22.8, 2.75), -X, **hs)
# outside signs: welcome banner on the fascia, posters on the front wall, doors, boxes and pipes round the back
sign(420, 196, 1024, 276, (-5.9, SF-.354, 3.42), (-2.5, SF-.354, 3.42), (-2.5, SF-.354, 3.88), -Y, 3.6, (CX, SP)); I.wire((CX, SP, 3.6), (CX, SP, HUBC), (CX, IA, HUBC), (CX, IA, .05))
sign(820, 326, 1024, 626, (-5.55, SF-.006, 1.15), (-4.75, SF-.006, 1.15), (-4.75, SF-.006, 2.32), -Y, **hs); sign(740, 276, 1024, 326, (2.15, SF-.006, 2.42), (3.25, SF-.006, 2.42), (3.25, SF-.006, 2.54), -Y, 3.6, (CX, SP)) ; sign(580, 276, 740, 326, (4.55, g-.012, 1.5), (5.45, g-.012, 1.5), (5.45, g-.012, 1.78), -Y, **hs)
for s, y, st in ((1, 23.4, "slate"), (-1, 22.2, "white")):              # staff door right, store door left
    a, b = sorted((s*6.0, s*6.04)); f = "X" if s > 0 else "x"; box(B, a, b, y-.58, y+.58, FL, 2.42, "dark", "yYZ"+f); a, b = sorted((s*6.04, s*6.055)); box(B, a, b, y-.48, y+.48, FL+.04, 2.32, st, "yYZ"+f)
    B.beam((s*6.05, y-.36*s, 1.2), (s*6.13, y-.36*s, 1.2), (.05, .05), strip="metal", caps="1"); q = (s*6.062, y-.3*s, 1.62), (s*6.062, y+.3*s, 1.62), (s*6.062, y+.3*s, 1.81); sign(420, 276, 580, 326, *q, X*s, **hs)
for a, b, c, d, h in ((-1.4, 1.9, SB-.02, SB+.62, 1.15), (-5.0, -3.9, SB-.02, SB+.62, 1.25)):
    box(B, a, b, c, d, .05, h, "slate", "xXY"); B.add([(a, c, h+.18), (b, c, h+.18), (b, d, h), (a, d, h)], [S("slate", *q) for q in ((0, .1), (b-a, .1), (b-a, .9), (0, .9))], Z); [B.add([(x, c, h), (x, d, h), (x, c, h+.18)], [S("slate", *q) for q in ((0, .1), (.6, .1), (0, .9))], X*s) for x, s in ((a, -1), (b, 1))]
box(B, -6.62, -5.98, 20.1, 21.0, .05, 1.25, "slate", "xyYZ"); box(B, -6.64, -5.98, 20.08, 21.02, 1.0, 1.04, "white", "xyYzZ")
for d in (0, .12): tube([(-6.03, 21.45+d, FL), (-6.03, 21.45+d, 2.6+d), (-6.03, 24.7, 2.6+d)], .035, 4, "dark"); tube([(-5.2+d*1.0, SB+.03, 1.2), (-5.2+d, SB+.03, 2.6+d), (-5.75, SB+.03, 2.6+d)], .035, 4, "dark")
for x in (-2.6, 3.2): box(B, x-.04, x+.04, SB, SB+.02, FL, WT, "dark", "xXY")

# ---- price sign at the road: read by cars from both sides
tx, ty = -8.9, .9; tw = .68; box(B, tx-.14, tx+.14, ty-tw, ty+tw, .05, 6.72, "slate"); box(B, tx-.18, tx+.18, ty-tw-.04, ty+tw+.04, 6.72, 6.80, "white", "xXyYzZ"); box(B, tx-.26, tx+.26, ty-tw-.1, ty+tw+.1, .05, .42, "conc")
for s in (-1, 1):
    e = tx+s*.146; r = Y*s; at = lambda v, z: (e, ty+s*v, z); sign(520, 326, 820, 786, at(-.60, 1.75), at(.60, 1.75), at(.60, 4.45), X*s, hub=(tx, ty))
    word(K, "給油所", .38, (tx+s*.14, ty, 6.22), r, X*s, .02, level=.05, hub=(tx, ty)); word(W, "24時間", .35, (tx+s*.14, ty, 5.45), r, X*s, .02, level=.05, hub=(tx, ty))
    for i, p in enumerate(("172", "183", "151")): word(W, p, .36, (e, ty, 3.80-.89*i), r, X*s, .03, level=.05, hub=(tx, ty))
    for v in (-.655, .655): C.add([at(v-.025, .5), at(v+.025, .5), at(v+.025, 6.65), at(v-.025, 6.65)], zero(4), X*s); root(C, at(v, .6), X*s, hub=(tx, ty))
    C.add([at(-.6, 4.85), at(.6, 4.85), at(.6, 4.90), at(-.6, 4.90)], zero(4), X*s); root(C, at(0, 4.87), X*s, hub=(tx, ty))
for F in (I, C, K, W): F.wire((tx, ty, .05), (CX, ty, .05), (CX, IA, .05))

for n, F in (("Body", B), ("Ground", G), ("Signs", I), ("Glass", GL), ("NeonCyan", C), ("NeonPink", K), ("NeonWhite", W)):
    o = F.obj(n); bm = bmesh.new(); bm.from_mesh(o.data); n == "Glass" or bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4); bm.to_mesh(o.data); bm.free(); part(n, [o])
