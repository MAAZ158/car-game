# Shin_LatticeTower: open steel lattice tower, second Shinbaya landmark. Front -Y, pivot foot (middle between the 4 feet), all four sides the same.
# Foot_1..Foot_4 (hull): 4 round concrete feet at x, y +-15.40; NOTHING else below z 14.50 outside the legs (cars drive through, asserted below).
# Body (no collision, own 256 px sheet): decks, lift shaft, plate, lower mast, dark bars in front of the deck windows.
# Neon_A leg corner beams, leg and truss bars; Neon_B upper tower corner beams and bars, upper mast; Neon_C lines and rings, Windows deck bands, Beacon mast tip + 4 deck lights.
# Bars end at joints on the corner beam axes with a quarter end cap to the joint point, so after welding each light part is one piece;
# hidden thin triangles inside steel or decks (hubs H1, H2, mast axis, a top-tower corner beam) join the rest.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from lib import *
import bmesh

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
FM, FR_, FH = 15.40, 2.80, 1.50                                        # feet middles, radius, height
H1, H2 = Vector((0, 0, 41.0)), Vector((0, 0, 77.5))                    # hubs inside the big and the small deck
PC = Vector((0, 0, 97.2))                                              # inside the plate under the mast

# ---- own sheet, 256 px: strips from the top (name, px high, metres across), then flat colour cells
N = 256
STR = [("steel", 64, 4.0), ("dsteel", 48, 4.0), ("concrete", 48, 4.0), ("roof", 32, 4.0), ("stripes", 32, 2.0)]
FLATS = {"glass": (.05, .07, .10), "dark": (.06, .06, .07), "lgrey": (.62, .63, .65), "yellow": (.85, .63, .08), "black": (.03, .03, .03)}
assert not set(FLATS) & {n for n, *_ in STR}, "a flat colour may not share a strip's name"
REG, _t = {}, 0
for n, h, m in STR: REG[n] = (1-(_t+h)/N, 1-_t/N, m); _t += h
CELL0 = 1-(_t+32)/N

def suv(name, a, b, px=1.5):
    """strip: a = metres sideways (repeats), b = 0..1 up the strip. Flat colour: its cell centre"""
    if name in FLATS: i = list(FLATS).index(name); return ((i+.5)*32/N, CELL0+16/N)
    v0, v1, m = REG[name]; e = px/N; return (a/m, v0+e+b*(v1-v0-2*e))

def make_sheet():
    rng = np.random.default_rng(7); C = np.full((N, N, 3), .5); H = np.zeros((N, N)); T = 0
    for n, h, m in STR:
        yy, xx = np.mgrid[0:h, 0:N]; Xm, Ym = (xx+.5)/N*m, (yy+.5)/h; pn = rng.random((h, N))
        if n in ("steel", "dsteel"):                                   # painted steel: joints every metre, bolt rows
            seam = np.minimum(Xm % 1.0, 1.0-Xm % 1.0) < .015; bolt = ((np.abs(Ym-.15) < .04) | (np.abs(Ym-.85) < .04)) & (Xm % .25 < .04)
            c = np.array((.58, .60, .63) if n == "steel" else (.20, .21, .23))*(.93+.1*pn[..., None]); c[seam] *= .75; c[bolt] *= 1.12; hh = np.where(seam, .3, .6)+.25*bolt
        elif n == "concrete": c = np.array((.55, .54, .51))*(.85+.25*pn[..., None]); hh = .5+.3*pn
        elif n == "roof":
            j = (np.minimum(Xm % 1.0, 1.0-Xm % 1.0) < .012) | (np.abs(Ym-.5) < .025); c = np.array((.16, .16, .17))*(.9+.15*pn[..., None]); c[j] *= .6; hh = np.where(j, .2, .6)
        else: hh = np.zeros((h, N)); c = np.where(((((Xm+Ym*.25)/.25) % 2) < 1)[..., None], FLATS["yellow"], FLATS["black"])
        C[N-T-h:N-T] = c; H[N-T-h:N-T] = hh; T += h
    for i, col in enumerate(FLATS.values()): C[N-T-32:N-T, i*32:(i+1)*32] = col
    maps("Shin_LatticeTower_Sheet.png", C, H, P["materials"]["sheet"])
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
    def obj(s, name):
        o = mesh(name, s.v, s.f); assert len(o.data.loops) == len(s.uv), "validate dropped a face: uvs would shift"
        o.data.uv_layers[0].data.foreach_set("uv", [c for p in s.uv for c in p]); return o

FT, B, WI, BC, NA, NB, NC = [Faces() for _ in range(4)], *(Faces() for _ in range(6))      # feet, Body, Windows, Beacon, Neon_A, Neon_B, Neon_C
O0 = [(0, 0)]

def box(F, x0, x1, y0, y1, z0, z1, reg="dsteel", sides="xXyYzZ", vh=2.0):
    """axis box; each face takes the strip along its longer side, v = shorter side / vh"""
    P_ = lambda x, y, z: Vector((x, y, z))
    for c, O, ex, ey, ls, lt in (("y", P_(x0, y0, z0), X, Z, x1-x0, z1-z0), ("Y", P_(x1, y1, z0), -X, Z, x1-x0, z1-z0),
                                 ("x", P_(x0, y1, z0), -Y, Z, y1-y0, z1-z0), ("X", P_(x1, y0, z0), Y, Z, y1-y0, z1-z0),
                                 ("Z", P_(x0, y0, z1), X, Y, x1-x0, y1-y0), ("z", P_(x0, y1, z0), X, -Y, x1-x0, y1-y0)):
        if c in sides: F.quad(O, ex, ey, 0, ls, 0, lt, (lambda s, t: suv(reg, s, min(1, t/vh))) if ls >= lt else (lambda s, t: suv(reg, t, min(1, s/vh))))

def link(F, a, b):
    """hidden thin triangle from a to b (both kept as exact points, so welding joins what meets there)"""
    a, b = Vector(a), Vector(b); d = b-a; o = d.cross(Z) if d.cross(Z).length > 1e-6*d.length else Vector(X)
    o = o.normalized()*.006; F.add([a, a+o, b], O0*3, o.cross(d))

def bar(F, p0, p1, up, w=.24):
    """4-sided light bar, open ends; a quarter end cap to each end point, which sits on a corner beam axis (the joint)"""
    p0, p1 = Vector(p0), Vector(p1); d = (p1-p0).normalized(); u = d.cross(Vector(up)).normalized()*w/2; v = d.cross(u).normalized()*w/2
    r0 = [p0+u+v, p0-u+v, p0-u-v, p0+u-v]; r1 = [p+(p1-p0) for p in r0]
    for i in range(4):
        j = (i+1) % 4; F.add([r0[i], r0[j], r1[j], r1[i]], O0*4, r0[i]+r0[j]-2*p0)
    F.add([r0[0], r0[1], p0], O0*3, -d); F.add([r1[0], r1[1], p1], O0*3, d)

def post(F, a, b, h, join):
    """glowing corner beam: square section (2h, level), open ends; a hidden triangle inside it to the top joint `join` welds it to its bars"""
    a, b = Vector(a), Vector(b); off = [Vector((h, h, 0)), Vector((-h, h, 0)), Vector((-h, -h, 0)), Vector((h, -h, 0))]
    for i in range(4):
        j = (i+1) % 4; F.add([a+off[i], a+off[j], b+off[j], b+off[i]], O0*4, off[i]+off[j])
    F.add([b+off[0], b+off[1], join], O0*3, -Z)

PR = lambda r, z, a, cx=0, cy=0: Vector((cx+r*cos(a), cy+r*sin(a), z))
def rev(F, prof, n, cx=0, cy=0):
    """turned shape: profile [(r, z, strip or None)] from bottom up; the strip names the segment ending at that point; fans where r = 0"""
    for (r0, z0, _), (r1, z1, nm) in zip(prof, prof[1:]):
        rm = (r0+r1)/2
        for k in range(n):
            a, b = 2*pi*k/n, 2*pi*(k+1)/n; am = (a+b)/2
            q = [PR(r0, z0, a, cx, cy), PR(r0, z0, b, cx, cy), PR(r1, z1, b, cx, cy), PR(r1, z1, a, cx, cy)]
            uv = [suv(nm, rm*a, 0), suv(nm, rm*b, 0), suv(nm, rm*b, 1), suv(nm, rm*a, 1)] if nm else O0*4
            if r0 < 1e-6: q, uv = q[1:], uv[1:]
            elif r1 < 1e-6: q, uv = q[:3], uv[:3]
            F.add(q, uv, ((z1-z0)*cos(am), (z1-z0)*sin(am), -(r1-r0)))

def lattice(F, corner, zs, cross=False):
    """4 faces; each panel: a zigzag diagonal (or an X) and a level bar at its top; all bar ends on corner axes"""
    for f in range(4):
        a, b = f, (f+1) % 4
        for i in range(len(zs)-1):
            z0, z1 = zs[i], zs[i+1]; mid = sum((corner(k, z0) for k in range(4)), Vector())/4
            up = (corner(a, z0)+corner(b, z0))/2-mid; up.z = 0
            if cross: bar(F, corner(a, z0), corner(b, z1), up); bar(F, corner(b, z0), corner(a, z1), up)
            else: s, e = (a, b) if i % 2 == 0 else (b, a); bar(F, corner(s, z0), corner(e, z1), up)
            bar(F, corner(a, z1), corner(b, z1), up)
CS = [(-1, -1), (1, -1), (1, 1), (-1, 1)]                              # corners round a leg or tower; index 2 = (+, +)

# ---- feet: 12-sided concrete blocks with stripes round the side, each its own part (hull collision), nothing between them
for F, (sx, sy) in zip(FT, CS): rev(F, [(0, 0, None), (FR_, 0, "concrete"), (FR_, FH, "stripes"), (0, FH, "concrete")], 12, sx*FM, sy*FM)

# ---- legs: middles +-15.40 at the foot top (z 1.5) to +-4.60 at z 38.5; 3.4 m square to 2.2 m; 5 panels a face (joint at 14.75 for the truss)
m_ = lambda z: FM+(4.6-FM)*(z-FH)/(38.5-FH); hw_ = lambda z: 1.7+(1.1-1.7)*(z-FH)/(38.5-FH)
legC = lambda sx, sy, k, z: Vector((sx*m_(z)+CS[k][0]*hw_(z), sy*m_(z)+CS[k][1]*hw_(z), z))
LZ = [FH, 8.1, 14.75, 22.6, 30.4, 38.2]
for sx, sy in CS:
    for k in range(4): post(NA, legC(sx, sy, k, FH), legC(sx, sy, k, 38.5), .225, legC(sx, sy, k, 38.2))
    lattice(NA, lambda k, z, sx=sx, sy=sy: legC(sx, sy, k, z), LZ)
    n, t = Vector((sx, sy, 0)).normalized(), Vector((-sy, sx, 0)).normalized()           # Neon_C line on the outer corner beam
    a, b = legC(sx, sy, CS.index((sx, sy)), FH), legC(sx, sy, CS.index((sx, sy)), 38.5)
    for (o0, s0), (o1, s1), nr in (((.36, -.15), (.36, .15), n), ((.15, -.15), (.36, -.15), -t), ((.36, .15), (.15, .15), t)):
        NC.add([a+n*o0+t*s0, a+n*o1+t*s1, b+n*o1+t*s1, b+n*o0+t*s0], O0*4, nr)
    NC.add([b+n*.36-t*.15, b+n*.36+t*.15, H1], O0*3, Z)                   # inside the big deck

# ---- level truss between neighbouring legs, z 14.6-17.2: two long beams and a zigzag of 6, in the plane of the outer faces
for q in range(4):
    R = Matrix.Rotation(q*pi/2, 3, 'Z'); up = R@-Y
    A0 = lambda z: R@legC(-1, -1, 1, z); B0 = lambda z: R@legC(1, -1, 0, z)
    pt = lambda z, f: A0(z)+(B0(z)-A0(z))*f
    lo, hi = [0, 2/6, 4/6, 1], [0, 1/6, 3/6, 5/6, 1]
    for f0, f1 in zip(lo, lo[1:]): bar(NA, pt(14.75, f0), pt(14.75, f1), up)
    for f0, f1 in zip(hi, hi[1:]): bar(NA, pt(17.05, f0), pt(17.05, f1), up)
    for i in range(6): z0, z1 = (14.75, 17.05) if i % 2 == 0 else (17.05, 14.75); bar(NA, pt(z0, i/6), pt(z1, (i+1)/6), up)

# ---- decks: underside sloping out, dark edges, warm window band with thin dark bars, Neon_C ring above and below it, low roof, smaller ring on top
def deck(n, z0, r0, R, zu, zb0, zb1, zt, rr, zr, zc, hub):
    rev(B, [(0, z0, None), (r0, z0, "dsteel"), (R, zu, "dsteel"), (R, zb0, "dsteel")], n)
    rev(B, [(R, zb1, None), (R, zt, "dsteel"), (rr, zr, "roof"), (rr, zc, "steel"), (0, zc, "roof")], n)
    rev(WI, [(R, zb0, None), (R, zb1, None)], n); WI.add([PR(R, zb0, 0), PR(R, zb0, 2*pi/n), hub], O0*3, Z)
    for z in (zb0, zb1-.3):
        rev(NC, [(R, z, None), (R+.25, z, None), (R+.25, z+.3, None), (R, z+.3, None)], n); NC.add([PR(R, z, 0), PR(R, z, 2*pi/n), hub], O0*3, Z)
    for k in range(n):                                                 # thin dark bars in front of the band, at the corners
        a = 2*pi*k/n; er, et = Vector((cos(a), sin(a), 0)), Vector((-sin(a), cos(a), 0)); c = er*R
        for (o0, s0), (o1, s1), nr in (((.06, -.04), (.06, .04), er), ((0, -.04), (.06, -.04), -et), ((.06, .04), (0, .04), et)):
            B.add([c+er*o0+et*s0+Z*(zb0-.05), c+er*o1+et*s1+Z*(zb0-.05), c+er*o1+et*s1+Z*(zb1+.05), c+er*o0+et*s0+Z*(zb1+.05)], [suv("dark", 0, 0)]*4, nr)
deck(24, 38.5, 8.8, 11.2, 41.0, 41.8, 44.8, 45.6, 8.0, 46.6, 48.0, H1)
deck(16, 74.5, 4.0, 6.0, 76.0, 76.6, 78.9, 79.6, 3.2, 80.2, 81.0, H2)
link(WI, H1, H2); link(NC, H1, H2)                                     # up the lift shaft

# ---- middle tower z 48.0-74.5: half width 5.0 to 2.6, 5 panels with X bars and level bars; lift shaft 1.4 wide with a Neon_C line on each side
hm = lambda z: 5.0+(2.6-5.0)*(z-48.0)/26.5; midC = lambda k, z: Vector((CS[k][0]*hm(z), CS[k][1]*hm(z), z))
for k in range(4): post(NB, midC(k, 48.0), midC(k, 74.5), .2, midC(k, 74.2))
MZ = list(np.linspace(48.0, 74.2, 6)); lattice(NB, midC, MZ, cross=True)
for q in range(4):
    R = Matrix.Rotation(q*pi/2, 3, 'Z'); n, t = R@-Y, R@X; a, b = Vector((0, 0, 48.0)), Vector((0, 0, 74.5))
    B.add([a+n*.7-t*.7, a+n*.7+t*.7, b+n*.7+t*.7, b+n*.7-t*.7], [suv("dsteel", 0, 0), suv("dsteel", 1.4, 0), suv("dsteel", 1.4, 1), suv("dsteel", 0, 1)], n)
    for (o0, s0), (o1, s1), nr in (((.74, -.15), (.74, .15), n), ((.6, -.15), (.74, -.15), -t), ((.74, .15), (.6, .15), t)):
        NC.add([a+n*o0+t*s0, a+n*o1+t*s1, b+n*o1+t*s1, b+n*o0+t*s0], O0*4, nr)
    NC.add([a+n*.74-t*.15, a+n*.74+t*.15, H1], O0*3, -Z); NC.add([b+n*.74-t*.15, b+n*.74+t*.15, H2], O0*3, Z)

# ---- top tower z 81.0-97.0: half width 2.0 to 0.7, 4 panels with one diagonal and one level bar; plate on top
ht = lambda z: 2.0+(.7-2.0)*(z-81.0)/16.0; topC = lambda k, z: Vector((CS[k][0]*ht(z), CS[k][1]*ht(z), z))
for k in range(4): post(NB, topC(k, 81.0), topC(k, 97.0), .18, topC(k, 96.7))
TZ = list(np.linspace(81.0, 96.7, 5)); lattice(NB, topC, TZ)
box(B, -.85, .85, -.85, .85, 97.0, 97.4)

# ---- mast z 97.4-114.8: round, thinner in 3 steps (upper two Neon_B), three Neon_C rings, Beacon tip
rev(B, [(.6, 97.4, None), (.6, 103.0, "steel"), (0, 103.0, "steel")], 8)
rev(NB, [(0, 103.0, None), (.4, 103.0, None), (.4, 108.5, None), (0, 108.5, None)], 8)
rev(NB, [(0, 108.5, None), (.2, 108.5, None), (.2, 114.0, None), (0, 114.0, None)], 8)
rev(BC, [(0, 114.0, None), (.15, 114.0, None), (.15, 114.8, None), (0, 114.8, None)], 6)
PM = []
for r, z in ((1.7, 98.0), (1.4, 99.6), (1.1, 101.2)):
    rev(NC, [(.5, z, None), (r, z, None), (r, z+.3, None), (.5, z+.3, None)], 12); PM.append(Vector((0, 0, z))); NC.add([PR(.5, z, 0), PR(.5, z, pi/6), PM[-1]], O0*3, -Z)

# ---- Beacon: 4 small lights on the small deck's roof edge
for k in range(4):
    a = pi/4+k*pi/2; c = PR(5.4, 0, a); box(BC, c.x-.2, c.x+.2, c.y-.2, c.y+.2, 79.65, 80.05, "dark", "xXyYZ")
    BC.add([Vector((c.x-.2, c.y-.2, 79.65)), Vector((c.x+.2, c.y-.2, 79.65)), H2], O0*3, -Z)

# ---- hidden joins: up the corner beam (+, +) of the top tower, through the plate and up the mast axis
JB, JT = topC(2, 81.0), topC(2, 97.0)
for F, path in ((NB, [midC(2, 74.2), midC(2, 74.5), H2, JB]), (NB, [topC(2, 96.7), JT, PC, Vector((0, 0, 103.0))]),
                (NC, [PM[2], PM[1], PM[0], PC, JT, JB, H2]), (BC, [Vector((0, 0, 114.0)), PC, JT, JB, H2])):
    for p, q in zip(path, path[1:]): link(F, p, q)

# ---- the owner's rules: nothing but the feet and the legs below z 14.50; inside 36.40 x 36.40 x 114.80
def near_leg(p):
    return min(max(abs(p.x-sx*m_(min(max(p.z, FH), 38.5))), abs(p.y-sy*m_(min(max(p.z, FH), 38.5))))-hw_(min(max(p.z, FH), 38.5)) for sx, sy in CS) < .5
low = [p for F in (B, WI, BC, NA, NB, NC) for p in F.v if p.z < 14.5]
assert all(near_leg(p) for p in low), "something between the legs below z 14.50"
v = np.array([p for F in (*FT, B, WI, BC, NA, NB, NC) for p in F.v])
assert v[:, 2].min() > -1e-4 and np.abs(v[:, :2]).max() <= 18.2+1e-4 and v[:, 2].max() <= 114.8+1e-4, "outside the size"

part("Body", [B.obj("Body")])
for i, F in enumerate(FT): part(f"Foot_{i+1}", [F.obj(f"Foot_{i+1}")])
for nm, F in (("Windows", WI), ("Beacon", BC), ("Neon_A", NA), ("Neon_B", NB), ("Neon_C", NC)):
    o = part(nm, [F.obj(nm)])
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(o.data); bm.free()
