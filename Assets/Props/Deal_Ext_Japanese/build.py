# Deal_Ext_Japanese: Japanese dealership outside in three stacking pieces round the game's room (14.56 x 22.40 m), after Maaz's picture and DEALERSHIP_EXTERIORS.md.
# V1 ground floor 5.32 | V2 upper floor 3.92 with the tiled eave at its foot (so any number of floors ends under the roof's own eave) | V3 roof with sign.
# The middle of the room is the origin. Front (|x| < 6.45) and sides (y < -0.56) stay open: the game puts its glass there.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriLamps"))
import kit
from kit import *
kirigaoka_sheet(); B, T, G, W, C = Faces(), Faces(), Faces(), Faces(), Faces()     # Body, Trim, Sign, Lamps, Cover
def S(reg, a, b): return sheet_uv(reg, a, min(max(b, 0), 1)) if REGIONS[reg][4] else sheet_uv(reg, .5, .5)
kit.S = S
IX, IY = 7.31, 11.26                                                   # nothing nearer to the room than this
PX, PF, PB = 7.78, -11.70, 11.46                                       # faces of the posts: sides, front, back
OX, OF, OB = 7.83, -11.75, 11.50                                       # the outermost line below the eaves
XE, YE = 8.38, 12.38                                                   # eave line (sides, front); the back stays at OB
V = lambda *p: Vector(p); GLASS_END = -.56; MID, POST = 7, 13          # MID, POST: boards of the sheet whose tone the beams and posts take
flat = lambda reg, n: [S(reg, 0, 0)]*n

def box(F, x0, x1, y0, y1, z0, z1, faces="FBLRTU", tone=POST, reg="light_planks"):
    """box with the grain along its longest side. faces: Front (-y), Back, Left (-x), Right, Top, Under"""
    lo, hi = (x0, y0, z0), (x1, y1, z1); g = max(range(3), key=lambda i: hi[i]-lo[i])
    for k, (ax, sg) in {"F": (1, -1), "B": (1, 1), "L": (0, -1), "R": (0, 1), "T": (2, 1), "U": (2, -1)}.items():
        if k not in faces: continue
        a, b = [i for i in range(3) if i != ax]; pts, uv = [], []
        for i, j in ((0, 0), (1, 0), (1, 1), (0, 1)):
            p = [0, 0, 0]; p[ax] = (lo, hi)[sg > 0][ax]; p[a] = (lo, hi)[i][a]; p[b] = (lo, hi)[j][b]; pts.append(V(*p))
            along, across = (i, j) if a == g else (j, i)
            uv.append(S(reg, .2*tone+.025+.15*across, .28+.7*along) if reg.endswith("planks") else S(reg, p[a]+.3*p[ax], (p[b]-lo[b])/(hi[b]-lo[b])))
        F.add(pts, uv, [sg*(i == ax) for i in range(3)])
def boards(p, q, z0, z1, n):
    p, q = V(*p, 0), V(*q, 0); o = p.x+p.y; L = (q-p).length; B.add([p+Z*z0, q+Z*z0, q+Z*z1, p+Z*z1], [S("light_planks", o, 0), S("light_planks", o+L, 0), S("light_planks", o+L, 1), S("light_planks", o, 1)], n)

def lantern(c, z0, z1, n, za, inside):
    """paper lantern hanging in front of a post: glowing barrel, dark caps, a bracket at za. inside: where its hidden sliver goes in the frame"""
    x, y = c; h = z1-z0; r = .235
    for (a, ra), (b, rb) in (((z0, r*.86), (z0+h*.5, r)), ((z0+h*.5, r), (z1, r*.86))): W.rev([(ra, a), (rb, b)], 6, c=c, uv=lambda t, z: (0, 0))
    B.rev([(r*.94, z1-.015), (r*.42, z1+.11)], 6, c=c, uv=lambda t, z: S("flat_black", 0, 0), cap0=False, cap1=False)
    for ring, d, zz in ((r*.94, -Z, z1-.015), (r*.42, Z, z1+.11), (r*.88, -Z, z0-.06), (r*.88, Z, z0+.004)): B.add([(x+ring*cos(pi*k/3), y+ring*sin(pi*k/3), zz) for k in range(6)], flat("flat_black", 6), d) if d == Z or zz < z0 else None
    B.rev([(r*.88, z0-.06), (r*.88, z0+.004)], 6, c=c, uv=lambda t, z: S("flat_black", 0, 0))
    B.wire(V(x, y, z0-.03), V(x, y, z1+.16)); p = V(x, y, za); n = V(*n, 0); B.beam(p-n*.30, p+n*.05, (.07, .09), strip="flat_black", caps="1"); B.beam(V(x, y, z1+.10), p, (.04, .04), strip="flat_black", caps="")
    W.wire(V(x, y, z1), V(x, y, za), p-n*.42, inside); W.wire(V(x+r*.86, y, z1), V(x, y, z1+.02), V(x, y, z1))

def frame(z0, zb, z1, foot):
    """posts and board walls of one floor: from z0 up to the beam (zb..z1) that runs all round"""
    for s in (-1, 1):
        a = lambda u, v: sorted((s*u, s*v)); side = "R" if s > 0 else "L"; inner = "L" if s > 0 else "R"
        box(B, *a(IX, PX), PF, -IY, z0, zb, "FBLR"); box(B, *a(6.45, 6.83), PF+.03, -IY, z0, zb, "FBLR", 1)      # corner: outer and inner post, boards between them
        boards((s*6.83, -11.56), (s*IX, -11.56), z0, zb, -Y); box(B, *a(6.83, IX), -11.56, -IY, z0, zb, "B", 1)
        box(B, *a(IX, PX), GLASS_END, -.10, z0, zb, "F"+"B"+side+inner); box(B, *a(IX, PX), 10.98, PB, z0, zb, "FB"+side)
        for y in (3.6, 7.3): box(B, *a(7.55, PX), y-.18, y+.18, z0, zb, "FB"+side, 1)
        boards((s*7.62, -.10), (s*7.62, 10.98), z0, zb, X*s)
        for f in (.17, .80): z = z0+(zb-z0)*f; box(B, *a(7.60, 7.69), -.10, 10.98, z-.05, z+.05, side+"U", MID)
        x = s*2.5; box(B, x-.18, x+.18, 11.3, PB, z0, zb, "BLR", 1); box(B, *a(6.95, IX), 11.3, PB, z0, zb, "B"+inner)
        box(B, *a(IX, OX), OF, OB, zb, z1, "FBUT"+side+inner, MID)      # beam along the side
    boards((-7, 11.38), (7, 11.38), z0, zb, Y); box(B, -IX, IX, 11.28, OB, zb, z1, "BUT", MID); box(B, -IX, IX, OF, -IY, zb, z1, "FBUT", MID)
    for f in (.17, .80): z = z0+(zb-z0)*f; box(B, -7, 7, 11.36, 11.43, z-.05, z+.05, "BU", MID)
def lanterns(z0, z1, za, zb):
    pts = [V(sx*7.55, y, zb) for sx, y in ((-1, -.33), (-1, -11.45), (1, -11.45), (1, -.33))]
    for (sx, y), i in zip(((-1, -.33), (-1, -11.45), (1, -11.45), (1, -.33)), pts):
        if y < -5: lantern((sx*7.5, -12.03), z0, z1, (0, -1), za, i)
        else: lantern((sx*8.11, y), z0, z1, (sx, 0), za, i)
    W.wire(*pts)

# ---- tiles. A slope is given by the middle of its eave line, its half length and run; t = 0 at the eave, 1 at its top edge
COL, BUMP = .93, .085                                                   # a real tile roll every COL metres, two painted ones in it
def slope(P, half, run, bands, n, x0=None, x1=None, L=4.5):
    """corrugated tiles. P(x, t): the smooth surface; half(t): half length at t (the hips); x0, x1: straight ends instead of a hip"""
    lo, hi = -half(0) if x0 is None else x0, half(0) if x1 is None else x1; m = 2*round((hi-lo)/COL); xs = [lo+(hi-lo)*k/m for k in range(m+1)]
    top = lambda x: min(1, max(0, (half(0)-abs(x))/(half(0)-half(1)))) if (x < 0 and x0 is None) or (x >= 0 and x1 is None) else 1
    up = lambda k, t: P(xs[k], t)+Z*(BUMP if k % 2 else 0); uv = lambda k, t: S("roof", xs[k]*(4/14)/(COL/2), (t*run/L) % 1.0001)
    for k in range(m):
        for t0, t1 in zip(bands, bands[1:]):
            q = [(k, min(t0, top(xs[k]))), (k+1, min(t0, top(xs[k+1]))), (k+1, min(t1, top(xs[k+1]))), (k, min(t1, top(xs[k])))]; q = [p for i, p in enumerate(q) if p != q[i-1]]
            if len(q) > 2: T.add([up(*p) for p in q], [uv(*p) for p in q], Z*2+n)
    for k in range(1, m, 2): T.add([up(k-1, 0), up(k+1, 0), up(k, 0)], [S("tile_ends", 4/28+d, h) for d, h in ((-.12, .1), (.12, .1), (0, .9))], n)
def bar(pts, w, h, end=None):
    """rounded ridge of dark tiles along the points"""
    R = []
    for i, p in enumerate(pts):
        u = (pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]).normalized(); c = u.cross(Z).normalized(); R.append([p-c*w-Z*.14, p-c*w*.6+Z*h, p+c*w*.6+Z*h, p+c*w-Z*.14])
    o = 0
    for a, b in zip(R, R[1:]):
        l = (b[0]-a[0]).length
        for k, n in enumerate((-(a[3]-a[0])+Z*.3, Z, a[3]-a[0]+Z*.3)): T.add([a[k], a[k+1], b[k+1], b[k]], [S("tile_ends", x, y) for x, y in ((o, 0), (o, 1), (o+l, 1), (o+l, 0))] if k != 1 else flat("flat_dark_grey", 4), n)
        o += l
    for r, d in ((R[0], pts[0]-pts[1]), (R[-1], pts[-1]-pts[-2])): T.add(r, flat("flat_dark_grey", 4), d)
def horn(p, d, s, segs=3):
    """end tile curling up and back over, as in the picture. d: outwards, s: size"""
    d = V(d.x, d.y, 0).normalized(); c = d.cross(Z); R = []
    for f, z, w, h in ((-.25, 0, .16, .15), (.22, .12, .17, .17), (.34, .48, .13, .13), (.08, .66, .07, .07))[:segs+1]:
        q = p+d*f*s+Z*z*s; g = {0: Z, .12: (Z-d).normalized(), .48: -d}.get(z, -Z*.6-d*.6); R.append([q-c*w*s-g*h*s, q-c*w*s+g*h*s, q+c*w*s+g*h*s, q+c*w*s-g*h*s])
    for a, b in zip(R, R[1:]):
        m = sum(a+b, V(0, 0, 0))/8
        for k in range(4): j = (k+1) % 4; T.add([a[k], a[j], b[j], b[k]], flat("flat_dark_grey", 4), (a[k]+a[j]+b[k]+b[j])/4-m)
    T.add(R[-1], flat("flat_dark_grey", 4), sum(R[-1], V(0, 0, 0))-sum(R[-2], V(0, 0, 0)))

ZE, LIFT = .30, .16                                                    # top of the tiles at the eave line, how far the corners rise
def eaves(rs, rf, rb, zt, curve, bands, back):
    """tiled slopes: runs of the sides, front and back, height of the top edge. back: is there a slope at the back too, or do the sides end in a board there"""
    h = lambda t: ZE+(zt-ZE)*((1-curve)*t+curve*t*t); yb = OB; ym = (yb-YE)/2 if back else 0
    lift = lambda e, t: LIFT*max(0, 1-e/3)**2*(1-t)**2
    hx = lambda t: XE-rs*t; ry = (rf+rb)/2
    yf, ybk = (lambda t: -YE+rf*t), (lambda t: yb-rb*t if back else yb)
    front = lambda x, t: V(x, yf(t), h(t)+lift(hx(t)-abs(x), t)); rear = lambda x, t: V(x, ybk(t), h(t)+lift(hx(t)-abs(x), t))
    slope(front, hx, rf, bands, -Y)
    if back: slope(rear, hx, rb, bands, Y)
    for s in (-1, 1):
        if back:                                                      # along the side: x is measured from the middle of the eave line; the hips are not the same at both ends
            half = lambda t: (yb+YE)/2-ry*t
            def side(u, t, s=s):
                y = ym+(rf-rb)/2*t+u; return V(s*hx(t), y, h(t)+lift(half(t)-abs(u), t))
            slope(side, half, rs, bands, X*s)
        else: slope(lambda y, t, s=s: V(s*hx(t), y, h(t)+lift(y-yf(t), t)), lambda t: YE-rf*t, rs, bands, X*s, x1=yb)
    # edge under the tiles, soffit and rafters
    KX = [-1, -.8, -.5, .5, .8, 1]; soff = .15
    def under(p, q, ip, iq, n):
        L0 = p.x+p.y; L1 = L0+(q-p).length; k = 4/14/.4
        T.add([p-Z*.15, q-Z*.15, q, p], [S("tile_ends", L0*k, 0), S("tile_ends", L1*k, 0), S("tile_ends", L1*k, 1), S("tile_ends", L0*k, 1)], n)
        T.add([p-Z*.15, q-Z*.15, iq, ip], [S("light_planks", L0, .3), S("light_planks", L1, .3), S("light_planks", L1, .95), S("light_planks", L0, .95)], -Z)
    zi = .10; ends = [(front, -Y, -11.48)]+([(rear, Y, 11.28)] if back else [])
    for P, n, yi in ends:
        for a, b in zip(KX, KX[1:]): under(P(a*XE, 0), P(b*XE, 0), V(a*7.55, yi, zi), V(b*7.55, yi, zi), n)
    ysd = [-YE, -10, -7, 0, 8.6, yb] if back else [-YE, -10, -7, 0, yb]
    for s in (-1, 1):
        q = lambda y: V(s*XE, y, ZE+lift(min(y+YE, yb-y if back else 99), 0)); inn = lambda y: V(s*7.55, max(y, -11.48) if y < 11.28 or not back else 11.28, zi)
        for a, b in zip(ysd, ysd[1:]): under(q(a), q(b), inn(a), inn(b), X*s)
        if not back: T.add([V(s*XE, yb, .15), V(s*XE, yb, ZE), V(s*hx(1), yb, zt), V(s*hx(1), yb, zi), V(s*7.55, yb, zi)], flat("flat_brown", 5), Y)
        for k in range(33 if back else 12): y = -11.2+k*(.70 if back else 2.03); raft(q(y)-Z*.15, V(s*7.55, y, zi), X*s)
    for P, n, yi in ends if not back else ends[:1]:
        for k in range(23 if back else 13): x = -7.2+k*(14.4/22 if back else 1.2); raft(P(x, 0)-Z*.15, V(x, yi, zi), n)
    # hip ridges with a curled end tile
    for s in (-1, 1):
        for P in [front]+([rear] if back else []):
            ts = [.05, .12, .25, .4, .55, .75, 1] if back else [.14, 1]; pts = [P(s*hx(t), t)+Z*.05 for t in ts]; bar(pts, .15 if not back else .19, .17 if not back else .24); d = pts[0]-pts[-1]; horn(pts[0]-V(d.x, d.y, 0).normalized()*(.42 if not back else .55), d, .52 if not back else .75, 2 if not back else 3)
    return h
def raft(o, i, n):
    w = n.cross(Z)*.055; o = o-n*.05+Z*.03
    T.add([o-w-Z*.10, o+w-Z*.10, i+w-Z*.04, i-w-Z*.04], [S("light_planks", x, y) for x, y in ((.03, .3), (.15, .3), (.15, .9), (.03, .9))], -Z); T.add([o-w-Z*.10, o+w-Z*.10, o+w, o-w], flat("flat_beige", 4), n)

def cover(z):
    """thin boarded deck just under the top of a floor, inside the 0.28 m the game's own floor slab takes; the escalators' opening stays free"""
    hx, h0, h1 = 2.0, 3.32, 8.44
    for x0, x1, y0, y1 in ((-7.5, 7.5, -11.32, h0), (-7.5, 7.5, h1, 11.4), (-7.5, -hx, h0, h1), (hx, 7.5, h0, h1)):
        for h, d in ((z, Z), (z-.008, -Z)): C.add([V(x0, y0, h), V(x1, y0, h), V(x1, y1, h), V(x0, y1, h)], [S("light_planks", x, b) for x, b in ((x0, .3), (x1, .3), (x1, .98), (x0, .98))], d)
def plaque(w, z0, z1, y):
    """blank dark board"""
    G.beam((0, y, z0), (0, y, z1), (w, .08), strip="flat_black", up=Y)

if VARIANT == 1:
    frame(.16, 4.87, 5.32, True); lanterns(4.02, 4.78, 5.02, 5.10); cover(5.30)
    for s in (-1, 1):
        a = lambda u, v: sorted((s*u, s*v)); out, inn = ("R", "L") if s > 0 else ("L", "R")
        x0, x1 = a(6.40, OX); CON = "concrete"                           # stone feet; the lowest points are alike at the front and back so that the pivot is the middle of the room
        box(B, x0, x1, OF, -IY, .012, .16, "FBLRT", reg=CON); B.add([(x0, OF, .012), (x1, OF, .012), (x1, -OB, 0), (x0, -OB, 0)], flat("flat_grey", 4), -Z)
        box(B, *a(IX, OX), GLASS_END, OB, 0, .16, "FBT"+out+inn, reg=CON)
        box(B, *a(2.48, 2.72), -11.62, -IY, 0.012, 4.87, "FBLR", 1)      # slim posts
        box(T, *a(1.26, 1.44), PF, -IY, .012, 3.40, "FBLR", 1)
    box(B, -IX, IX, 11.28, OB, .012, .16, "BT", reg="concrete")
    box(T, -2.74, 2.74, OF, -IY, 3.38, 3.64, "FBLRTU", 1)   # the door's head beam, from slim post to slim post
    plaque(2.1, 3.70, 4.14, -11.66); box(T, -1.17, 1.17, -11.62, -11.52, 3.64, 4.20, "FBLRT", MID)
if VARIANT == 2:
    frame(.45, 3.60, 3.92, False); lanterns(2.25, 3.12, 3.42, 3.76); cover(3.90)
    for s in (-1, 1):
        a = lambda u, v: sorted((s*u, s*v)); out, inn = ("R", "L") if s > 0 else ("L", "R")
        box(B, *a(2.48, 2.72), -11.62, -IY, .6, 3.60, "FBLR", 1)
        box(B, *a(IX, 7.60), -OB, OB, 0, .68, "TB"+inn+out, MID)             # sill behind the eave
    box(B, -7.6, 7.6, -OB, -IY, 0, .68, "FTB", MID); box(B, -IX, IX, 11.28, OB, 0, .5, "BT", MID)
    eaves(.83, .83, 0, .64, 0, [0, 1], False); plaque(1.0, 3.66, 3.86, -11.76)
if VARIANT == 3:
    RS, RF, RB, ZT = 2.9, 3.6, 3.2, 3.05; h = eaves(RS, RF, RB, ZT, .38, [0, .5, 1], True); xr, y0, y1 = XE-RS, -YE+RF, OB-RB
    for s in (-1, 1): box(B, *sorted((s*IX, s*7.60)), -OB, OB, 0, .16, "FBULR", MID)      # plate the roof stands on
    box(B, -IX, IX, -OB, -IY, 0, .16, "FBU", MID); box(B, -IX, IX, IY, OB, 0, .16, "FBU", MID)
    C.add([(-7.5, -11.4, .02), (7.5, -11.4, .02), (7.5, 11.4, .02), (-7.5, 11.4, .02)], [S("light_planks", x, b) for x, b in ((-7.5, .3), (7.5, .3), (7.5, .98), (-7.5, .98))], -Z)      # ceiling under the roof
    ym = (y0+y1)/2; r0, r1 = V(0, y0+4, ZT+.33), V(0, y1-4, ZT+.33); c = [V(x, y, ZT-.02) for x, y in ((-xr, y0), (xr, y0), (xr, y1), (-xr, y1))]      # low hip on top, hidden from the street by the ridges
    k = 4/14/.4
    for q, ax in (((c[0], c[1], r0), 0), ((c[2], c[3], r1), 0), ((c[1], c[2], r1, r0), 1), ((c[3], c[0], r0, r1), 1)): T.add(q, [S("roof", p[ax]*k, (.05 if p.z < ZT+.1 else .95)) for p in q], Z)
    for a, b in ((c[0], c[1]), (c[2], c[3])): u = (b-a).normalized(); bar([a-u*.1, b+u*.1], .24, .46)
    for a, b in ((c[1], c[2]), (c[3], c[0])): bar([a, b], .20, .36)
    for p, sx in ((c[0], -1), (c[1], 1), (c[2], 1), (c[3], -1)): horn(p+Z*.36, X*sx, 1.0)
    z0, z1 = 3.44, 4.68; G.beam((0, y0-.02, z0), (0, y0-.02, z1), (6.0, .16), strip="flat_black", up=Y)      # blank sign in a wooden frame, on the front ridge
    for z in (z0-.05, z1+.05): box(B, -3.12, 3.12, y0-.15, y0+.11, z-.06, z+.06, "FBLRTU", 0)
    for s in (-1, 1): box(B, *sorted((s*3.0, s*3.12)), y0-.15, y0+.11, z0, z1, "FBLR", 0); box(B, *sorted((s*2.2, s*2.36)), y0+.05, y0+.17, 2.9, z1, "BLR", 1)
    B.wire(V(2.28, y0+.1, 2.95), V(2.28, -IY, .07))                    # joins the sign's frame to the plate, inside the roof
    for s in (-1, 1):                                                  # two small lamps that light the sign
        p = V(s*1.6, y0-.62, 3.40); B.beam((s*1.6, y0-.1, 3.36), (s*1.6, y0-.74, 3.36), (.05, .05), strip="flat_black"); W.beam(p-X*.22, p+X*.22, (.12, .08), strip="flat_black"); W.wire(p, V(s*1.6, y0-.62, 3.36), V(s*1.6, y0, 3.36), V(0, y0, 3.36))
def weld(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(o.data); bm.free(); return o
for name, F in (("Body", B), ("Trim", T), ("Sign", G), ("Lamps", W), ("Cover", C)): part(name, [weld(F.obj(name))])
