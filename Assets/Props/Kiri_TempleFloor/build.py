# Kiri_TempleFloor: one stone slab with painted flagstones and moss in the joints; the picture repeats on all four sides, so tiles meet without a seam and can be turned by 90 degrees. V1 16 studs, V2 8 studs. Drawn here; no photo is used.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriLamps"))
from kit import *
TEXT = "Kiri_TempleFloor_Stone.png"; N = 1024; U = 16
def stones():
    """rectangles (x, y, w, h) on a U x U grid: a ring of large stones, mixed sizes inside"""
    g = random.Random(12); used = np.zeros((U, U), bool); R = []
    def put(x, y, w, h):
        if x+w > U or y+h > U or used[y:y+h, x:x+w].any(): return False
        used[y:y+h, x:x+w] = True; R.append((x, y, w, h)); return True
    for a in ((0, 0, 2, 4), (0, 4, 2, 4), (0, 8, 2, 3), (0, 11, 2, 5), (14, 0, 2, 4), (14, 4, 2, 2), (14, 6, 2, 3), (14, 9, 2, 4), (14, 13, 2, 3), (2, 0, 2, 2), (4, 0, 3, 2), (7, 0, 2, 2), (9, 0, 3, 2), (12, 0, 2, 2), (2, 14, 3, 2), (5, 14, 2, 2), (7, 14, 3, 2), (10, 14, 4, 2), (6, 6, 4, 4), (10, 6, 2, 4), (3, 6, 3, 3), (5, 10, 3, 2), (10, 10, 3, 3)): put(*a)
    for y in range(U):
        for x in range(U):
            if used[y, x]: continue
            o = [(3, 2), (2, 2), (2, 3), (3, 3)]; g.shuffle(o); o += g.sample([(2, 1), (1, 2)], 2)
            any(put(x, y, *s) for s in o+[(1, 1)])
    return R
def picture():
    g = np.random.RandomState(4); x, y = np.meshgrid((np.arange(N)+.5)/N, (np.arange(N)+.5)/N)
    def soft(seed, lo, hi, n=24): r = np.random.RandomState(seed); s = sum(np.sin(2*pi*(k[0]*x+k[1]*y)+r.uniform(0, 6)) for k in (np.round(r.uniform(lo, hi)*np.array((cos(a), sin(a)))) for a in r.uniform(0, 2*pi, n))); return np.clip(.5+s/n**.5/2.6, 0, 1)      # repeats both ways
    big, mid, fine = soft(1, 1, 4), soft(2, 5, 14), soft(3, 20, 60, 40); C = np.array((.22, .27, .085))*(.55+.6*mid+.5*fine)[..., None]; H = .12+.12*fine; R = np.full((N, N), .95); rag = (soft(5, 12, 40, 40)-.5)*7
    p = g.rand(420, 2)                                                 # hairline cracks: the borders between random cells
    for (i, j, w, h) in stones():
        s = N//U; a = slice(j*s, (j+h)*s), slice(i*s, (i+w)*s); X_, Y_ = x[a]*N, y[a]*N; x0, x1, y0, y1 = i*s, (i+w)*s, j*s, (j+h)*s; dx, dy = np.minimum(X_-x0, x1-X_), np.minimum(Y_-y0, y1-Y_); d = np.minimum(np.minimum(dx, dy), (dx+dy)*.72-3)-5+rag[a]*.45     # clipped corners, chipped edges
        k = np.clip(d/1.6, 0, 1); q = p[(p[:, 0]*N > x0-40) & (p[:, 0]*N < x1+40) & (p[:, 1]*N > y0-40) & (p[:, 1]*N < y1+40)]*N; e = np.sort(np.stack([np.hypot(X_-u, Y_-v) for u, v in q]+[np.full(X_.shape, 1e3)]*2), 0); cr = np.clip(1-(e[1]-e[0])/2.2, 0, 1)*(big[a] > .45)
        t = g.uniform(.86, 1.14); c = np.array((.30, .285, .27))*(1+g.uniform(-.03, .03, 3)); spk = (g.rand(*X_.shape) > .988)*1.; f = t*(.80+.22*mid[a]+.22*fine[a])-.13*cr; rim = np.clip(1-np.abs(d-4)/4.5, 0, 1)
        S_ = c*f[..., None]+np.array((.30, .28, .25))*(.55*rim*(.5+.8*fine[a])+.45*spk)[..., None]; C[a] = C[a]*(1-k[..., None])+S_*k[..., None]; H[a] = H[a]*(1-k)+k*(.62+.10*np.clip(d/9, 0, 1)+.10*mid[a]+.10*fine[a]-.10*cr); R[a] = R[a]*(1-k)+k*(.80-.12*rim)
    maps(TEXT, np.dstack([np.clip(C, 0, 1), np.ones((N, N))]), np.clip(H, 0, 1), P["materials"]["stone"], rough=R)
picture(); B = Faces(); L = SIZE[0]; e, h, b = L/2, SIZE[2], .012      # the top edge is rounded off a little, inside the moss joint
uv = lambda v: (v[0]/L+.5, v[1]/L+.5)
c = e-b; T = [(-c, -c, h), (c, -c, h), (c, c, h), (-c, c, h)]; B.add(T, [uv(v) for v in T], Z)
for k in range(4):
    M = Matrix.Rotation(k*pi/2, 3, 'Z'); q = lambda x, y, z: M@Vector((x, y, z)); B.add([q(-e, -e, h-b), q(e, -e, h-b), q(c, -c, h), q(-c, -c, h)], [(0, .001), (1, .001), (1-b/L, b/L), (b/L, b/L)], M@Vector((0, -1, 1)))
    B.add([q(-e, -e, 0), q(e, -e, 0), q(e, -e, h-b), q(-e, -e, h-b)], [(0, .12), (1, .12), (1, .002), (0, .002)], M@-Y)      # the sides show the edge of the same stones
part("Body", [B.obj("Body")])
