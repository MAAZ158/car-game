import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
import quick
from quick import *
_maps = quick.maps
def _painted(f, px, hg, d, rough=None, metal=None): paint(px, hg, rough, metal); _maps(f, px, hg, d, rough=rough, metal=metal)
quick.maps = _painted                                             # colours() writes the sheet with paint() on top
def uv(since, fn, keep=lambda p: True):
    """faces added since number `since` whose corners pass keep(): new sheet positions in pixels, fn(point) -> (x, y)"""
    for i in range(since, len(B.f)):
        p = [B.v[k] for k in B.f[i]]
        if keep(p): B.uv[i] = [(x/N, y/N) for x, y in map(fn, p)]
def paint(px, hg, rough, metal):                                  # 2 x 2 cells: the reflection, silver sky over a dark soft horizon
    m = 2*CELL; y, x = np.mgrid[0:m, 0:m]/m; q = lambda *v: np.array(v)
    n = np.kron(quick._noise(5, 3, 5), np.ones((2, 2))); t = y[..., None]
    c = np.where(t > .42, q(.50, .56, .62)+(q(.80, .84, .87)-q(.50, .56, .62))*np.clip((t-.42)/.35, 0, 1), q(.46, .49, .51)+(q(.66, .68, .70)-q(.46, .49, .51))*np.clip((.42-t)/.42, 0, 1))
    b = np.clip(np.abs(t-.42)/.16, 0, 1); c = c*b+q(.44, .47, .50)*(1-b)
    px[2*CELL:, :m] = np.clip(c+(n[..., None]-.5)*.14*(t > .42), 0, 1); rough[2*CELL:, :m] = .08; metal[2*CELL:, :m] = .6
colours(orange=(214, 84, 16), steel=(120, 124, 128, "metal"), mirror=(170, 176, 182, "metal"))
B = Piece("Body"); C, S = 2.55, 18
B.cyl("steel", (0, 0, 0), (0, 0, .035), .16, 8)                   # foot plate
B.cyl("orange", (0, 0, .02), (0, 0, 2.72), .055, 8)               # post
B.box("steel", (-.09, -.08, C-.075), (.09, .068, C+.045))         # clamp round the post
def round_y(colour, rings):                                       # round solid about the mirror's axis: rings (y, radius), radius 0 = a point
    vs, R = [], []
    for y, r in rings:
        R.append(range(len(vs), len(vs)+(S if r else 1))); vs += [(r*cos(2*pi*(i+.5)/S), y, C+r*sin(2*pi*(i+.5)/S)) for i in range(S if r else 1)] if r else [(0, y, C)]
    B.solid(colour, vs, [tuple(dict.fromkeys((p[i % len(p)], p[(i+1) % len(p)], q[(i+1) % len(q)], q[i % len(q)]))) for p, q in zip(R, R[1:]) for i in range(S)]+[tuple(r) for r in (R[0], R[-1]) if len(r) > 1])
round_y("orange", [(-.07, .4), (-.13, .45)])
k = len(B.f); round_y("mirror", [(-.12, .415), (-.165, .26), (-.182, 0)])
uv(k, lambda p: ((.5+p.x/.86)*2*CELL, 2*CELL+(.5+(p.z-C)/.86)*2*CELL), lambda p: min(v.y for v in p) < -.13)
A = [radians(12+156*i/8) for i in range(9)]; vs = []              # sun hood: longest at the top
for t in A:
    y = -.135-.105*sin((t-A[0])/(A[-1]-A[0])*pi)**.6
    vs += [(r*cos(t), d, C+r*sin(t)) for r, d in ((.448, -.115), (.448, y), (.422, y), (.422, -.115))]
B.solid("orange", vs, [(0, 1, 2, 3), tuple(range(32, 36))]+[(i*4+j, i*4+(j+1) % 4, i*4+4+(j+1) % 4, i*4+4+j) for i in range(8) for j in range(4)])
finish(B)
