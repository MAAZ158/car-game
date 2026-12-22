# Kiri_Pagoda: tall four-storey pagoda after Maaz's photos, black with a green roof or red with a black roof. Platform with stairs on all four sides, 15.5 x 15.5 x 24.6 m.
# One side is built facing -Y and repeated four times. Body (sheet), Windows (neon lattice panels, joined by slivers hidden inside). No lettering, no crest.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriLamps"))
import kit
from kit import *
SHEET = "Kiri_Pagoda_Sheet.png"; STRIP = ["red", "planks", "bracket", "tile", "pan", "stone", "blocks", "bars"]      # 128 px each, 2 m across (blocks: 4 m), repeating sideways
COL = {"red": (.075, .066, .062), "planks": (.048, .041, .038), "bracket": (.075, .066, .062), "tile": (.10, .40, .30), "pan": (.045, .20, .155), "stone": (.56, .55, .52), "blocks": (.50, .49, .47), "bars": (.03, .027, .025)}      # black wood ("red" is the painted wood's strip), green tiles
OTHER = {"Red": {"red": (.56, .085, .055), "planks": (.36, .055, .04), "bracket": (.54, .08, .05), "bars": (.20, .035, .025), "tile": (.085, .088, .098), "pan": (.036, .037, .042)}}      # second colour map for the same mesh: red wood, black tiles
def pagoda_sheet():
    N, H = 1024, 128; u, y = np.meshgrid((np.arange(N)+.5)/N, (np.arange(H)+.5)/H); hgt, rgh = np.zeros((N, N)), np.zeros((N, N)); tone = np.zeros((N, N, 1)); base = {}
    for k, s in enumerate(STRIP):
        g = np.random.RandomState(70+k); soft = sum(np.sin(2*pi*(g.randint(1, 7)*u+g.randint(0, 2)*y)+g.uniform(0, 6))/(i+2) for i in range(6)); soft = (soft-soft.min())/np.ptp(soft)
        fine = g.rand(H, N); grain = np.repeat(g.rand(H, N//32), 32, 1)*.6+np.repeat(g.rand(H, 1), N, 1)*.4; h = .5+.05*soft; t = .92+.12*soft; r0 = .55
        if s in ("red", "planks", "bars"): t = t*(.90+.14*grain); h = .5+.12*grain
        if s == "planks": c = np.abs((u*8) % 1-.5)*2; gap = np.clip((c-.93)*20, 0, 1); t = t*(1-.65*gap)*(.9+.2*g.rand(8)[(u*8).astype(int)]); h = h-.4*gap
        if s == "bracket":                                            # rows of stacked blocks, each wider than the one below it
            c = np.abs((u*6) % 1-.5)*2; w = np.where(y < .34, .42, np.where(y < .67, .64, .88)); gap = np.clip((c-w)*14, 0, 1); line = np.clip(1-np.abs((y*3) % 1-.03)*14, 0, 1)
            t = t*(1-.55*gap)*(1-.45*line)*(.9+.1*grain); h = .8-.6*gap-.25*line
        if s in ("tile", "pan"):                                      # glazed tiles overlapping down the slope, six per 2 m
            f = (u*6) % 1; step = np.clip(f/.10, 0, 1); t = t*(.55+.45*step)*(.88+.2*g.rand(6)[(u*6).astype(int)]); h = .3+.5*(1-f)*step; r0 = .55
        if s == "stone": t = t*(.93+.12*fine); r0 = .8
        if s == "blocks":                                             # four courses of cut stone
            row = np.minimum((y*4).astype(int), 3); a = u*4+.5*(row % 2)+.13*row; c = np.abs(a % 1-.5)*2; e = np.maximum(c-.965, 0)*28; e = np.clip(np.maximum(e, np.abs((y*4) % 1-.5)*2*12-11), 0, 1)
            t = t*(1-.5*e)*(.88+.22*g.rand(64)[(a.astype(int) % 4)+8*row])*(.94+.1*fine); h = .7-.5*e+.08*fine; r0 = .85
        r = slice(N-(k+1)*H, N-k*H); hgt[r] = h; rgh[r] = r0+.08*(1-soft); tone[r] = t[..., None]; base[s] = r
    def px(col):
        c = np.ones((N, N, 4))
        for s, r in base.items(): c[r, :, :3] = np.array(col[s])*tone[r]
        return c
    maps(SHEET, px(COL), hgt, P["materials"]["sheet"], rough=rgh); [write_png(os.path.join(TEX, "Kiri_Pagoda_Sheet_%s.png" % n), px({**COL, **c})) for n, c in OTHER.items()]
def S(strip, a, b): k = STRIP.index(strip); e = 2/1024; return (a/(4 if strip == "blocks" else 2), 1-(k+1)/8+e+min(max(b, 0), 1)*(1/8-2*e))
kit.S = S; pagoda_sheet(); B, W = Faces(), Faces()                      # one side; copied round at the end
V = lambda x, out, z: Vector((x, -out, z))                             # a point of the side: x along it, out from the middle, height

def wall(x0, x1, out, z0, z1, strip, n=-Y): B.add([V(x0, out, z0), V(x1, out, z0), V(x1, out, z1), V(x0, out, z1)], [S(strip, x0, 0), S(strip, x1, 0), S(strip, x1, 1), S(strip, x0, 1)], n)
def deck(o0, o1, z, strip, n=Z):
    """flat ring piece between two squares (half widths o0 < o1)"""
    B.add([V(-o1, o1, z), V(o1, o1, z), V(o0, o0, z), V(-o0, o0, z)], [S(strip, -o1, 0), S(strip, o1, 0), S(strip, o0, 1), S(strip, -o0, 1)], n)
def bar(p, q, w, d, strip="red"):
    """wooden bar on a wall: front and two sides, no back; w across, d out from the wall line on both sides"""
    p, q = Vector(p), Vector(q); u = (q-p).normalized(); c = u.cross(-Y).normalized()*(w/2); f = -Y*(d/2); L = (q-p).length; o = p.x*.7+p.z*.3
    for a, b, n in ((-c+f, c+f, -Y), (c+f, c-f, c), (-c-f, -c+f, -c)): B.add([p+a, p+b, q+b, q+a], [S(strip, o, .1), S(strip, o, .9), S(strip, o+L, .9), S(strip, o+L, .1)], n)
def lattice(x0, x1, out, z0, z1, nv, nh, w=.05):
    """glowing panel 3 cm off the wall, flat bars 4 cm in front of it; the ends run into the posts and beams around it"""
    W.add([V(x0, out+.03, z0), V(x1, out+.03, z0), V(x1, out+.03, z1), V(x0, out+.03, z1)], [(0, 0)]*4, -Y); W.wire(V(x0, out+.03, z1), V(0, 0, z1))
    for k in range(1, nv): x = x0+(x1-x0)*k/nv; e = w*(1.8 if k*2 == nv else 1)/2; B.add([V(x-e, out+.07, z0), V(x+e, out+.07, z0), V(x+e, out+.07, z1), V(x-e, out+.07, z1)], [S("bars", 0, .3), S("bars", 0, .6), S("bars", 1, .6), S("bars", 1, .3)], -Y)
    for k in range(1, nh): z = z0+(z1-z0)*k/nh; B.add([V(x0, out+.075, z-w/2), V(x1, out+.075, z-w/2), V(x1, out+.075, z+w/2), V(x0, out+.075, z+w/2)], [S("bars", 0, .3), S("bars", 1, .3), S("bars", 1, .6), S("bars", 0, .6)], -Y)

KS = [-1, -.86, -.6, 0, .6, .86, 1]
def roof(WE, wi, ze, zt, rolls, bands, lift, wall_o, zs):
    """one quarter of a roof: eave half width WE at height ze, top half width wi at zt, corners lifted; under it the eave boards, rafters and brackets from wall_o"""
    D = WE-wi; hc = .5 if bands > 1 else 1; h = lambda d: ze+(zt-ze)*(hc*d/D+(1-hc)*(d/D)**2)
    Pt = lambda x, d: V(x, WE-d, h(d)+lift*max(0, 1-(WE-abs(x))/(WE*.62))**2*(1-d/D)**1.5); ds = [D*k/bands for k in range(bands+1)]; run = [0]
    for a, b in zip(ds, ds[1:]): run.append(run[-1]+((b-a)**2+(h(b)-h(a))**2)**.5)
    for i, (a, b) in enumerate(zip(ds, ds[1:])):
        for k0, k1 in zip(KS, KS[1:]): B.add([Pt(k0*(WE-a), a), Pt(k1*(WE-a), a), Pt(k1*(WE-b), b), Pt(k0*(WE-b), b)], [S("pan", run[i], .2), S("pan", run[i], .8), S("pan", run[i+1], .8), S("pan", run[i+1], .2)], Z)
    for k in range(rolls):                                             # round tile rolls up the slope
        x = (k-(rolls-1)/2)*(2*WE-.5)/rolls; lim = min(D, WE-abs(x)-.04); R = []; r, t = .18, .18
        q = [-.03]+[d for d in ds[1:-1] if d < lim-.25]+[lim]
        for d in q: p = Pt(x, d); R.append([p-X*r-Z*.02, p-X*r*.5+Z*t, p+X*r*.5+Z*t, p+X*r-Z*.02])
        for i, (a, b) in enumerate(zip(R, R[1:])):
            o = k*.11; l0, l1 = (sum((R[j+1][0]-R[j][0]).length for j in range(i+m)) for m in (0, 1))
            for m in range(3): B.add([a[m], a[m+1], b[m+1], b[m]], [S("tile", l0, m/3), S("tile", l0, (m+1)/3), S("tile", l1, (m+1)/3), S("tile", l1, m/3)], [-X+Z*.6, Z, X+Z*.6][m])
        B.add(R[0], [S("stone", x, v) for v in (.2, .4, .6, .8)], -Y)   # pale round end tile
    for a, b in zip(KS, KS[1:]):                                        # eave edge, then the boards under it back to the brackets
        p, q = Pt(a*WE, 0), Pt(b*WE, 0); i = lambda k: V(k*wall_o, wall_o, zs)
        B.add([p-Z*.30, q-Z*.30, q, p], [S("red", a*WE, .1), S("red", b*WE, .1), S("red", b*WE, .9), S("red", a*WE, .9)], -Y); B.add([p-Z*.30, q-Z*.30, i(b), i(a)], [S("planks", a*WE, .1), S("planks", b*WE, .1), S("planks", b*WE, .9), S("planks", a*WE, .9)], -Z)
    for k in range(RAFT):                                              # rafters: square ends under the eave
        f = 2*(k+.5)/RAFT-1; o = Pt(f*WE, 0)+Y*.10-Z*.29; j = V(f*wall_o, wall_o, zs+.02); w = X*.07
        B.add([o-w-Z*.16, o+w-Z*.16, j+w-Z*.16, j-w-Z*.16], [S("red", 0, .2), S("red", 0, .7), S("red", 1, .7), S("red", 1, .2)], -Z); B.add([o-w-Z*.16, o+w-Z*.16, o+w, o-w], [S("stone", 0, .3), S("stone", .1, .3), S("stone", .1, .6), S("stone", 0, .6)], -Y)
        for s in (-1, 1): B.add([o+w*s-Z*.16, j+w*s-Z*.16, j+w*s, o+w*s], [S("red", 0, .2), S("red", 1, .2), S("red", 1, .6), S("red", 0, .6)], X*s)
    # hip ridge along the corner, ending in a carved stone horn
    c = (X+Y).normalized(); R = [Pt(WE-d, d) for d in ([.35, D*.5, D] if bands == 1 else [.35, D*.3, D*.62, D-.02])]; R = [[p-c*.15, p-c*.10+Z*.26, p+c*.10+Z*.26, p+c*.15] for p in R]
    for i, (a, b) in enumerate(zip(R, R[1:])):
        for m in range(3): B.add([a[m], a[m+1], b[m+1], b[m]], [S("tile", i*.8, .2), S("tile", i*.8, .7), S("tile", i*.8+.8, .7), S("tile", i*.8+.8, .2)], [-c, Z, c][m])
    e = Pt(WE, 0); d = (X-Y).normalized(); B.beam(e-d*.65+Z*.12, e+d*.10+Z*.20, (.30, .36), (.24, .34), strip="stone", caps="0"); B.beam(e+d*.02+Z*.16, e+d*.24+Z*.62, (.24, .30), (.10, .12), strip="stone")

def storey(z0, h0, z1, zb, inner, posts, side):
    """walls of one floor between z0 and z1, brackets above up to zb. h0: half width; inner: half width of the door bay; side: what fills the side bays"""
    wall(-h0, h0, h0, z0, z1, "planks"); rail = z0+(z1-z0)*.36; head = z1-.38
    for z, w in ((z0+.10, .20), (rail, .14), (head+.06, .30)): bar(V(-h0, h0, z), V(h0, h0, z), w, .26 if z != rail else .2)
    lattice(-inner, inner, h0, z0+.2, head, 6 if side else 4, 5 if side else 4)
    if side:
        for s in (-1, 1): a, b = sorted((s*(inner+.45), s*(h0-.45))); lattice(a, b, h0, rail, head, 4, 4); [bar(V(x, h0, rail), V(x, h0, head), .12, .2) for x in (a, b)]
    for i, (g0, g1, st) in enumerate(((0, .28, "bracket"), (.28, .56, "bracket"))):          # two stepped rows of bracket blocks
        a, b = (zb-z1)*i/2+z1, (zb-z1)*(i+1)/2+z1; deck(h0+g0, h0+g1, a, "planks", -Z); wall(-h0-g1, h0+g1, h0+g1, a, b, st)
def balcony(hb, h0, z):
    """floor round the storey with a railing, standing on the roof below"""
    deck(h0, hb, z, "planks"); wall(-hb, hb, hb, z-.32, z, "red"); o = hb-.09
    for t, w in ((.40, .09), (.92, .12)): B.beam(V(-o, o, z+t), V(o, o, z+t), (.09, w), strip="red", caps="")
    for x in (o, -o/3, o/3): B.beam(V(x, o, z), V(x, o, z+1.12), (.15, .15), strip="red", caps="1")

RAFT = 5
# ---- stone platform with stairs
FZ = 2.2; B.add([V(-5.85, 5.85, 0), V(5.85, 5.85, 0), V(5.75, 5.75, FZ-.22), V(-5.75, 5.75, FZ-.22)], [S("blocks", x, y) for x, y in ((-5.85, 0), (5.85, 0), (5.75, 1), (-5.75, 1))], -Y)
deck(5.75, 5.85, FZ-.22, "stone", -Z); wall(-5.85, 5.85, 5.85, FZ-.22, FZ, "stone"); deck(3.5, 5.85, FZ, "stone")
for k in range(8):
    o = 7.75-.24*k; z = FZ/8*(k+1); wall(-1.2, 1.2, o, z-FZ/8, z, "stone"); B.add([V(-1.2, o, z), V(1.2, o, z), V(1.2, o-.24, z), V(-1.2, o-.24, z)], [S("stone", x, y) for x, y in ((-1.2, .2), (1.2, .2), (1.2, .6), (-1.2, .6))], Z)
for s in (-1, 1):
    pr = [(7.75, 0), (7.75, .36), (5.83, FZ+.14), (5.83, 0)]; a, b = s*1.2, s*1.52
    for x, n in ((a, -X*s), (b, X*s)): B.add([V(x, *p) for p in pr], [S("blocks", o, z/FZ) for o, z in pr], n)
    for p, q, n in ((pr[0], pr[1], -Y), (pr[1], pr[2], Z-Y), (pr[2], pr[3], Y)): B.add([V(a, *p), V(b, *p), V(b, *q), V(a, *q)], [S("stone", 0, .2), S("stone", .32, .2), S("stone", .32, .8), S("stone", 0, .8)], n)
# ---- four storeys: floor, half width, wall top, bracket top, door bay | roof: eave half width, top half width, eave height, top height, rolls
storey(FZ, 3.6, 5.45, 6.15, 1.25, 3, True)
B.rev([(.42, FZ), (.33, FZ+.24)], 6, c=(3.6, -3.6), strip="stone"); B.rev([(.27, FZ), (.25, 5.5)], 8, c=(3.6, -3.6), strip="red", uv=lambda t, z: S("red", z, t))      # round corner pillars, whole
for x in (-1.47, 1.47):                                                # pillars beside the door: only the half in front of the wall
    for r0, r1, z0, z1, n, s in ((.42, .33, FZ, FZ+.24, 3, "stone"), (.27, .25, FZ, 5.5, 4, "red")):
        for k in range(n): a, b = pi*k/n, pi*(k+1)/n; q = lambda a, r, z: V(x+r*cos(a), 3.6+r*sin(a), z); B.add([q(a, r0, z0), q(b, r0, z0), q(b, r1, z1), q(a, r1, z1)], [S(s, z, y) for z, y in ((z0, k/n), (z0, (k+1)/n), (z1, (k+1)/n), (z1, k/n))], V(cos((a+b)/2), sin((a+b)/2), 0))
roof(6.0, 3.75, 6.5, 8.0, 17, 1, .55, 4.16, 6.15)
for hb, h0, z, z1, zb, inner, r in ((3.75, 2.9, 8.2, 10.35, 10.9, .95, (4.95, 3.0, 11.2, 12.5, 14, 1, .5)), (3.0, 2.35, 12.7, 14.65, 15.15, .8, (4.5, 2.45, 15.4, 16.7, 13, 1, .5)), (2.45, 1.85, 16.9, 18.55, 19.05, .65, (4.1, .3, 19.25, 22.0, 10, 2, .55))):
    balcony(hb, h0, z); storey(z, h0, z1, zb, inner, 3, False)
    B.beam(V(h0, h0, z), V(h0, h0, z1), (.28, .28), strip="red", caps=""); [bar(V(x, h0, z), V(x, h0, z1), .24, .30) for x in (-inner-.1, inner+.1)]
    roof(*r, h0+.56, zb)

def around(F, name):
    """the four sides from one, corners joined"""
    G = Faces(); it = iter(F.uv); faces = [(f, [next(it) for _ in f]) for f in F.f]
    for k in range(4):
        m = Matrix.Rotation(k*pi/2, 3, 'Z')
        for f, uv in faces: i = len(G.v); G.v += [m@F.v[j] for j in f]; G.f.append(list(range(i, i+len(f)))); G.uv += uv
    if name == "Body":                                                 # stone finial on top
        G.beam((0, 0, 21.85), (0, 0, 22.25), (.95, .95), strip="stone", caps="1"); G.rev([(.36, 22.2), (.46, 22.45), (.26, 22.62), (.44, 22.95), (.34, 23.3), (.14, 23.55), (.17, 23.8), (.02, 24.6)], 7, strip="stone")
    else: G.wire(*[(0, 0, z) for z in (5.07, 9.97, 14.27, 18.17)])
    o = G.obj(name); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(o.data); bm.free(); return part(name, [o])
around(B, "Body"); around(W, "Windows")
