# Dock_Warehouse: old red brick dock warehouse, Minato Docks. Walls 36.00 (X) x 21.00 (Y), eaves 8.40, ridge 14.0 along X, front -Y, centred.
# Body (box collider, own sheet): brick walls and gables, stone base, piers, stone band, sliding doors, rails, arches, sills, bars, roof, gutters,
# drainpipes, lamp ironwork. Windows (neon): arched and round window glow and lamp glass, joined by triangles hidden inside the building.
# Brick is banded every 2.10 m (one strip height), so it is never stretched. walls(), roof(), doors() stay separate for the drive-through version.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from lib import *
from math import floor, ceil, sqrt
import bmesh

XW, YW, HW, RZ = 18.0, 10.5, 8.40, 13.9                               # half walls, eaves, ridge (roof surface)
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
DOORS = (-10.64, 0, 10.64); DW, DH = 3.08, 5.04                        # door centres, half width, height
BR = 2.10                                                              # brick strip height in metres

# ---- own sheet, 1024 px: strips from the top (name, px high, metres across, metres up), then flat colour cells
STR = [("brick", 384, 5.6, 2.1), ("stone", 128, 8.8, 1.1), ("smooth", 64, 8.0, .5), ("roof", 128, 8.0, 2.0), ("planks", 128, 8.0, 5.04)]
FLATS = {"black": (.03, .03, .03), "dark": (.13, .13, .14), "pale": (.74, .72, .66), "grey": (.35, .36, .37)}
REG, _t = {}, 0; assert not set(FLATS) & {n for n, *_ in STR}, "a flat colour may not share a strip's name"
for n, h, m, _ in STR: REG[n] = (1-(_t+h)/1024, 1-_t/1024, m); _t += h
CELL0 = 1-(_t+32)/1024                                                 # flat cells: 32 px row under the strips

def suv(name, a, b, px=.75):
    """strip: a = metres sideways (repeats), b = 0..1 up the strip. Flat colour: its cell centre"""
    if name in FLATS: i = list(FLATS).index(name); return ((i+.5)*32/1024, CELL0+16/1024)
    v0, v1, m = REG[name]; e = px/1024; return (a/m, v0+e+b*(v1-v0-2*e))
flat = lambda c: (lambda s, t: suv(c, 0, 0))

def make_sheet():
    rng = np.random.default_rng(7); C = np.full((1024, 1024, 3), .5); H = np.zeros((1024, 1024)); T = 0
    for n, h, m, up in STR:
        yy, xx = np.mgrid[0:h, 0:1024]; Xm, Ym = (xx+.5)/1024*m, (yy+.5)/h*up; pn = rng.random((h, 1024))
        def blocks(bw, bh, j):                                         # running bond: block ids, bevelled height 0..1
            row = np.floor(Ym/bh).astype(int); fy = Ym-row*bh; xo = Xm+(row % 2)*bw/2; col = np.floor(xo/bw).astype(int); fx = xo-col*bw
            return row, col % int(round(m/bw)), np.clip(np.minimum(np.minimum(fy-j, bh-fy), np.minimum(fx-j, bw-fx))/.006, 0, 1)
        if n == "brick":
            row, col, hb = blocks(5.6/24, .075, .011); t = rng.random((28, 24, 4))[row, col]
            base = np.where(t[..., :1] < .12, (.24, .12, .09), np.where(t[..., 1:2] < .5, (.56, .23, .15), (.47, .27, .18)))
            c = base*(.8+.35*t[..., 2:3])*(.92+.1*pn[..., None]); c = np.where(hb[..., None] > 0, c, (.7, .67, .6)); hh = hb*(.85+.15*pn)
        elif n == "stone":
            row, col, hb = blocks(1.1, .55, .03); t = rng.random((2, 8, 1))[row, col]
            c = np.array((.74, .72, .66))*(.82+.25*t)*(.92+.1*pn[..., None])*(.75+.25*hb[..., None]); c = np.where(hb[..., None] > 0, c, (.36, .35, .32)); hh = hb*(.9+.1*pn)
        elif n == "smooth":
            hb = np.clip(np.minimum(Xm % 1.0, 1.0-Xm % 1.0)/.01, 0, 1); c = np.array((.78, .76, .7))*(.95+.06*pn[..., None])*(.85+.15*hb[..., None]); hh = hb
        elif n == "roof":
            fx = Xm % .5; hh = np.clip(1-np.abs(fx-.025)/.025, 0, 1); dl = (fx > .05) & (fx < .075); pv = rng.random(16)[np.floor(Xm/.5).astype(int) % 16]
            c = np.array((.29, .3, .31))*(.9+.15*pv[..., None])*(.97+.04*pn[..., None])*(1+.7*hh[..., None])*np.where(dl, .45, 1)[..., None]; hh = hh+.01*pn
        else:                                                          # planks: vertical, 0.16 m, dark gaps, grain along v
            fx = Xm % .16; hb = np.clip(np.minimum(fx-.01, .16-fx)/.006, 0, 1); pv = rng.random(50)[np.floor(Xm/.16).astype(int) % 50]
            gr = rng.random(1024)[None, :]; c = np.array((.11, .26, .17))*(.85+.25*pv[..., None])*(.9+.15*gr[..., None]); c = c*(.3+.7*hb[..., None]); hh = hb*(.9+.1*gr)
        C[1024-T-h:1024-T] = c; H[1024-T-h:1024-T] = hh; T += h
    for i, col in enumerate(FLATS.values()): C[1024-T-32:1024-T, i*32:(i+1)*32] = col
    maps("Dock_Warehouse_Sheet.png", C, H, P["materials"]["sheet"])
make_sheet()

class Faces:
    """faces with their own uvs; each face is turned to point along `normal`"""
    def __init__(s): s.v, s.f, s.uv = [], [], []
    def add(s, pts, uvs, normal):
        pts = [Vector(p) for p in pts]; uvs = list(uvs); n = (pts[1]-pts[0]).cross(pts[-1]-pts[0])
        if n.dot(Vector(normal)) < 0: pts, uvs = pts[::-1], uvs[::-1]
        i = len(s.v); s.v += pts; s.f.append(list(range(i, i+len(pts)))); s.uv += uvs
    def quad(s, O, ex, ey, s0, s1, t0, t1, uv):
        st = [(s0, t0), (s1, t0), (s1, t1), (s0, t1)]; s.add([O+ex*a+ey*b for a, b in st], [uv(a, b) for a, b in st], ex.cross(ey))
    def box(s, x0, x1, y0, y1, z0, z1, uv, sides="xXyYzZ"):
        P_ = lambda x, y, z: Vector((x, y, z))
        if "y" in sides: s.quad(P_(x0, y0, z0), X, Z, 0, x1-x0, 0, z1-z0, uv)
        if "Y" in sides: s.quad(P_(x1, y1, z0), -X, Z, 0, x1-x0, 0, z1-z0, uv)
        if "x" in sides: s.quad(P_(x0, y1, z0), -Y, Z, 0, y1-y0, 0, z1-z0, uv)
        if "X" in sides: s.quad(P_(x1, y0, z0), Y, Z, 0, y1-y0, 0, z1-z0, uv)
        if "Z" in sides: s.quad(P_(x0, y0, z1), X, Y, 0, x1-x0, 0, y1-y0, uv)
        if "z" in sides: s.quad(P_(x0, y1, z0), X, -Y, 0, x1-x0, 0, y1-y0, uv)
    def obj(s, name):
        o = mesh(name, s.v, s.f); assert len(o.data.loops) == len(s.uv), "validate dropped a face: uvs would shift"
        o.data.uv_layers[0].data.foreach_set("uv", [c for p in s.uv for c in p]); return o

B, W = Faces(), Faces()
HUB = Vector((0, 0, 5))
L = lambda O, ex, s, t, k=0: O+ex*s+Z*t+ex.cross(Z)*k                  # wall-local point: s along, t up, k out of the wall

def clip(poly, t, keep_above):
    out = []
    for p, q in zip(poly, poly[1:]+poly[:1]):
        ip, iq = (p[1] >= t) == keep_above, (q[1] >= t) == keep_above
        if ip: out.append(p)
        if ip != iq: f = (t-p[1])/(q[1]-p[1]); out.append((p[0]+f*(q[0]-p[0]), t))
    return out

def brick_poly(O, ex, poly):
    """convex polygon in wall coords (s, t), cut at every brick strip edge so the brick keeps its real size"""
    ts = [p[1] for p in poly]
    for k in range(floor(min(ts)/BR+1e-6), ceil(max(ts)/BR-1e-6)):
        q = clip(clip(poly, k*BR, True), (k+1)*BR, False); q = [p for i, p in enumerate(q) if hypot_(p, q[i-1]) > 1e-6]   # clip repeats a point lying on a cut
        if len(q) >= 3: B.add([L(O, ex, s, t) for s, t in q], [suv("brick", s, (t-k*BR)/BR) for s, t in q], ex.cross(Z))

def wall(O, ex, Lw, tb, tt, holes=()):
    """brick wall face from tb to tt with rectangular recessed holes (s0, s1, t0, t1, depth); hole reveals in flat stone"""
    sc = sorted({0, Lw} | {h[i] for h in holes for i in (0, 1)})
    for s0, s1 in zip(sc, sc[1:]):
        z = tb
        for a, b in sorted((max(h[2], tb), min(h[3], tt)) for h in holes if h[0] < (s0+s1)/2 < h[1])+[(tt, tt)]:
            if a > z: brick_poly(O, ex, [(s0, z), (s1, z), (s1, a), (s0, a)])
            z = max(z, b)
    u = [suv("pale", 0, 0)]*4
    for s0, s1, t0, t1, d in holes:
        P_ = lambda a, b, k=0: L(O, ex, a, b, -d*k)
        B.add([P_(s0, t1), P_(s1, t1), P_(s1, t1, 1), P_(s0, t1, 1)], u, -Z); B.add([P_(s0, t0), P_(s1, t0), P_(s1, t0, 1), P_(s0, t0, 1)], u, Z)
        B.add([P_(s0, t0), P_(s0, t1), P_(s0, t1, 1), P_(s0, t0, 1)], u, ex); B.add([P_(s1, t0), P_(s1, t1), P_(s1, t1, 1), P_(s1, t0, 1)], u, -ex)

def brick_box(x0, x1, y0, y1, tb, tt, sides):
    """a pier: brick faces cut like the walls, plus a stone underside"""
    for c, O, ex, l in (("y", (x0, y0, 0), X, x1-x0), ("Y", (x1, y1, 0), -X, x1-x0), ("x", (x0, y1, 0), -Y, y1-y0), ("X", (x1, y0, 0), Y, y1-y0)):
        if c in sides: wall(Vector(O), ex, l, tb, tt)
    B.box(x0, x1, y0, y1, tb, tt, flat("pale"), "z")

def lbox(F, O, ex, s0, s1, t0, t1, k0, k1, uv, sides="fTBLR"):
    """box on a wall: front f, top T, bottom B, left L, right R; one uv for all"""
    n, u = ex.cross(Z), [uv]*4; P_ = lambda a, b, k: L(O, ex, a, b, k)
    if "f" in sides: F.add([P_(s0, t0, k1), P_(s1, t0, k1), P_(s1, t1, k1), P_(s0, t1, k1)], u, n)
    if "T" in sides: F.add([P_(s0, t1, k0), P_(s1, t1, k0), P_(s1, t1, k1), P_(s0, t1, k1)], u, Z)
    if "B" in sides: F.add([P_(s0, t0, k0), P_(s1, t0, k0), P_(s1, t0, k1), P_(s0, t0, k1)], u, -Z)
    if "L" in sides: F.add([P_(s0, t0, k0), P_(s0, t1, k0), P_(s0, t1, k1), P_(s0, t0, k1)], u, -ex)
    if "R" in sides: F.add([P_(s1, t0, k0), P_(s1, t1, k0), P_(s1, t1, k1), P_(s1, t0, k1)], u, ex)

def ring(O, ex, inner, outer, c, k, uvname, vh):
    """flat ring k proud between two point lists (wall coords), with its outer and inner rims; c = centre for rim normals"""
    n = ex.cross(Z); acc = 0
    for i in range(len(inner)-1):
        a, b, A, Bq = inner[i], inner[i+1], outer[i], outer[i+1]; ln = hypot_(A, Bq)
        uv = [suv(uvname, acc, 0), suv(uvname, acc+ln, 0), suv(uvname, acc+ln, vh), suv(uvname, acc, vh)]; acc += ln
        B.add([L(O, ex, *a, k), L(O, ex, *b, k), L(O, ex, *Bq, k), L(O, ex, *A, k)], [uv[0], uv[1], uv[2], uv[3]], n)
        for p, q, sg in ((A, Bq, 1), (a, b, -1)):
            m = ((p[0]+q[0])/2-c[0], (p[1]+q[1])/2-c[1]); out = ex*m[0]+Z*m[1]
            B.add([L(O, ex, *p, 0), L(O, ex, *q, 0), L(O, ex, *q, k), L(O, ex, *p, k)], [suv(uvname, 0, 0)]*4, out*sg)
hypot_ = lambda p, q: sqrt((p[0]-q[0])**2+(p[1]-q[1])**2)

def glow(O, ex, pts):
    """glow panel 1 cm in front of the wall, joined to the hub by a triangle through the wall"""
    n = ex.cross(Z); W.add([L(O, ex, s, t, .01) for s, t in pts], [(0, 0)]*len(pts), n)
    W.add([L(O, ex, *pts[0], .01), L(O, ex, *pts[1], .01), HUB], [(0, 0)]*3, Z)

def arch_window(O, ex, sc, t0, w, h, bars=5):
    rx = w/2; ry = min(.6*h, rx); ts = t0+h-ry; N = 9
    arc = lambda ex_: [(sc+(rx+ex_)*cos(pi*i/N), ts+(ry+ex_)*sin(pi*i/N)) for i in range(N+1)]
    glow(O, ex, [(sc-rx, t0), (sc+rx, t0)]+arc(0))
    ring(O, ex, arc(0), arc(.3), (sc, ts), .05, "brick", .3/BR)
    for i in range(1, bars+1):                                         # bars 3 cm wide, 2.5 cm deep, 1 cm off the glow
        s = sc-rx+w*i/(bars+1); top = ts+ry*sqrt(max(0, 1-((s-sc)/rx)**2))
        lbox(B, O, ex, s-.015, s+.015, t0, top, .01, .035, suv("black", 0, 0), "fLR")
    lbox(B, O, ex, sc-rx, sc+rx, ts-.015, ts+.015, .01, .035, suv("black", 0, 0), "fTB")
    lbox(B, O, ex, sc-rx-.15, sc+rx+.15, t0-.12, t0, 0, .1, suv("smooth", 1.5, .5), "fTBLR")   # stone sill

def round_window(O, ex, sc, tc, r):
    pts = [(sc+r*cos(2*pi*i/12-pi/2-pi/12), tc+r*sin(2*pi*i/12-pi/2-pi/12)) for i in range(12)]
    glow(O, ex, pts)
    rr = lambda R: [(sc+R*cos(2*pi*i/12), tc+R*sin(2*pi*i/12)) for i in range(13)]
    ring(O, ex, rr(r), rr(r+.25), (sc, tc), .05, "smooth", .5)
    lbox(B, O, ex, sc-.02, sc+.02, tc-r, tc+r, .01, .035, suv("black", 0, 0), "fLR")
    lbox(B, O, ex, sc-r, sc+r, tc-.02, tc+.02, .01, .035, suv("black", 0, 0), "fTB")

FRONT, BACK = (Vector((-XW, -YW, 0)), X), (Vector((XW, YW, 0)), -X)
RIGHT, LEFT = (Vector((XW, -YW, 0)), Y), (Vector((-XW, YW, 0)), -Y)
roof_z = lambda y: RZ-(RZ-8.55)*abs(y)/YW                              # roof surface; 8.55 over the wall line

def walls():
    """brick walls from the base top to the stone band, gables, base, piers, band, stone trim on the slopes"""
    wall(*FRONT, 2*XW, 1.1, 7.9, [(xc+XW-DW, xc+XW+DW, .02, DH, .12) for xc in DOORS])
    for O, ex in (BACK, RIGHT, LEFT): wall(O, ex, 2*XW if ex.x else 2*YW, 1.1, 7.9)
    for O, ex in (RIGHT, LEFT):
        brick_poly(O, ex, [(0, 8.4), (2*YW, 8.4), (YW, RZ-.25)])
        for s0, s1 in ((0, YW), (2*YW, YW)):                           # stone trim under each slope, 0.05 proud
            u0, u1 = 8.3, RZ-.25; a, b = (s0, u0), (s1, u1); a2, b2 = (s0, u0-.35), (s1, u1-.35)
            B.add([L(O, ex, *a2, .05), L(O, ex, *b2, .05), L(O, ex, *b, .05), L(O, ex, *a, .05)], [suv("smooth", 0, 0), suv("smooth", 11.8, 0), suv("smooth", 11.8, .7), suv("smooth", 0, .7)], ex.cross(Z))
            B.add([L(O, ex, *a2, 0), L(O, ex, *b2, 0), L(O, ex, *b2, .05), L(O, ex, *a2, .05)], [suv("pale", 0, 0)]*4, -Z)
    st = lambda s, t: suv("stone", s, t/1.1); xb, yb = XW+.08, YW+.08    # stone base, 0.08 proud on all sides
    edges = [-xb]+[e for xc in DOORS for e in (xc-DW, xc+DW)]+[xb]
    for x0, x1 in zip(edges[::2], edges[1::2]): B.box(x0, x1, -yb, -YW, 0, 1.1, st, "yZ"+("" if x0 == -xb else "x")+("" if x1 == xb else "X"))
    B.box(-xb, xb, YW, yb, 0, 1.1, st, "YZ"); B.box(-xb, -XW, -YW, YW, 0, 1.1, st, "xZ"); B.box(XW, xb, -YW, YW, 0, 1.1, st, "XZ")
    for sx in (-1, 1):                                                 # corner piers 0.12 proud, wrapping both faces
        for sy in (-1, 1):
            x0, x1 = sorted((sx*(XW-1), sx*(XW+.12))); y0, y1 = sorted((sy*(YW-1), sy*(YW+.12))); brick_box(x0, x1, y0, y1, 1.1, 7.9, "xXyY")
    for x in (-5.32, 5.32): brick_box(x-.5, x+.5, -YW-.12, -YW, 1.1, 7.9, "yxX")
    sm = lambda s, t: suv("smooth", s, t/.5); B.box(-XW-.16, XW+.16, -YW-.16, YW+.16, 7.9, 8.4, sm, "xXyYz")   # stone band under the roof edge
    for xc in DOORS: arch_window(*FRONT, xc+XW, 5.95, 3.6, 1.5)
    for xc in DOORS: arch_window(*BACK, XW-xc, 4.8, 2.4, 1.8, 3)
    for O, ex in (RIGHT, LEFT): round_window(O, ex, YW, 11.3, 1.1)

def doors():
    """three sliding door pairs in 0.12 recesses: plank leaves, centre gap, handles; iron rail with 3 straps above; a lamp each side"""
    y = -YW+.12; bk = flat("black")
    for xc in DOORS:
        for x0, x1 in ((xc-DW, xc-.03), (xc+.03, xc+DW)):
            B.add([(x0, y, .02), (x1, y, .02), (x1, y, DH), (x0, y, DH)], [suv("planks", x, z/DH) for x, z in ((x0, .02), (x1, .02), (x1, DH), (x0, DH))], -Y)
            B.box(x0, x1, y-.04, y, DH-.1, DH, bk, "yZz")              # top rail of each leaf
        B.add([(xc-.03, y, .02), (xc+.03, y, .02), (xc+.03, y, DH), (xc-.03, y, DH)], [suv("black", 0, 0)]*4, -Y)
        for hx in (xc-.25, xc+.15): B.box(hx, hx+.1, y-.05, y, 1.0, 1.45, bk, "yxXzZ")
        B.box(xc-4.75, xc+4.75, -YW-.15, -YW, 5.3, 5.42, bk, "yxXzZ")   # sliding rail
        for sx in (-2.6, 0, 2.6): B.box(xc+sx-.04, xc+sx+.04, -YW-.13, -YW-.01, 4.85, 5.3, bk, "yxXz")
        for lx in (xc-DW-.5, xc+DW+.5):                                # wall lamp: arm, black caps, glow box, hidden join along the arm
            B.box(lx-.07, lx+.07, -YW-.28, -YW, 4.18, 4.24, bk, "yxXzZ")
            B.box(lx-.1, lx+.1, -YW-.48, -YW-.24, 4.19, 4.3, bk); B.box(lx-.1, lx+.1, -YW-.48, -YW-.24, 3.88, 3.95, bk)
            for px in (lx-.09, lx+.07): B.box(px, px+.02, -YW-.46, -YW-.44, 3.95, 4.19, bk, "yxX")
            W.box(lx-.06, lx+.06, -YW-.42, -YW-.3, 3.95, 4.2, flat("black"))
            a, b = Vector((lx-.06, -YW-.3, 4.2)), Vector((lx+.06, -YW-.3, 4.2)); c, d = Vector((lx+.06, -YW+.2, 4.2)), Vector((lx-.06, -YW+.2, 4.2))
            W.add([a, b, c, d], [(0, 0)]*4, Z); W.add([d, c, HUB], [(0, 0)]*3, Z)

def roof():
    """gable roof: seams down the slope in 2 m bands, 0.25 thick dark edge, ridge cap, gutters, corner drainpipes"""
    xe, ye, k = XW+.3, YW+.3, (RZ-8.55)/YW; ze = roof_z(ye); Ls = sqrt(ye**2+(RZ-ze)**2); dk = flat("dark"); n = ceil(Ls/2)
    pt = lambda sy, d: (sy*ye*d/Ls, RZ-(RZ-ze)*d/Ls)
    for sy in (-1, 1):
        for i in range(n):
            d0, d1 = 2*i, min(Ls, 2*i+2); (y0, z0), (y1, z1) = pt(sy, d0), pt(sy, d1)
            B.add([(-xe, y0, z0), (xe, y0, z0), (xe, y1, z1), (-xe, y1, z1)], [suv("roof", -xe, 0, 3), suv("roof", xe, 0, 3), suv("roof", xe, (d1-d0)/2, 3), suv("roof", -xe, (d1-d0)/2, 3)], (0, sy*k, 1))
        B.add([(-xe, sy*ye, ze-.25), (xe, sy*ye, ze-.25), (xe, sy*ye, ze), (-xe, sy*ye, ze)], [dk(0, 0)]*4, (0, sy, 0))          # fascia
        B.add([(-xe, sy*ye, ze-.25), (xe, sy*ye, ze-.25), (xe, sy*YW, roof_z(YW)-.25), (-xe, sy*YW, roof_z(YW)-.25)], [dk(0, 0)]*4, -Z)
        for sx in (-1, 1):
            B.add([(sx*xe, 0, RZ-.25), (sx*xe, sy*ye, ze-.25), (sx*xe, sy*ye, ze), (sx*xe, 0, RZ)], [dk(0, 0)]*4, (sx, 0, 0))     # verge
            B.add([(sx*XW, 0, RZ-.25), (sx*xe, 0, RZ-.25), (sx*xe, sy*ye, ze-.25), (sx*XW, sy*ye, ze-.25)], [dk(0, 0)]*4, -Z)
            B.add([(sx*xe, 0, RZ+.1), (sx*xe, sy*.35, roof_z(.35*YW/ye)+.02), (sx*xe, 0, RZ-.0)], [dk(0, 0)]*3, (sx, 0, 0))      # cap end
        B.add([(-xe, 0, RZ+.1), (xe, 0, RZ+.1), (xe, sy*.35, roof_z(.35*YW/ye)+.02), (-xe, sy*.35, roof_z(.35*YW/ye)+.02)], [dk(0, 0)]*4, (0, sy, 2))
        y0, y1 = sorted((sy*ye, sy*(YW+.48))); B.box(-xe, xe, y0, y1, ze-.45, ze-.25, flat("grey"))                               # gutter
    pipes = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = tube_along([(sx*16.6, sy*(YW+.39), ze-.3), (sx*16.6, sy*(YW+.2), ze-.8), (sx*16.6, sy*(YW+.2), .02)], .06, 6)
            p.data.uv_layers[0].data.foreach_set("uv", [c for l in p.data.loops for c in suv("black", 0, 0)]); pipes.append(p)
    return pipes

walls(); doors(); pipes = roof()
part("Body", [B.obj("Body")]+pipes); win = part("Windows", [W.obj("Windows")])
bm = bmesh.new(); bm.from_mesh(win.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(win.data); bm.free()
