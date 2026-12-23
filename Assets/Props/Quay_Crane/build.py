# Quay_Crane: red harbour container crane, Minato Docks. Front -Y = water side, X along the quay, pivot foot (centre of the 4 wheel sets).
# Legs at x +-3.64, y +-8.26 on wheel sets; NOTHING between or beside the legs below z 12.60 (cars drive through): lowest beam z 13.60.
# Body (precise collision, own 512 px sheet): legs, beams, braces, arm, railing, mast, stays, machine house, cabin, trolley, grab, cables, stair.
# Lamps (neon): cabin glass and 6 work lamps. Beacons (neon): arm tip, rear end, mast top. Each joined by thin triangles hidden inside steel.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from lib import *
import bmesh

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
LX, LY, LW = 3.64, 8.26, .7                                            # leg middles, half thickness
AZ0, AZ1, AY0, AY1 = 26.88, 28.68, -39.06, 16.66                       # arm underside, top, ends
BX0, BX1 = 1.12, 2.52                                                  # each arm beam spans |x| 1.12..2.52
LOW = 13.6                                                             # lowest beam between the legs

# ---- own sheet, 512 px: strips from the top (name, px high, metres across), then flat colour cells
STR = [("red", 192, 5.333), ("corr", 96, 4.0), ("stripes", 64, 2.0)]
FLATS = {"yellow": (.85, .63, .08), "black": (.03, .03, .03), "lgrey": (.7, .71, .72), "dgrey": (.2, .21, .22), "redf": (.52, .12, .08)}
assert not set(FLATS) & {n for n, *_ in STR}, "a flat colour may not share a strip's name"
REG, _t = {}, 0
for n, h, m in STR: REG[n] = (1-(_t+h)/512, 1-_t/512, m); _t += h
CELL0 = 1-(_t+32)/512

def suv(name, a, b, px=1.5):
    """strip: a = metres sideways (repeats), b = 0..1 up the strip. Flat colour: its cell centre"""
    if name in FLATS: i = list(FLATS).index(name); return ((i+.5)*32/512, CELL0+16/512)
    v0, v1, m = REG[name]; e = px/512; return (a/m, v0+e+b*(v1-v0-2*e))

def make_sheet():
    rng = np.random.default_rng(11); C = np.full((512, 512, 3), .5); H = np.zeros((512, 512)); T = 0
    for n, h, m in STR:
        yy, xx = np.mgrid[0:h, 0:512]; Xm, Ym = (xx+.5)/512*m, (yy+.5)/h; pn = rng.random((h, 512))
        if n == "red":                                                 # weathered red steel: soft blotches, faint panel lines, rust spots, scratches
            Ym = Ym*2.0; low = sum(np.sin(2*pi*k*Xm/m+rng.random()*6.3)*np.sin(2*pi*Ym*(k+1)/4+rng.random()*6.3) for k in (1, 2, 3))/3
            c = np.array((.75, .16, .10))*(.92+.12*low[..., None])*(.95+.07*pn[..., None]); hh = np.ones((h, 512))
            line = (np.minimum(Xm % 2.0, 2.0-Xm % 2.0) < .012) | (np.abs(Ym-1.0) < .01); c[line] *= .8; hh[line] = .6
            for _ in range(28):
                cx, cy, r = rng.random()*m, rng.random()*2, .02+.08*rng.random(); d = np.hypot(np.minimum(abs(Xm-cx), m-abs(Xm-cx)), Ym-cy)
                w = np.clip(1-d/r, 0, 1)[..., None]**.7; c = c*(1-w*.8)+np.array((.33, .16, .09))*w*.8
            for _ in range(40):
                cx, cy, L = rng.random()*m, rng.random()*2, .08+.3*rng.random(); s = (np.abs(Ym-cy) < .006) & (((Xm-cx) % m) < L); c[s] = c[s]*.6+np.array((.8, .5, .45))*.4
        elif n == "corr":                                              # dark grey corrugated metal, ribs every 0.1 m
            hh = .5+.5*np.sin(2*pi*Xm/.1); c = np.array((.21, .22, .23))*(.8+.35*hh[..., None])*(.95+.07*pn[..., None])
        else:                                                          # yellow-black diagonal stripes
            hh = np.zeros((h, 512)); c = np.where(((((Xm+Ym*.25)/.25) % 2) < 1)[..., None], FLATS["yellow"], FLATS["black"])
        C[512-T-h:512-T] = c; H[512-T-h:512-T] = hh; T += h
    for i, col in enumerate(FLATS.values()): C[512-T-32:512-T, i*32:(i+1)*32] = col
    maps("Quay_Crane_Sheet.png", C, H, P["materials"]["sheet"])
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

B, LM, BC = Faces(), Faces(), Faces()                                  # Body, Lamps, Beacons
tubes = []

def box(F, x0, x1, y0, y1, z0, z1, reg="red", sides="xXyYzZ", vh=2.0):
    """axis box; each face takes the strip along its longer side, v = shorter side / vh"""
    P_ = lambda x, y, z: Vector((x, y, z))
    for c, O, ex, ey, ls, lt in (("y", P_(x0, y0, z0), X, Z, x1-x0, z1-z0), ("Y", P_(x1, y1, z0), -X, Z, x1-x0, z1-z0),
                                 ("x", P_(x0, y1, z0), -Y, Z, y1-y0, z1-z0), ("X", P_(x1, y0, z0), Y, Z, y1-y0, z1-z0),
                                 ("Z", P_(x0, y0, z1), X, Y, x1-x0, y1-y0), ("z", P_(x0, y1, z0), X, -Y, x1-x0, y1-y0)):
        if c in sides: F.quad(O, ex, ey, 0, ls, 0, lt, (lambda s, t: suv(reg, s, min(1, t/vh))) if ls >= lt else (lambda s, t: suv(reg, t, min(1, s/vh))))

def tube(points, r, reg="red", sides=4):
    """square or round beam along points (ends hidden inside other steel); red: the strip along its length"""
    o = tube_along(points, r, sides); uv = np.zeros(2*len(o.data.loops)); o.data.uv_layers[0].data.foreach_get("uv", uv)
    o.data.uv_layers[0].data.foreach_set("uv", [c for a, b in uv.reshape(-1, 2) for c in suv(reg, b*2*pi*r, a*.9)]); tubes.append(o)

def legs():
    """4 legs on wheel sets, portal beams at the top, cross and side beams from z 13.60 up, a diagonal brace on each side"""
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx*LX, sy*LY
            box(B, x-LW, x+LW, y-LW, y+LW, 1.3, 25.0, sides="xXyY")
            box(B, x-LW, x+LW, y-1.4, y+1.4, .8, 1.4, "stripes", "xXyYzZ", .6)    # wheel bogie, yellow-black
            for wy in (y-.8, y+.8):                                    # 2 wheels, octagons with a flat face on the ground
                r, zc = .45, .45*cos(pi/8); ring = lambda xx: [Vector((xx, wy+r*cos(pi/8+k*pi/4-pi/2), zc+r*sin(pi/8+k*pi/4-pi/2))) for k in range(8)]
                a, b = ring(x-.6), ring(x+.6); u = [suv("black", 0, 0)]*4
                for k in range(8): B.add([a[k], a[(k+1) % 8], b[(k+1) % 8], b[k]], u, (a[k]+a[(k+1) % 8])/2-Vector((x-.6, wy, zc)))
                B.add(a, [u[0]]*8, -X); B.add(b, [u[0]]*8, X)
    for y in (-LY, LY):
        box(B, -LX-LW, LX+LW, y-LW, y+LW, 25.0, AZ0)                   # portal beam under the arm
        box(B, -LX+LW, LX-LW, y-.5, y+.5, LOW, LOW+1.0, sides="yYzZ")  # cross beam between the legs, above z 13.5
    for x in (-LX, LX):
        box(B, x-.5, x+.5, -LY+LW, LY-LW, LOW, LOW+1.0, sides="xXzZ"); box(B, x-.5, x+.5, -LY+LW, LY-LW, 24.0, 25.0, sides="xXz")
        tube([(x, LY-LW, LOW+.8), (x, -LY+LW, 24.2)], .35)              # diagonal brace, back low to front high

def arm():
    """two box beams, cross pieces between them, light grey railing with a post every 3 m"""
    for sx in (-1, 1): x0, x1 = sorted((sx*BX0, sx*BX1)); box(B, x0, x1, AY0, AY1, AZ0, AZ1)
    for y in list(range(-36, 16, 6))+[-17]:                            # the one at y -17 is full height: the cabin and lamp joins run inside it
        z0, z1 = (AZ0, AZ1) if y == -17 else (27.3, 27.9); box(B, -BX0, BX0, y-.2, y+.2, z0, z1, sides="yYzZ")
    for sx in (-1, 1):
        x = sx*2.46
        for z0 in (29.2, 29.72): box(B, x-.03, x+.03, AY0+.1, AY1-.1, z0, z0+.05, "lgrey", "xXzZ")
        for k in range(19): y = AY0+.15+k*3.0; box(B, x-.03, x+.03, y-.03, y+.03, AZ1, 29.77, "lgrey", "xXyY")

def mast():
    """A mast over the front legs, head box, 4 stays forward and 4 back; machine house at the back"""
    top = Vector((0, -LY, 38.9))
    for sx in (-1, 1): tube([(sx*1.82, -LY, 28.3), (0, -LY, 38.6)], .45)
    xz = lambda z: 1.82*(38.6-z)/10.3; tube([(-xz(33), -LY, 33), (xz(33), -LY, 33)], .3)
    box(B, -.6, .6, -LY-.6, -LY+.6, 38.3, 38.9)
    for sx in (-1, 1):
        for y in (-24, -37, 0, 8): tube([(0, -LY, 38.5), (sx*1.82, y, 28.5)], .12)
    box(B, -2.5, 2.5, 9.5, 13.0, AZ1, AZ1+2.8, "corr", "xXyY", 2.8); box(B, -2.5, 2.5, 9.5, 13.0, AZ1, AZ1+2.8, "dgrey", "Z")

def cabin():
    """dark grey cabin under the arm at y -17 with slanted front glass and side windows (Lamps)"""
    prof = [(-15.8, 26.4), (-15.8, 23.4), (-17.8, 23.4), (-17.8, 24.2), (-18.4, 26.4)]                  # (y, z), back top first
    g = [suv("dgrey", 0, 0)]
    for sx in (-1, 1): B.add([(sx*1.2, y, z) for y, z in prof], g*5, (sx, 0, 0))
    for (ya, za), (yb, zb), n in ((prof[0], prof[1], Y), (prof[1], prof[2], -Z), (prof[2], prof[3], -Y), (prof[4], prof[0], Z)):
        B.add([(-1.2, ya, za), (1.2, ya, za), (1.2, yb, zb), (-1.2, yb, zb)], g*4, n)
    gl = [(-1.2, -17.8, 24.2), (1.2, -17.8, 24.2), (1.2, -18.4, 26.4), (-1.2, -18.4, 26.4)]; LM.add(gl, [(0, 0)]*4, (0, -1, .27))
    for x in (-.4, .4): B.add([(x-.03, -17.8, 24.2), (x+.03, -17.8, 24.2), (x+.03, -18.41, 26.4), (x-.03, -18.41, 26.4)], g*4, (0, -1, .27))   # mullions
    C1 = Vector((0, -17, 25.0)); LM.add([gl[0], gl[1], C1], [(0, 0)]*3, Z)
    for sx in (-1, 1):
        w = [(sx*1.21, -17.6, 24.6), (sx*1.21, -16.2, 24.6), (sx*1.21, -16.2, 26.0), (sx*1.21, -17.6, 26.0)]; LM.add(w, [(0, 0)]*4, (sx, 0, 0)); LM.add([w[0], w[1], C1], [(0, 0)]*3, Z)
    box(B, -.5, .5, -17.5, -16.5, 26.4, 26.95, "dgrey", "xXyY")       # hanger into the full-height cross piece
    Ct = Vector((0, -17, 27.65)); LM.add([C1, C1+Vector((0, .05, 0)), Ct], [(0, 0)]*3, X)
    return Ct

def lamps(Ct):
    """6 flat work lamps under the beams, joined inside the beams to hubs at y -17, joined across through the cross piece"""
    hubs = {sx: Vector((sx*1.82, -17, 27.65)) for sx in (-1, 1)}; Ct2 = Ct+Vector((0, 0, .05))
    for sx in (-1, 1): LM.add([Ct, Ct2, hubs[sx]], [(0, 0)]*3, Y)
    for lx, ly in ((1.82, -35), (-1.82, -26), (1.82, -12), (-1.82, -3), (1.82, 5), (-1.82, 14)):
        box(B, lx-.3, lx+.3, ly-.25, ly+.25, 26.6, AZ0, "black", "xXyYz")
        q = [(lx-.25, ly-.2, 26.59), (lx+.25, ly-.2, 26.59), (lx+.25, ly+.2, 26.59), (lx-.25, ly+.2, 26.59)]; LM.add(q, [(0, 0)]*4, -Z)
        ap = Vector((lx, ly-.2, 27.6)); LM.add([q[0], q[1], ap], [(0, 0)]*3, Y); LM.add([ap, ap+Vector((0, 0, .05)), hubs[1 if lx > 0 else -1]], [(0, 0)]*3, X)

def beacons():
    """red lights at the arm tip, the rear end and the mast top, joined along the right beam and down the right mast leg"""
    def light(x, y, z):
        box(B, x-.28, x+.28, y-.28, y+.28, z, z+.25, "black", "xXyYZ")                 # short black foot
        x0, x1, y0, y1, z0, z1 = x-.25, x+.25, y-.25, y+.25, z+.25, z+.95; box(BC, x0, x1, y0, y1, z0, z1, "black", "xXyYZ")
        return Vector((x0, y0, z0)), Vector((x1, y0, z0))
    N = Vector((1.82, -LY-.15, 28.3))
    for y in (-38.7, 16.3):
        a, b = light(1.82, y, AZ1); p = Vector((1.82, y-.25, 28.3)); BC.add([a, b, p], [(0, 0)]*3, Y); BC.add([p, p+Vector((0, 0, .05)), N], [(0, 0)]*3, X)
    a, b = light(0, -LY, 38.9); M = Vector((0, -LY-.25, 38.5)); BC.add([a, b, M], [(0, 0)]*3, Y); BC.add([M, M+Vector((0, 0, .05)), N], [(0, 0)]*3, Y)

def grab_and_stair():
    """trolley under the arm, 4 black cables, yellow grab (lowest point z 14.0); zigzag stair on the back right leg from z 12.60"""
    box(B, -1.6, 1.6, -28.8, -27.2, 26.3, AZ0, "dgrey", "xXyYz")
    for y0 in (-29.25, -27.05): box(B, -3.05, 3.05, y0, y0+.3, 14.25, 14.75, "yellow")                 # long side beams
    for sx in (-1, 1): x0, x1 = sorted((sx*2.75, sx*3.05)); box(B, x0, x1, -28.95, -27.05, 14.25, 14.75, "yellow", "xXzZ")   # end beams
    for sx in (-1, 1):
        for y0 in (-29.25, -27.05): x0, x1 = sorted((sx*2.8, sx*3.05)); box(B, x0, x1, y0, y0+.3, 14.0, 14.25, "black", "xXyYz")   # corner feet
    box(B, -1.5, 1.5, -29.0, -27.0, 14.75, 15.6, "yellow", "xXyYZ")  # upper block on the side beams
    for wx in (-.8, .8):                                               # 2 dark sheave wheels on top
        r, zc = .35, 15.75; ring = lambda yy: [Vector((wx+r*cos(k*pi/4), yy, zc+r*sin(k*pi/4))) for k in range(8)]
        a, b = ring(-28.15), ring(-27.85); u = [suv("dgrey", 0, 0)]
        for k in range(8): B.add([a[k], a[(k+1) % 8], b[(k+1) % 8], b[k]], u*4, (a[k]+a[(k+1) % 8])/2-Vector((wx, -28.15, zc)))
        B.add(a, u*8, -Y); B.add(b, u*8, Y)
    for cx in (-1.2, 1.2):
        for cy in (-28.5, -27.5): tube([(cx, cy, 15.5), (cx, cy, 26.4)], .04, "black")
    pts, z, k = [], 12.85, 0
    while z < AZ0-.3: pts.append((LX-.6 if k % 2 == 0 else LX+.35, LY+LW+.3, z)); z += 1.6; k += 1
    pts.append((pts[-1][0], LY+LW+.3, AZ0-.1)); tube(pts, .25, "lgrey")
    box(B, LX-.9, LX+.8, LY+LW, LY+LW+.2, 12.6, 12.8, "lgrey", "xXyYzZ")   # bracket holding the stair foot on the leg

legs(); arm(); mast(); Ct = cabin(); lamps(Ct); beacons(); grab_and_stair()
part("Body", [B.obj("Body")]+tubes); lm = part("Lamps", [LM.obj("Lamps")]); bc = part("Beacons", [BC.obj("Beacons")])
for o in (lm, bc): bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(o.data); bm.free()
