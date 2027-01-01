# -> Data/beach_1.json, _2 (heights every 4 studs), beach_3 (what the ground is made of), beach_4 (things, shoreline, way)
import numpy as np, json, math
D = '/home/claude/car-game/Assets/City/Map/Data/'; H = np.load('H.npy'); rock = np.load('rock.npy'); sd = np.load('sd.npy'); wd = np.load('wd.npy'); bl = np.load('blend.npy'); J = json.load(open('items.json')); W = json.load(open('way.json'))['way']
for w in W:
    j, i = int(round((w[1] - 3978) / 4)), int(round((w[0] + 4750) / 4)); w[2] = round(float(w[2] * (1 - bl[j, i]) + H[j, i] * bl[j, i]), 2)
C = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'; low = -40; q = np.clip(np.round((H - low) / .03), 0, 4095).astype(int); ny, nx = H.shape
rows = [''.join(C[v // 64] + C[v % 64] for v in r) for r in q]; h = ny // 2
def dump(n, o): s = json.dumps(o, separators=(',', ':')); open(D + n, 'w').write(s); print(n, len(s)); assert len(s) < 199000
base = dict(x0=-4750, z0=3978, step=4, low=low, unit=.03)
dump('beach_1.json', dict(base, rows=rows[:h])); dump('beach_2.json', dict(base, rows=rows[h:]))
gx, gz = np.gradient(H, 4); st = np.hypot(gx, gz); rng = np.random.default_rng(3); from scipy.ndimage import gaussian_filter; n = gaussian_filter(rng.normal(size=H.shape), 3); n /= n.std()
m = np.full(H.shape, 's'); m[(sd > 150 + 14 * n) & (rock < .4)] = 'g'; m[(sd > 120 + 14 * n) & (sd <= 150 + 14 * n) & (rock < .4) & (n > .6)] = 'g'; m[(H < 1.4 + .3 * n) & (rock < .4)] = 'w'; m[(H < -3) & (rock < .4)] = 'b'
r = rock > .42; m[r] = 'r'; m[r & (H > 11) & (st < .55 + .12 * n)] = 'm'; m[r & (H < 2.2)] = 'f'; m[(wd < 23)] = 'w'; m[bl > .97] = '.'
dump('beach_3.json', dict(rows=[''.join(a) for a in m]))
k = {}; 
for i in J['items']: k.setdefault(i[0], []).append(i[1:])
dump('beach_4.json', dict(items=k, shore=J['shore'], spray=J['spray'], way=[W[i] for i in range(0, 500, 4)] + [W[-1]])); import collections; print(collections.Counter(m.ravel()))
