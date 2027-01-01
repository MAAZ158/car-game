# Where rocks, pines, grass, driftwood, torii, spray and mist stand -> items.json
import numpy as np, json, math
H = np.load('H.npy'); rock = np.load('rock.npy'); sd = np.load('sd.npy'); wd = np.minimum(np.load('wd.npy'), np.load('rd.npy')); X0, Z0, S = -4752, 3976, 4; ny, nx = H.shape; rng = np.random.default_rng(12)
def g(A, x, z): u = min(max((x - X0) / S - .5, 0), nx - 1.001); v = min(max((z - Z0) / S - .5, 0), ny - 1.001); i, j = int(u), int(v); a, b = u - i, v - j; return float((A[j, i] * (1 - a) + A[j, i + 1] * a) * (1 - b) + (A[j + 1, i] * (1 - a) + A[j + 1, i + 1] * a) * b)
def slope(x, z, e=5): return math.hypot(g(H, x + e, z) - g(H, x - e, z), g(H, x, z + e) - g(H, x, z - e)) / (2 * e), math.degrees(math.atan2(-(g(H, x + e, z) - g(H, x - e, z)), -(g(H, x, z + e) - g(H, x, z - e))))
I = []; used = []
def add(n, x, z, y, turn, s, r, tilt=0): I.append([n, round(x, 1), round(y, 1), round(z, 1), round(turn, 1), round(s, 2), round(tilt, 1)]); used.append((x, z, r))
free = lambda x, z, r: all((x - a) ** 2 + (z - b) ** 2 > (r + c) ** 2 for a, b, c in used)
inside = lambda x, z: -4744 < x < -1010 and 4040 < z < 4744
# cliff faces where the ground is steep and rock: front (-Y = -Z) looks downhill
c = 0
for _ in range(60000):
    x, z = rng.uniform(-4740, -1030), rng.uniform(4060, 4735)
    if g(rock, x, z) < .5: continue
    st, t = slope(x, z, 8); y = g(H, x, z)
    if st < .75 or not -3 < y < 20: continue
    big = rng.random() < .55; n = 'Coast_Cliff_V1' if big else 'Coast_Cliff_V2'; s = rng.uniform(.5, .82); r = (24 if big else 17) * s
    if not free(x, z, r) or g(wd, x, z) < 24 + 14 * s: continue
    base = min(g(H, x + math.sin(math.radians(t)) * k, z + math.cos(math.radians(t)) * k) for k in (0, 8, 14)); add(n, x, z, max(base - 2.5, -3.2), t + 180 + rng.normal(0, 9), s, r * .8); c += 1
print('cliffs', c)
# sea stacks off the headlands, smaller outwards
for cx, cz, n in ((-2950, 4605, 9), (-4560, 4620, 5), (-1190, 4722, 4)):
    k = 0
    for _ in range(3000):
        x, z = rng.normal(cx, 115), rng.normal(cz, 50); y = g(H, x, z)
        if not inside(x, z) or not -24 < y < -1.5 or not free(x, z, 26): continue
        s = rng.uniform(.45, 1.0); add('Coast_Stack_V%d' % (1 + (rng.random() < .5)), x, z, -3.4 * s - 1, rng.uniform(0, 360), s, 22 * s); k += 1
        if k == n: break
b = 0
for _ in range(40000):
    x, z = rng.uniform(-4740, -1030), rng.uniform(4080, 4735); y = g(H, x, z); q = g(rock, x, z)
    if not .12 < q or not -4 < y < 9 or g(wd, x, z) < 34: continue
    n, r = (('Coast_Slab_V1', 15), ('Coast_Boulder_V1', 8), ('Coast_Boulder_V2', 5))[int(rng.choice(3, p=[.16, .4, .44]))]; s = rng.uniform(.6, 1.35)
    if free(x, z, r * s * .8): add(n, x, z, y - 1.6 * s, rng.uniform(0, 360), s, r * s * .7); b += 1
    if b == 210: break
# a few stones alone on the sand
for x, z in ((-3980, 4214), (-3960, 4222), (-3530, 4262), (-2390, 4390), (-2372, 4398), (-2380, 4380), (-1815, 4448)): add('Coast_Boulder_V1' if rng.random() < .5 else 'Coast_Boulder_V2', x, z, g(H, x, z) - 1.2, rng.uniform(0, 360), rng.uniform(.8, 1.4), 7)
# torii on a flat rock before the middle headland, seen from both bays
tx, tz = -2705, 4532; add('Coast_Slab_V1', tx - 4, tz - 2, -4.6, -40, 1.75, 26); add('Coast_Slab_V1', tx + 15, tz + 15, -5.2, 30, 1.5, 20); I.append(['Torii', tx, 5.2, tz, -48, 1.15, 0])
# black pines: on the headlands leaning away from the sea wind, groves behind the beach in groups with gaps
P = []; cl = rng.normal(size=(60, 2)); seeds = [(rng.uniform(-4400, -1100), rng.uniform(4030, 4170)) for _ in range(26)]
def pine(x, z, edge):
    y = g(H, x, z); st, t = slope(x, z, 6)
    if y < 7 or st > .75 or g(wd, x, z) < 38 or not inside(x, z): return
    if any((x - a) ** 2 + (z - b) ** 2 < (c * (1 if edge else .9)) ** 2 for a, b, c in P) or not free(x, z, 3): return
    k = int(rng.choice([1, 2, 3], p=[.45, .2, .35] if edge else [.4, .5, .1])); s = rng.uniform(.72, 1.2); P.append((x, z, {1: 25, 2: 27, 3: 20}[k] * s)); I.append(['Coast_Pine_V%d' % k, round(x, 1), round(y - .6, 1), round(z, 1), round(float(-90 + rng.normal(0, 32)), 1), round(float(s), 2), 0])
for _ in range(9000):
    x, z = rng.uniform(-4740, -1030), rng.uniform(4060, 4700)
    if g(rock, x, z) > .6 and g(H, x, z) > 13 and len(P) < 150 and rng.random() < .25: pine(x, z, True)
h = len(P)
for _ in range(9000):
    a = seeds[rng.integers(26)]; x, z = rng.normal(a[0], 62), rng.normal(a[1], 24)
    if g(rock, x, z) < .3 and g(sd, x, z) > 105 and len(P) < h + 170: pine(x, z, False)
print('pines on rock', h, 'grove', len(P) - h)
gr = 0
for _ in range(30000):
    x, z = rng.uniform(-4740, -1030), rng.uniform(4030, 4500); q = g(rock, x, z); f = math.sin(x / 47) + math.sin(z / 23 + x / 90)
    if (g(sd, x, z) > 92 and q < .3 and f > .35 or q > .5 and g(H, x, z) > 12 and slope(x, z)[0] < .8 and f > .9) and g(wd, x, z) > 36: I.append(['Beach_Grass', round(x, 1), round(g(H, x, z) - .2, 1), round(z, 1), round(float(rng.uniform(0, 360)), 0), round(float(rng.uniform(.7, 1.5)), 2), 0]); gr += 1
    if gr == 1500: break
dr = 0
for _ in range(900):
    x, z = rng.uniform(-4400, -1350), rng.uniform(4100, 4520)
    if 58 < g(sd, x, z) < 105 and g(rock, x, z) < .1 and g(wd, x, z) > 34 and free(x, z, 30) and dr < 17: add('Driftwood_V%d' % rng.integers(1, 3), x, z, g(H, x, z) - .2, rng.uniform(0, 360), rng.uniform(.7, 1.3), 10); dr += 1
# the line of the water, every 20: x, z, direction to the sea; breaks at the headlands are marked rocky
from skimage import measure
L = max(measure.find_contours(H, 0.0), key=len); P_ = np.stack([X0 + (L[:, 1] + .5) * S, Z0 + (L[:, 0] + .5) * S], 1); P_ = P_ if P_[0, 0] < P_[-1, 0] else P_[::-1]
from scipy.ndimage import gaussian_filter1d as G1
d = np.r_[0, np.cumsum(np.hypot(*np.diff(P_, axis=0).T))]; t = np.arange(0, d[-1], 20); q = np.stack([np.interp(t, d, G1(P_[:, k], 7)) for k in (0, 1)], 1); tg = np.gradient(q, axis=0); tg /= np.hypot(*tg.T)[:, None]; n = np.stack([-tg[:, 1], tg[:, 0]], 1); n = np.stack([G1(n[:, k], 2.5) for k in (0, 1)], 1); n /= np.hypot(*n.T)[:, None]
SH = []
for (x, z), (a, b) in zip(q, n):
    if -4744 < x < -990 and z < 4746: SH.append([round(x, 1), round(z, 1), round(a, 3), round(b, 3), 1 if g(rock, x - a * 8, z - b * 8) > .35 else 0] + [round(g(H, x - a * k, z - b * k), 2) for k in (8, 16, 24, 36, 50)])
sp = [[i[1], i[3]] for i in I if i[0].startswith(('Coast_Stack', 'Coast_Cliff')) and g(H, i[1], i[3]) < 6]
json.dump({'items': I, 'shore': SH, 'spray': [[round(a, 1), round(b, 1)] for a, b in sp]}, open('items.json', 'w'))
import collections; print(collections.Counter(i[0] for i in I)); print('shore nodes', len(SH), 'rocky', sum(s[4] for s in SH), 'spray', len(sp), SH[40])
