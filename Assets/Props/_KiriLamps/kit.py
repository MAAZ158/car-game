# Shared by the Kiri_Lamp_* and Kiri_Lantern_* build.py files: one 512 px sheet (byte-identical for every lamp) and the pieces they have in common.
# Sheet: strips of 64 px, grain along u (2 m across the sheet, repeats), worn edges at the top and bottom of each strip, so every beam face gets worn edges.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from lib import *
import bmesh
SHEET = "Kiri_Lamp_Sheet.png"
STRIP = ["dark", "red", "light", "iron", "black", "stone", "rope", "roof"]
BASE = {"dark": (.23, .125, .072), "red": (.5, .105, .075), "light": (.36, .215, .12), "iron": (.15, .155, .165), "black": (.035, .033, .032), "stone": (.42, .42, .40), "rope": (.47, .33, .19), "roof": (.40, .15, .12)}
WORN = {"dark": (.40, .26, .16), "red": (.60, .33, .24), "light": (.52, .36, .22), "iron": (.33, .30, .27), "black": (.13, .11, .10), "stone": (.55, .55, .52), "rope": (.58, .43, .27), "roof": (.52, .30, .24)}
BROWN = {"red": ("dark", 1.15), "roof": ("dark", .9)}                   # the brown wood version: these strips in another strip's colours
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))

def _sheet(brown=False):
    N, H = 512, 64; out = np.ones((N, N, 5))
    def blobs(seed, gh, gw):                                           # soft patches 0..1, periodic sideways
        r = np.random.RandomState(seed).rand(gh+1, gw); fy, fx = (np.arange(H)+.5)/H*gh, (np.arange(N)+.5)/N*gw; iy, ix = fy.astype(int), fx.astype(int)
        ty, tx = fy-iy, fx-ix; ty, tx = (ty*ty*(3-2*ty))[:, None], (tx*tx*(3-2*tx))[None]; j = (ix+1) % gw
        return (r[iy][:, ix]*(1-tx)+r[iy][:, j]*tx)*(1-ty)+(r[iy+1][:, ix]*(1-tx)+r[iy+1][:, j]*tx)*ty
    y = (np.arange(H)+.5)/H; edge = np.clip(1-np.minimum(y, 1-y)/.14, 0, 1)[:, None]
    for k, s in enumerate(STRIP):
        soft, fine = blobs(10*k+1, 3, 12), blobs(10*k+2, 16, 64); wood = s in ("dark", "red", "light", "roof")
        grain = .6*blobs(10*k+3, 22, 10)+.4*blobs(10*k+4, 40, 24) if wood else fine
        if s == "rope": u = (np.arange(N)+.5)/N; grain = .5+.5*np.sin(2*pi*(u[None]*64+y[:, None]*2))
        chip = np.clip((edge*.75+.55*fine+.35*soft-.92)*5, 0, 1)         # wear: mostly along the edges, broken up by noise
        b, amt = (BROWN[s] if brown and s in BROWN else (s, 1)); c, w = np.array(BASE[b])*amt, np.array(WORN[b])
        tone = (.74+.34*grain+.16*soft)[..., None]; col = c*tone*(1-chip[..., None])+w*(.8+.3*grain[..., None])*chip[..., None]
        r0 = N-(k+1)*H; out[r0:r0+H, :, :3] = col; out[r0:r0+H, :, 4] = np.clip(.35+.45*grain-.25*chip, 0, 1)
    return out
def sheet():
    texture(SHEET, 512, lambda u, v: _sheet())
    if any(d.get("versions") for d in P["materials"].values()): write_png(os.path.join(TEX, SHEET.replace(".png", "_Brown.png")), _sheet(True)[..., :4])
def S(strip, a, b): k = STRIP.index(strip); e = 1/512; return (a/2, 1-(k+1)/8+e+b*(1/8-2*e))      # a: metres along the grain, b: 0..1 across the strip

class Faces:
    """faces with their own uvs, each turned to point along `normal`"""
    def __init__(s): s.v, s.f, s.uv, s.n = [], [], [], 0
    def add(s, pts, uvs, normal):
        pts = [Vector(p) for p in pts]; uvs = list(uvs); n = (pts[1]-pts[0]).cross(pts[-1]-pts[0])
        if n.dot(Vector(normal)) < 0: pts, uvs = pts[::-1], uvs[::-1]
        i = len(s.v); s.v += pts; s.f.append(list(range(i, i+len(pts)))); s.uv += uvs
    def beam(s, p0, p1, a, b=None, strip="dark", caps="01", up=None):
        """four-sided bar from p0 to p1; a, b = (width, height) at each end; width runs sideways, height along `up` (upright bars: width = x, height = y).
        caps: which ends to close (leave out ends that sit inside another piece)"""
        p0, p1 = Vector(p0), Vector(p1); b = b or a; d = p1-p0; L = d.length; d.normalize(); up = Vector(up) if up else (Y if abs(d.z) > .9 else Z)
        w = d.cross(up).normalized(); h = w.cross(d); s.n += 1; o = (s.n*.377) % 2
        R = [[p+w*(i*q[0]/2)+h*(j*q[1]/2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p, q in ((p0, a), (p1, b))]
        for k in range(4):
            m = (k+1) % 4; n = (R[0][k]+R[0][m]+R[1][k]+R[1][m])/4-(p0+p1)/2; n -= d*n.dot(d)
            s.add([R[0][k], R[0][m], R[1][m], R[1][k]], [S(strip, x+o+k*.31, y) for x, y in ((0, 0), (0, 1), (L, 1), (L, 0))], n)
        for e, r, q, n in (("0", R[0], a, -d), ("1", R[1], b, d)):
            if e in caps: s.add(r, [S(strip, o+x*q[0], .2+.6*y) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))], n)
    def path(s, pts, w, h, strip="dark", caps="01"):
        """bent bar in an x-z plane (constant y): w along y, h along z; neighbouring pieces share their corners, so bends have no cracks"""
        pts = [Vector(p) for p in pts]; N = [(b-a).cross(Y).normalized() for a, b in zip(pts, pts[1:])]; N = [N[0]]+N+[N[-1]]
        M = [(a+b)/(1+a.dot(b)) for a, b in zip(N, N[1:])]                # mitre: the thickness direction at each point, lengthened at bends
        R = [[p+Y*(i*w/2)+m*(j*h/2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p, m in zip(pts, M)]; s.n += 1; o = (s.n*.377) % 2
        for A, B in zip(R, R[1:]):
            L = (B[0]-A[0]).length; u = (A[3]+B[3]-A[0]-B[0]).normalized()
            for k, n in enumerate((-u, Y, u, -Y)): m = (k+1) % 4; s.add([A[k], A[m], B[m], B[k]], [S(strip, x+k*.31, y) for x, y in ((o, 0), (o, 1), (o+L, 1), (o+L, 0))], n)
            o += L
        for e, r, n in (("0", R[0], R[0][0]-R[1][0]), ("1", R[-1], R[-1][0]-R[-2][0])):
            if e in caps: s.add(r, [S(strip, x, .2+.6*y) for x, y in ((0, 0), (w, 0), (w, 1), (0, 1))], n)
    def rev(s, profile, sides, c=(0, 0), strip="black", cap0=False, cap1=False, uv=None):
        """round piece about the upright axis at c; profile [(r, z)] from the bottom up; caps close the ends; uv(angle 0..1, z)"""
        R = [[Vector((c[0]+r*cos(2*pi*j/sides), c[1]+r*sin(2*pi*j/sides), z)) for j in range(sides)] for r, z in profile]; z0, z1 = profile[0][1], profile[-1][1]
        uv = uv or (lambda a, z: S(strip, a*2, (z-z0)/((z1-z0) or 1))); cc = Vector((*c, 0))
        for (r, z), (r2, z2), A, B in zip(profile, profile[1:], R, R[1:]):
            for j in range(sides):
                m = (j+1) % sides; o = (A[j]+A[m])/2+(B[j]+B[m])/2-2*cc; o.z = 0; n = o.normalized()*(z2-z)+Z*(r-r2)
                s.add([A[j], A[m], B[m], B[j]], [uv(j/sides, z), uv((j+1)/sides, z), uv((j+1)/sides, z2), uv(j/sides, z2)], n)
        for on, ring, n in ((cap0, R[0], -Z), (cap1, R[-1], Z)):
            if on: s.add(ring, [S(strip, .1*cos(2*pi*j/sides), .5+.3*sin(2*pi*j/sides)) for j in range(sides)], n)
    def wire(s, *pts):
        """glowing pieces must be one connected part: slivers 6 mm wide between them, hidden inside the bars and caps"""
        for p, q in zip(pts, pts[1:]):
            p, q = Vector(p), Vector(q); n = (q-p).orthogonal().normalized(); s.add([p, q, q+n*.006], [(0, 0)]*3, (q-p).cross(n))
    def obj(s, name):
        o = mesh(name, s.v, s.f); o.data.uv_layers[0].data.foreach_set("uv", [c for p in s.uv for c in p]); return o

def panes(B, G, c, z0, z1, h0, h1, bars, w=.014, post=.035, strip="dark"):
    """four paper panes (G, glowing) round c between z0 and z1, half widths h0 (bottom) and h1 (top), with corner posts and flat bars (B) 8 mm in front.
    bars: (("v" or "h"), place 0..1 across or up the pane[, width])"""
    c = Vector((*c, 0))
    for k in range(4):
        n = Matrix.Rotation(k*pi/2, 3, 'Z')@-Y; r = Z.cross(-n)*-1; r = Vector((-n.y, n.x, 0))
        q = lambda f, t: c+n*(h0+(h1-h0)*t)+r*((2*f-1)*(h0+(h1-h0)*t))+Z*(z0+(z1-z0)*t)
        G.add([q(0, 0), q(1, 0), q(1, 1), q(0, 1)], [(0, 0)]*4, n)
        for b in bars:
            wd = b[2] if len(b) > 2 else w; e = wd/2/(h0+h1 if b[0] == "v" else z1-z0); lo, hi = b[1]-e, b[1]+e; L = (z1-z0) if b[0] == "v" else h0+h1; o = k*.37+b[1]
            p = [q(lo, 0), q(hi, 0), q(hi, 1), q(lo, 1)] if b[0] == "v" else [q(0, lo), q(0, hi), q(1, hi), q(1, lo)]
            B.add([x+n*.008 for x in p], [S(strip, x+o, y) for x, y in ((0, 0), (0, 1), (L, 1), (L, 0))], n)
        a = q(0, 0), q(0, 1); B.beam(a[0], a[1], (post, post), strip=strip, caps="")
    return c+Vector((-h1, -h1, z1))                                      # a top corner, for wire()

def finish(B, G, *more):
    part("Body", [B.obj("Body")]); g = part("Light", [G.obj("Light")])
    bm = bmesh.new(); bm.from_mesh(g.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(g.data); bm.free()
    for name, f in more: part(name, [f.obj(name)])
