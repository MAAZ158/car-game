# Shared by Kiri_Dustbin, Kiri_Dustbin_Mesh, Kiri_PowerPole and Kiri_PowerWires: one clean 1024 px sheet (byte-identical for each) on top of the lamp kit's Faces helpers.
# Sheet: 8 strips of 128 px, 2 m across, repeating sideways. No stains or rust (Maaz). `ribs` has 32 pressed ribs across, for the metal can.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriLamps"))
import kit
from kit import *
SHEET = "Kiri_Street_Sheet.png"
STRIP = ["steel", "galv", "ribs", "green", "darkgreen", "black", "porcelain", "grey"]
COL = {"steel": (.60, .62, .65), "galv": (.66, .67, .67), "ribs": (.66, .67, .67), "green": (.13, .43, .19), "darkgreen": (.035, .20, .14), "black": (.028, .028, .03), "porcelain": (.80, .80, .77), "grey": (.60, .62, .64)}
METAL = {"steel": .7, "galv": .5, "ribs": .5, "grey": .15}
ROUGH = {"steel": .38, "galv": .45, "ribs": .45, "green": .42, "darkgreen": .42, "black": .6, "porcelain": .25, "grey": .5}

def street_sheet():
    N, H = 1024, 128; rgb, hgt, rgh, met = np.zeros((N, N, 3)), np.zeros((N, N)), np.zeros((N, N)), np.zeros((N, N))
    u, y = np.meshgrid((np.arange(N)+.5)/N, (np.arange(H)+.5)/H)
    for k, s in enumerate(STRIP):
        g = np.random.RandomState(50+k); soft = sum(np.sin(2*pi*(g.randint(1, 7)*u+g.randint(0, 2)*y)+g.uniform(0, 6))/(i+2) for i in range(6)); soft = (soft-soft.min())/np.ptp(soft)
        fine = g.rand(H, N); line = np.repeat(g.rand(H, 1), N, 1); h = .5+.06*soft; tone = .95+.07*soft
        if s in ("steel", "galv", "grey"): tone = tone*(.97+.05*line)+.012*(fine-.5)
        if s == "ribs":                                                # rounded ribs with closed ends top and bottom
            c = np.abs((u*32) % 1-.5)*2; e = np.clip(np.minimum(y-.05, .95-y)/.05, 0, 1); rib = np.clip((1-c)*1.8, 0, 1); rib = rib*rib*(3-2*rib)*e
            h = .1+.85*rib; tone = tone*(.70+.36*rib)
        r = slice(N-(k+1)*H, N-k*H); rgb[r] = np.array(COL[s])*tone[..., None]; hgt[r] = h; rgh[r] = ROUGH[s]+.06*(1-soft); met[r] = METAL.get(s, 0)
    maps(SHEET, np.dstack([rgb, np.ones((N, N))]), hgt, {"normal": .8, "metal": 1}, rough=rgh, metal=met)
def S(strip, a, b): k = STRIP.index(strip); e = 2/1024; return (a/2, 1-(k+1)/8+e+min(max(b, 0), 1)*(1/8-2*e))
kit.S = S                                                              # the lamp kit's beams and round pieces now take their uvs from this sheet

def weld(o):
    """joins equal corners, so round pieces shade smoothly"""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(o.data); bm.free(); return o
def wheel(B, c, r, w, n=10, strip="black", hub="steel"):
    """a wheel standing on the ground, its axle along y (it rolls sideways, as in the photo)"""
    c = Vector(c); R = [Vector((r*cos(2*pi*j/n), 0, r*sin(2*pi*j/n))) for j in range(n)]; W = Y*(w/2)
    for a, b in zip(R, R[1:]+R[:1]): B.add([c+a-W, c+b-W, c+b+W, c+a+W], [S(strip, 0, .2), S(strip, .1, .2), S(strip, .1, .8), S(strip, 0, .8)], a+b)
    for s in (-1, 1):
        B.add([c+a+W*s for a in R], [S(strip, a.x, .5+a.z) for a in R], Y*s); q = [c+a*.55+W*s*1.12 for a in R[::2]]; B.add(q, [S(hub, a.x, .5+a.z) for a in R[::2]], Y*s)
def cable(B, pts, r, n=5, strip="black"):
    """round cable through the points (its ends go inside other pieces)"""
    o = tube_along(pts, r, n); me = o.data
    for f in me.polygons: B.add([me.vertices[i].co for i in f.vertices], [S(strip, *me.uv_layers[0].data[l].uv) for l in f.loop_indices], f.normal)
    bpy.data.objects.remove(o)
def ring(B, r0, r1, z0, z1, n, strip):
    """a band: outer face r1, inner face r0, top and bottom lips"""
    B.rev([(r0, z0), (r1, z0), (r1, z1), (r0, z1)], n, strip=strip); P = lambda j, z: Vector((r0*cos(2*pi*j/n), r0*sin(2*pi*j/n), z))
    for j in range(n): B.add([P(j, z0), P(j+1, z0), P(j+1, z1), P(j, z1)], [S(strip, .1*a, b) for a, b in ((j, 0), (j+1, 0), (j+1, 1), (j, 1))], -P(j+.5, 0))
