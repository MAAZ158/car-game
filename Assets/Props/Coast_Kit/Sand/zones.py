# which sand lies where, and low mounds in the loose sand -> Data/beach_5.json (kind), beach_6.json (height change); zones.npz for the preview
import numpy as np, json
from scipy.ndimage import map_coordinates
C = '/home/claude/coast/'; H = np.load(C + 'H.npy'); rock = np.load(C + 'rock.npy'); sd = np.load(C + 'sd.npy'); wd = np.load(C + 'wd.npy'); bl = np.load(C + 'blend.npy'); ny, nx = H.shape; Z, X = np.mgrid[0:ny, 0:nx] * 4.
m = np.array([list(r) for r in json.load(open('/home/claude/car-game/Assets/City/Map/Data/beach_3.json'))['rows']])
def noise(s, seed, oct=3, sx=1):
    r = np.random.default_rng(seed); out = 0; a = 1; t = 0
    for o in range(oct): q = s / 2 ** o; g = r.normal(size=(int(ny * 4 / q) + 5, int(nx * 4 / (q * sx)) + 5)); out = out + a * map_coordinates(g, [Z / q + 1, X / (q * sx) + 1], order=3); t += a; a *= .5
    return out / t
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
sand = np.isin(m, ['s', 'w', 'g']) & (bl < .9) & (H > -1.2); grass = (m == 'g')
# driven ground: widest where cars spread out, never an even width; tongues of loose sand reach in, pressed patches lie outside it
firm = 1 - ss(0, 1, (wd - 17 - 15 * noise(150, 1, 2, 1.6) - 9 * noise(38, 2, 3)) / 16); firm = np.maximum(firm, ss(.9, 1.5, noise(70, 3, 3, 2.2)) * (wd < 120)); firm += .30 * np.random.default_rng(4).uniform(-1, 1, H.shape)
wet = (H < 2.05 + .55 * noise(60, 5, 3, 1.5) + .22 * np.random.default_rng(6).uniform(-1, 1, H.shape)) & (rock < .4) & (sd < 62)
k = np.full(H.shape, '.'); k[sand] = 'l'; k[sand & (firm > .5)] = 'f'; k[sand & wet] = 'w'
loosegrass = grass & ~((sd < 178 + 24 * noise(60, 7, 3)) & (noise(44, 8, 3) > -.5)) ; k[loosegrass & (k != 'w') & (firm < .5)] = '.'   # the meadow stays, its edge frays into the sand
way = (wd < 24) & (k != '.'); k[way & (k == 'l')] = np.where(np.random.default_rng(9).random(int((way & (k == 'l')).sum())) < .0, 'l', k[way & (k == 'l')])
d = (.55 * np.maximum(noise(34, 11, 3, .55), -.6) + .30 * noise(15, 12, 2, .7)) * ss(23, 46, wd) * ss(40, 75, sd) * (k == 'l') + .10 * noise(20, 13, 2) * ss(21, 30, wd) * (k == 'f'); d = np.clip(d, -.75, 1.1)
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'; q = np.clip(np.round((d + .8) / .03), 0, 63).astype(int); zero = round(.8 / .03)
for n, o in (('5', {'rows': [''.join(r) for r in k]}), ('6', {'low': -.8, 'unit': .03, 'rows': [''.join(A[v] for v in r) for r in q]})):
    s = json.dumps(o, separators=(',', ':')); assert len(s) < 199000; open('/home/claude/car-game/Assets/City/Map/Data/beach_%s.json' % n, 'w').write(s); print(n, len(s))
np.savez('zones.npz', k=k, d=d); import collections; print(collections.Counter(k.ravel()), d.min(), d.max()); w = [(k[:, i] == 'f').sum() * 4 for i in range(150, 820, 60)]; print('firm width along the way', w)
