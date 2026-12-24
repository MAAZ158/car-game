import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
colours(concrete=(128, 128, 126, "concrete"), steel=(44, 47, 53, "metal"), pad=(30, 32, 36), rim=(222, 84, 18, "gloss"), kerb=(112, 112, 111, "concrete"))
HX, HY, S = 14.55, 8.40, .15                                           # half size of the slab, its height
FX, FY = 13.50, 7.50                                                   # half size of the painted floor
CX, CY, HOOP = 12.75, 6.90, 11.35                                      # half size of the court lines, middle of the rim
# ---- floor picture: one half of the court (x -FX..0); the other half is the same picture turned round
n = 1024; y, x = np.meshgrid(((np.arange(n)+.5)/n*2-1)*FY, (np.arange(n)+.5)/n*FX-FX, indexing="ij"); soft = lambda d: np.clip(.5-d/.016, 0, 1)[..., None]
def poly(p):
    """distance to a convex shape, corners anticlockwise: below 0 inside"""
    return np.max([((x-a[0])*(b[1]-a[1])-(y-a[1])*(b[0]-a[0]))/np.hypot(b[0]-a[0], b[1]-a[1]) for a, b in zip(p, p[1:]+p[:1])], 0)
wear = .93+.10*np.kron(np.random.default_rng(5).random((64, 64)), np.ones((16, 16)))*.5+.05*np.random.default_rng(6).random((n, n)); px = np.ones((n, n, 3))*np.array((90, 62, 138))/255
A, R3, SY = np.array((236, 122, 40))/255, 6.1, 5.6; sx = -HOOP+(R3**2-SY**2)**.5      # orange; three-point line: radius, straight part, where they meet
for p in ([(-CX, -SY), (-10.7, -SY), (-8.2, -2.1), (-8.2, 2.1), (-10.7, SY), (-CX, SY)], [(-9.6, -CY), (-7.4, -CY), (-2.3, -1.9)],      # goal area, long shard
          [(-CX, -CY), (-11.0, -CY), (-CX, -5.95)], [(-CX, CY), (-CX, 5.95), (-11.0, CY)]): px += (A-px)*soft(poly(p))                    # corners
seg = lambda xa, ya, xb, yb: np.maximum(np.maximum(min(xa, xb)-x, x-max(xa, xb)), np.maximum(min(ya, yb)-y, y-max(ya, yb)))-.04
arc = lambda cx, r, keep: np.where(keep, np.abs(np.hypot(x-cx, y)-r)-.04, 9)
for d in (seg(-CX, -CY, -CX, CY), seg(-CX, CY, 0, CY), seg(-CX, -CY, 0, -CY), seg(0, -CY, 0, CY), arc(0, 1.9, x < 1), arc(-HOOP, R3, x > sx), seg(-CX, SY, sx, SY), seg(-CX, -SY, sx, -SY),
          seg(-CX, 2.1, -8.2, 2.1), seg(-CX, -2.1, -8.2, -2.1), seg(-8.2, -2.1, -8.2, 2.1), arc(-8.2, 1.8, x > -8.2)): px += (.90-px)*soft(d)
maps("Shin_BasketballCourt_Floor.png", px*wear[..., None], None, P["materials"]["floor"])
# ---- see-through sheet, 1024 x 512: wire fence left, board top right, net bottom right
t = np.zeros((512, 1024, 4)); t[..., :3] = (.20, .22, .25); v, u = np.mgrid[0:512, 0:512]+.5; k = 512/26
t[:, :512, 3] = np.minimum(np.abs((u+v)/k % 1-.5), np.abs((u-v)/k % 1-.5)) < .085                                                       # wires every 11 cm
v, u = (np.mgrid[0:256, 0:512]+.5)/np.array((256, 512))[:, None, None]; g = np.ones((256, 512, 4))*(.72, .78, .84, .34)
q = np.maximum(np.abs(u-.5)/.17, np.abs(v-.32)/.22); g[(q < 1) & (q > .82)] = (.92, .92, .92, 1); t[256:, 512:] = g
a = np.minimum(np.abs((u*8+v*3) % 1-.5), np.abs((u*8-v*3) % 1-.5)) < .07; t[:256, 512:, :3] = .88; t[:256, 512:, 3] = a | (v > .97); t[250:258, 508:516, 3] = 0
maps("Shin_BasketballCourt_Mesh.png", t, None, P["materials"]["mesh"])

B, L = Piece("Body"), Piece("Lamps"); M, F = [], []                    # M, F: single faces (corners, uvs) of Mesh and Floor
FENCE, BOARD, NET = (0, 0, .5, 1), (.5, .5, 1, 1), (.5, 0, 1, .5)
def card(q, r, a=(0, 0, 1, 1)): e = .002; M.append((q, [(r[0]+e+(r[2]-r[0]-2*e)*s, r[1]+e+(r[3]-r[1]-2*e)*h) for s, h in ((a[0], a[1]), (a[2], a[1]), (a[2], a[3]), (a[0], a[3]))]))
def tie(a, b): b = Vector(b); M.append(([a, b, b+Vector((0, 0, .004))], [(.5, .5)]*3))                # keeps the part in one piece; its spot on the sheet is empty
# ---- slab with a sloped front edge, low walls
B.prism("concrete", [(-HY, 0), (HY, 0), (HY, S), (-HY+.60, S), (-HY, .01)], -HX, HX, axis="x")
KW, KH, TOP = .30, .55, 3.55                                           # low wall: thickness, height; top of the fence
B.box("kerb", (-HX+.02, HY-KW, S-.03), (HX-.02, HY-.02, KH))
for s in (1, -1): B.box("kerb", (s*(HX-KW), -HY+.65, S-.03), (s*(HX-.02), HY-KW+.02, KH-.004)); B.box("kerb", (s*(HX-KW-.05), -HY+.62, S-.03), (s*(HX-.01), -HY+1.02, KH+.25))
# ---- fence
fx, fy, y0 = HX-.16, HY-.16, -HY+.82; back = np.linspace(-fx, fx, 11).tolist(); side = np.linspace(y0, fy, 7).tolist()
for X in back: B.box("steel", (X-.035, fy-.035, KH-.03), (X+.035, fy+.035, TOP))
for s in (1, -1):
    for Y in side[:-1]: B.box("steel", (s*fx-.035, Y-.035, KH-.03), (s*fx+.035, Y+.035, TOP))
for z in (KH+.06, TOP-.05):
    B.box("steel", (-fx, fy-.025, z-.025), (fx, fy+.025, z+.025))
    for s in (1, -1): B.box("steel", (s*fx-.024, y0, z-.024), (s*fx+.024, fy, z+.024))
za, zb = KH+.05, TOP-.05
for a, b in zip(back, back[1:]): card([(a, fy, za), (b, fy, za), (b, fy, zb), (a, fy, zb)], FENCE)
for s in (1, -1):
    for a, b in zip(side, side[1:]): card([(s*fx, a, za), (s*fx, b, za), (s*fx, b, zb), (s*fx, a, zb)], FENCE)
# ---- hoops: padded post with a bent arm, board, rim, net
for s in (1, -1):
    X = lambda x: s*x
    B.prism("pad", [(X(a), z) for a, z in ((13.98, S-.02), (13.62, S-.02), (13.62, 2.20), (13.20, 2.72), (11.98, 2.92), (11.98, 3.16), (13.36, 3.06), (13.98, 2.42))], -.17, .17)
    B.box("steel", (X(13.55), -.32, S-.02), (X(14.06), .32, S+.05)); B.bar("steel", (X(13.10), 0, 3.0), (X(11.99), 0, 3.72), .07)
    b0, b1, W = 2.88, 3.98, .92; bx = 11.94                             # board: foot, top, half width, plane
    for lo, hi in (((-W, b0), (W, b0+.06)), ((-W, b1-.06), (W, b1)), ((-W, b0+.05), (-W+.06, b1-.05)), ((W-.06, b0+.05), (W, b1-.05))): B.box("steel", (X(bx-.03), lo[0], lo[1]), (X(bx+.03), hi[0], hi[1]))
    B.box("steel", (X(bx+.01), -.05, b0+.03), (X(bx+.05), .05, b1-.03))
    card([(X(bx), -W+.04, b0+.04), (X(bx), W-.04, b0+.04), (X(bx), W-.04, b1-.04), (X(bx), -W+.04, b1-.04)], BOARD)
    B.box("rim", (X(HOOP+.23), -.10, 3.0), (X(bx+.01), .10, 3.07)); B.ring("rim", (X(HOOP), 0, 3.05), .235, .035, 10)
    c = lambda r, z, i: (X(HOOP)+r*cos(2*pi*i/8), r*sin(2*pi*i/8), z)
    for i in range(8): card([c(.14, 2.60, i), c(.14, 2.60, i+1), c(.225, 3.05, i+1), c(.225, 3.05, i)], NET, (i/8, 0, (i+1)/8, 1))
    tie(c(.225, 3.05, 0), (X(bx), -W+.04, b0+.04)); tie((X(bx), W-.04, b0+.04), (X(fx), side[3], zb))
# ---- lamp posts in the back corners, two floodlights each, looking down at the court
for s in (1, -1):
    px_, py = s*13.72, 7.66; B.box("kerb", (px_-.26, py-.26, S-.03), (px_+.26, py+.26, .85)); B.cyl("steel", (px_, py, .80), (px_, py, 5.56), .085, 8, .065)
    r = Vector((1, -s*.9, 0)).normalized(); d = Vector((-s*.9, -1, -.50)).normalized(); up = r.cross(d); up = up if up.z > 0 else -up; top = Vector((px_, py, 5.50))
    B.bar("steel", top-r*.56, top+r*.56, .07)
    for k in (-.40, .40):
        m = top+r*k+Vector((0, 0, .225))+d*.06; f = lambda a, b, c: m+r*a+up*b+d*c; fs = [(0, 1, 2, 3), (4, 5, 6, 7)]+[(i, (i+1) % 4, (i+1) % 4+4, i+4) for i in range(4)]; Q = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        B.solid("steel", [f(a*.36, b*.27, c) for c in (-.07, .07) for a, b in Q], fs); L.solid(None, [f(a*.31, b*.22, c) for c in (.05, .085) for a, b in Q], fs); L.link(f(-.31, -.22, .05), m)
        B.bar("steel", top+r*k, m, .05)
for s in (1, -1): F.append(([(-s*FX, -s*FY, S+.02), (0, -s*FY, S+.02), (0, s*FY, S+.02), (-s*FX, s*FY, S+.02)], [(0, 0), (1, 0), (1, 1), (0, 1)]))
finish(B, L)
for name, Q in (("Floor", F), ("Mesh", M)):
    vs, fs = [], []
    for q, _ in Q: fs.append(list(range(len(vs), len(vs)+len(q)))); vs += q
    o = mesh(name, vs, fs); o.data.uv_layers[0].data.foreach_set("uv", [c for _, uv in Q for q in uv for c in q]); part(name, [o])
bpy.data.objects["Mesh"].data.shade_flat()
