# Yuhi Beach: shape of the coast. Two bays between three rocky headlands, sea bed, dunes; droplet erosion over the cliffs. -> H.npy (4 stud grid), shore.json
import sys; sys.path.insert(0, '/home/claude/kita'); sys.argv = ['x']
from kbase import gy, R, D
import numpy as np, json, math
from numba import njit
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter, distance_transform_edt, zoom, map_coordinates
X0, Z0, X1, Z1, S = -4752, 3976, -952, 4752, 4
xs = np.arange(X0 + 2, X1, S, float); zs = np.arange(Z0 + 2, Z1, S, float); X, Z = np.meshgrid(xs, zs)
rng = np.random.default_rng(7)
def noise(scale, seed, oct=4, ridged=False):
    r = np.random.default_rng(seed); out = np.zeros_like(X); amp = 1; tot = 0
    for o in range(oct):
        s = scale / 2 ** o; g = r.normal(size=(int((Z1 - Z0) / s) + 6, int((X1 - X0) / s) + 6))
        n = map_coordinates(g, [(Z - Z0) / s + 1, (X - X0) / s + 1], order=3); n = (1 - abs(n)) if ridged else n; out += amp * n; tot += amp; amp *= .5
    return out / tot
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
base = PchipInterpolator([-4760, -4000, -3500, -3000, -2500, -2000, -1500, -1250, -940], [4225, 4262, 4300, 4352, 4405, 4470, 4540, 4580, 4700])
def shore(x):
    x = np.asarray(x, float)
    bay = -34 * np.sin(np.pi * np.clip((x + 4420) / 1230, 0, 1)) ** 1.0 - 30 * np.sin(np.pi * np.clip((x + 2700) / 1400, 0, 1))
    hm = 185 * np.exp(-np.abs((x + 2950) / 165) ** 3.2); hw = 330 * ss(-4430, -4640, x); he = 120 * np.exp(-np.abs((x + 1165) / 105) ** 3)
    return base(x) + bay + hm + hw + he + 7 * np.sin(x / 97) + 5 * np.sin(x / 41 + 1) + 2.5 * np.sin(x / 17)
W = noise(70, 1); land = Z < shore(X + 10 * noise(50, 3)) + 5 * W
sd = (distance_transform_edt(land) - distance_transform_edt(~land)) * S; sd = gaussian_filter(sd, 1)
# headlands: where the land is rock instead of sand
hm = np.exp(-np.abs((X + 2950 + 22 * W) / 205) ** 4) * ss(4118, 4215, Z + 20 * W); hw = ss(-4440, -4560, X + 26 * W) * ss(4010, 4090, Z); he = np.exp(-np.abs((X + 1165 + 14 * W) / 128) ** 4) * ss(4455, 4540, Z + 12 * W)
rock = np.clip(hm + hw + he, 0, 1)
# sand: shelf with two bars, wet slope, berm, dry beach, dunes at the back
d = -sd
bed = np.interp(d, [0, 14, 60, 110, 150, 200, 260, 330, 460, 900], [0, -1.0, -3.4, -5.6, -6.2, -10, -18, -26, -32, -36]) + 1.0 * np.exp(-((d - 78) / 16) ** 2) + np.where(d > 20, .5 * noise(60, 4), 0)
dry = np.interp(sd, [0, 46, 70, 130, 230, 330], [0, 2.6, 4.6, 6.0, 7.6, 9])
dune = ss(110, 190, sd) * (1 - ss(-3900, -3700, X)) * (4.5 * np.maximum(0, noise(95, 5, 3)) + 1.2 * np.maximum(0, noise(38, 6, 2))) + ss(80, 130, sd) * .55 * noise(45, 8)
sand = np.where(sd < 0, bed, dry + dune)
# cliffs: plateau broken into steps by joints, ridges, a low rocky platform at the foot
top = 30 + 20 * hm * ss(4150, 4330, Z) + 18 * hw + 2 * he + 7 * noise(120, 9) ; j = noise(34, 10, 3, True)
foot = sd - 9 + 9 * noise(30, 11, 3)
cl = top * ss(0, 26, foot) ** .8 - 9 * (j < .32) * ss(4, 30, foot) + 3.5 * noise(18, 12, 3)
cl = np.where(foot < 0, np.interp(-foot, [0, 12, 30, 80, 160], [1.6, .4, -6, -16, -28]) + 2.2 * noise(16, 13, 2), cl)
k = .35; q = 7.; cl = cl * (1 - k) + k * (np.floor(cl / q) * q + q * ss(.25, .75, (cl / q) % 1))  # bedding
H = sand * (1 - rock) + cl * rock
# the way along the sand: firm, even; cuts through the middle headland in a narrow passage
t = np.linspace(-4385, -1330, 320); way = [(x, float(base(x) - 34 * math.sin(math.pi * min(1, max(0, (x + 4420) / 1230))) - 30 * math.sin(math.pi * min(1, max(0, (x + 2700) / 1400))) - 46)) for x in t]
from scipy.interpolate import splprep, splev
def spl(P, n):
    P = np.array(P, float); tck, _ = splprep(P.T, s=0, k=3); return np.array(splev(np.linspace(0, 1, n), tck)).T
way = way[::16] + [(-1268, 4440), (-1180, 4395), (-1070, 4362), (-962, 4354)]; way = spl(way, 500)
def dist(P):
    A = np.array(P); im = np.ones_like(X, bool); seg = np.concatenate([np.linspace(A[i], A[i + 1], 6) for i in range(len(A) - 1)]); im[np.clip(((seg[:, 1] - Z0) / S).astype(int), 0, len(zs) - 1), np.clip(((seg[:, 0] - X0) / S).astype(int), 0, len(xs) - 1)] = False
    dd, ix = distance_transform_edt(im, return_indices=True); return dd * S, ix
wd, wi = dist(way)
import shapely as _s; _w = _s.LineString(way); _p = _s.points(X, Z); wd = _s.distance(_p, _w); wl = _s.line_locate_point(_w, _p) / _w.length * 499  # exact, or the walls of the passage get teeth
@njit
def erode(h, hard, n, seed):
    np.random.seed(seed); a, b = h.shape
    for _ in range(n):
        x = np.random.random() * (b - 3) + 1; y = np.random.random() * (a - 3) + 1; dx = dy = 0.; v = 1.; w = 1.; s = 0.
        for _ in range(60):
            i, k = int(y), int(x)
            if i < 1 or k < 1 or i >= a - 2 or k >= b - 2: break
            u, q = x - k, y - i; gx = (h[i, k + 1] - h[i, k]) * (1 - q) + (h[i + 1, k + 1] - h[i + 1, k]) * q; gz = (h[i + 1, k] - h[i, k]) * (1 - u) + (h[i + 1, k + 1] - h[i, k + 1]) * u
            dx = dx * .1 - gx * .9; dy = dy * .1 - gz * .9; l = (dx * dx + dy * dy) ** .5
            if l < 1e-6: break
            dx /= l; dy /= l; old = h[i, k]; x += dx; y += dy; i2, k2 = int(y), int(x)
            if i2 < 1 or k2 < 1 or i2 >= a - 2 or k2 >= b - 2: break
            dh = h[i2, k2] - old; cap = max(-dh, .05) * v * w * 2.2
            if s > cap or dh > 0: z = min(dh, s) if dh > 0 else (s - cap) * .3; s -= z; h[i, k] += z
            else:
                z = min((cap - s) * .22, -dh) * hard[i, k]; s += z
                for p in range(-1, 2):
                    for r in range(-1, 2): h[i + p, k + r] -= z * (.28 if p == r == 0 else .09)
            v = min(4., max(.1, v * v - dh * .6) ** .5); w *= .97
    return h
H = erode(H.copy(), rock * .8, 90000, 3)
H = np.where(rock < .2, gaussian_filter(H, 1.2), H)
slopeway = np.interp(np.arange(500), *zip(*[(i, max(1.9, float(map_coordinates(gaussian_filter(sand, 3), [[(z - Z0) / S - .5], [(x - X0) / S - .5]], order=1)[0]))) for i, (x, z) in list(enumerate(way))[::10] + [(499, way[499])]]))
slopeway = gaussian_filter(slopeway, 5); E = 9.5; slopeway[-130:] = np.maximum(slopeway[-130:], np.linspace(slopeway[-130], E, 130)); seg = np.array(way)
ii = np.array([np.argmin((seg[:, 0] - xs[b]) ** 2 + (seg[:, 1] - zs[a]) ** 2) if wd[a, b] < 60 else 0 for a in range(len(zs)) for b in range(len(xs))]).reshape(H.shape)
_d = np.r_[0, np.cumsum(np.hypot(*np.diff(way, axis=0).T))]; wh = np.interp(wl / 499 * _d[-1], _d, slopeway); kk = 1 - ss(23, 40, wd); narrow = 1 - ss(21, 31, wd + 5 * noise(46, 19, 3)); kk = np.where(rock > .3, narrow, kk); H = H * (1 - kk) + wh * kk
old = np.array([[gy(max(x,-4748), min(z,4742)) for x in xs] for z in zs]); inland = ss(150, 60, sd) * 1. 
blend = ss(4062, 3984, Z + 8 * W); blend = np.where(rock > .3, ss(4030, 3984, Z), blend); blend = np.maximum(blend, ss(-1040, -965, X) * (1 - kk * .9))
from shapely.geometry import LineString
from shapely import STRtree, points as SP
LL = [LineString([(q[0], q[-1]) for q in r['points']]).buffer(r['width'] / 2) for r in R if r['id'] != 'kurogane' and any(q[0] < -800 and q[-1] > 3850 for q in r['points'])]
import shapely; U = shapely.unary_union(LL); rd = shapely.distance(SP(X, Z), U); blend = np.maximum(blend, ss(64, 20, rd)); np.save('rd.npy', rd.astype('f4')); H = H * (1 - blend) + old * blend
np.save('blend.npy', blend.astype('f4')); np.save('H.npy', H.astype('f4')); np.save('rock.npy', rock.astype('f4')); np.save('sd.npy', sd.astype('f4')); np.save('wd.npy', wd.astype('f4'))
json.dump({'way': [[round(float(a), 1), round(float(b), 1), round(float(c), 2)] for (a, b), c in zip(way, slopeway)]}, open('way.json', 'w'))
print(H.shape, H.min(), H.max(), 'rock share', (rock > .5).mean())
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.colors import LightSource
ls = LightSource(315, 40); import matplotlib.cm as cm
f, a = plt.subplots(figsize=(22, 5.2)); rgb = plt.get_cmap('terrain')(np.clip((H + 40) / 110, 0, 1)); c = np.where(H[..., None] < 0, np.stack([np.clip(.55 + H / 30, .05, 1) * .6, np.clip(.85 + H / 50, .2, 1), np.clip(.85 + H / 90, .3, 1)], -1), np.where((rock > .4)[..., None], [.5, .48, .45], np.where((sd > 200)[..., None], [.62, .66, .42], [.92, .84, .66])))
a.imshow(ls.shade_rgb(c, H, vert_exag=.6, dx=4, dy=4, blend_mode='overlay'), extent=(X0, X1, Z1, Z0)); a.plot(way[:, 0], way[:, 1], 'k', lw=.6); plt.tight_layout(); plt.savefig('H.png', dpi=75)
