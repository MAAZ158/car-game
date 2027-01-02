# Sand for Yuhi Beach, computed grain by grain: loose (wind ripples), firm (driven, pressed), wet. Each: colour, normal, roughness; all tile. Ruts with soft edges, tyre print, shells.
import numpy as np, math
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter as Gf, map_coordinates
n = 1024; yy, xx = np.mgrid[0:n, 0:n]; G = lambda a, s: Gf(a, s, mode='wrap'); ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
def tn(cells, seed, oct=5, ay=1):
    r = np.random.default_rng(seed); out = np.zeros((n, n)); a = 1; t = 0
    for o in range(oct):
        cx, cy = int(cells * 2 ** o), max(1, int(cells * ay * 2 ** o)); g = r.normal(size=(cy, cx)); out += a * map_coordinates(g, [yy / n * cy, xx / n * cx], order=3, mode='grid-wrap'); t += a; a *= .5
    return out / t
PAL = np.array([(.80, .69, .52), (.86, .76, .60), (.73, .60, .43), (.91, .84, .71), (.66, .52, .37), (.83, .66, .46), (.94, .91, .84), (.45, .37, .30), (.25, .22, .20), (.70, .45, .32)]); PW = np.array([.25, .22, .15, .13, .07, .08, .05, .025, .013, .012])
def grains(count, seed, r0, r1, dens=None):  # every grain its own place, size, colour, brightness
    r = np.random.default_rng(seed); p = r.random((count, 2)) * n
    if dens is not None: p = p[r.random(len(p)) < dens[p[:, 1].astype(int) % n, p[:, 0].astype(int) % n]]
    rad = r.uniform(r0, r1, len(p)); col = PAL[r.choice(len(PAL), len(p), p=PW / PW.sum())] * r.uniform(.86, 1.12, (len(p), 1)); q = np.concatenate([p + [i * n, j * n] for i in (-1, 0, 1) for j in (-1, 0, 1)]); k = np.tile(np.arange(len(p)), 9); m = ((q > -12) & (q < n + 12)).all(1); q, k = q[m], k[m]
    d, i = cKDTree(q).query(np.stack([xx.ravel(), yy.ravel()], 1), k=1); k = k[i]; dome = np.sqrt(np.clip(1 - (d / rad[k]) ** 2, 0, 1)) * rad[k]; return col[k].reshape(n, n, 3), dome.reshape(n, n), (d < rad[k]).reshape(n, n)
def normal(h, k): gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; l = np.sqrt(gx ** 2 + gy ** 2 + 1); return np.stack([-gx / l, gy / l, 1 / l], -1) * .5 + .5
def save(a, name): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('uint8')).save('tex/' + name + '.png')
fine = grains(300000, 1, 1.0, 1.9); mid = grains(26000, 2, 1.6, 3.0, np.clip(.55 + .8 * tn(5, 3, 4), .05, 1)); big = grains(1500, 4, 2.6, 5.2, np.clip(.4 + 1.3 * tn(3, 5, 3), 0, 1))
def build(name, macro, tone, press, wet, coarse):
    # macro = height in pixels; press 0..1 flattens grains; coarse = more big grains in the hollows
    col, h, _ = fine; c = col.copy(); h = h * (1 - .55 * press); pr = (np.zeros((n, n)) + press)[..., None]; c = c * (1 - .25 * pr) + c.mean((0, 1)) * .25 * pr
    for (cc, hh, mm), lim in ((mid, .0), (big, .12)):
        on = mm & (coarse > lim); c = np.where(on[..., None], cc, c); h = np.where(on, np.maximum(h, hh * (1 - .3 * press)), h)
    H = macro + h * .8; low = G(H, 1.3); ao = np.clip(1 + (h - G(h, 2.2)) * .22, .62, 1.12) * np.clip(1 + (macro - G(macro, 26)) * .020, .80, 1.10)
    t = tone[..., None]; c = c * (1 + .10 * t) * np.array([1, 1, 1]) * (1 + np.array([.03, 0, -.05]) * t); c = c * ao[..., None]; c = c * (.93 if name != 'Sand_Firm' else .875)
    if wet: c = c ** 1.28 * np.array([.60, .585, .57]); c = c * .7 + G(c.mean(-1), 1)[..., None] * np.array([1.05, .98, .88]) * .3
    # nothing may stand out when the tile repeats: take the slow brightness out
    lum = c.mean(-1); c = c * (lum.mean() / G(lum, 90))[..., None] ** .8
    save(c, name); save(normal(macro * .55 + G(h, .6) * (.55 if not wet else .28), .75), name + '_Normal'); r = (.86 - .05 * (h > 1.2) + .05 * tn(6, 30, 4)) if not wet else .40 + .16 * np.clip(tn(4, 31, 4) + .3, 0, 1) + .05 * (h > 1.2); save(r, name + '_Rough'); print(name, c.mean((0, 1)).round(3), 'rough', round(float(r.mean()), 2))
# loose: ripples of uneven length that fork and fade, crest sharp on the lee side; small pits; coarse grains lie in the troughs
w = tn(2, 11, 4) * 88 + tn(6, 12, 4) * 20; ph = (yy + .25 * 0 * xx + w) / n * 2 * math.pi * 17; saw = np.sin(ph + .55 * np.sin(ph)); amp = np.clip(.75 + 1.1 * tn(3, 13, 3), .08, 1.5); rip = saw * amp * 4.2; pits = np.zeros((n, n)); r = np.random.default_rng(8)
for _ in range(120):
    x, y, s = r.random() * n, r.random() * n, r.uniform(4, 13); dx = (xx - x + n / 2) % n - n / 2; dy = (yy - y + n / 2) % n - n / 2; e = (dx * dx + dy * dy) / s ** 2; pits += (-np.exp(-e) + .45 * np.exp(-(np.sqrt(e) - 1.5) ** 2 * 4)) * s * .30
build('Sand_Loose', rip + pits + 3 * tn(5, 14, 4), np.clip(saw * amp * .35 + .9 * tn(3, 15, 4), -1.3, 1.3), 0, False, np.clip(.25 - saw * amp * .3 + .4 * tn(6, 16, 3), 0, 1))
# firm: pressed plates with small cracks and crumbs, scraped streaks, loose grains drifted over it in places
d = cKDTree(np.concatenate([np.random.default_rng(21).random((90, 2)) + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)])).query(np.stack([((xx + tn(8, 22, 3) * 26) / n).ravel(), ((yy + tn(8, 23, 3) * 26) / n).ravel()], 1), k=2)[0].reshape(n, n, 2); crack = np.exp(-((d[..., 1] - d[..., 0]) / .0035) ** 2) * ss(.1, .6, tn(4, 24, 4) + .1); drift = ss(-.05, .5, tn(4, 25, 5)); mac = 3.2 * tn(7, 26, 5) + 1.6 * tn(18, 27, 4) - 2.2 * crack + 2.5 * drift
build('Sand_Firm', mac, np.clip(.9 * tn(3, 28, 5) + .5 * drift - .3, -1.4, 1.2), .75 - .6 * drift, False, drift * .5 - .02)
# wet: nearly smooth, rill marks of water running off, few pits
rill = np.abs(tn(5, 41, 5, .35)); build('Sand_Wet', 2.2 * tn(4, 42, 4) - 2.0 * np.exp(-(rill / .05) ** 2) * ss(0, .5, tn(3, 43, 3) + .2), .6 * tn(4, 44, 4), .9, True, np.zeros((n, n)) + .02)
# ruts: two-colour relief with soft, ragged ends on all four sides; u along the way. Normal carries the tread, edges pushed up and crumbling
def rut(name, seed, tracks):
    r = np.random.default_rng(seed); h2, w2 = 512, 1024; Y, X = np.mgrid[0:h2, 0:w2].astype(float); Hh = np.zeros((h2, w2)); A = np.zeros((h2, w2)); nz = tn(6, seed + 1, 5)[:h2, :w2]; nf = tn(26, seed + 2, 4)[:h2, :w2]; x = X / w2
    for (y0, bend, fade, deep, blocks) in tracks:
        c = y0 + bend * np.sin(x * math.pi * 2 * .5 + seed + y0) + 5 * np.sin(x * 9 + y0); t = (Y - c) / 29; f = np.clip(np.sin(x * math.pi) * 2.2, 0, 1) * np.clip(.80 + .55 * fade * np.sin(x * 7 + y0) + .35 * nz, 0, 1); inside = 1 - ss(.72, 1.0, abs(t) + .10 * nf); tread = np.clip(np.sin((X + 9 * abs(t) * 2) / w2 * 2 * math.pi * blocks) * 3, -1, 1) * (abs(t) < .68) * (abs(abs(t) - .33) > .05); rim = np.exp(-((abs(t) - 1.12 - .12 * nf) / .17) ** 2) * (1 + .9 * nf)
        Hh = Hh * (1 - inside * f * .8) + f * deep * 1.5 * (-5.5 * inside + 1.5 * tread * inside + 4.2 * rim); A = np.maximum(A, f * np.clip(inside * .85 + rim * .8, 0, 1))
    A *= ss(0, .14, x) * ss(1, .86, x) * ss(0, .1, Y / h2) * ss(1, .9, Y / h2); base = np.array(Image.open('tex/Sand_Firm.png')).astype(float)[:h2, :w2] / 255; crumbs = np.array(Image.open('tex/Sand_Loose.png')).astype(float)[:h2, :w2] / 255; up = np.clip(Hh / 4, 0, 1)[..., None]; c = base * .94 * (1 - up) + crumbs * up * 1.04; c = c * (1 + np.clip(Hh, -7, 6) * .034)[..., None] * np.array([1, .99, .975]); gn = np.array(Image.open('tex/Sand_Firm_Normal.png')).astype(float)[:h2, :w2] / 255 - .5
    Hh = Gf(Hh, 1.1); gx = np.gradient(Hh, axis=1) * .55; gy = np.gradient(Hh, axis=0) * .55; N = np.stack([-gx + gn[..., 0] * 1.3, gy + gn[..., 1] * 1.3, np.ones_like(gx)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); save(np.concatenate([c, A[..., None]], -1), name); save(N * .5 + .5, name + '_Normal')
rut('Sand_Rut_A', 51, [(150, 14, .3, 1, 46), (352, 14, .3, 1, 46)]); rut('Sand_Rut_B', 52, [(120, -22, .5, .8, 52), (322, -22, .5, .8, 52), (205, 30, .6, .65, 40), (407, 30, .6, .65, 40)]); rut('Sand_Rut_C', 53, [(170, 55, .7, .55, 60), (345, 62, .7, .55, 60), (256, -30, .8, .4, 44)])
# print behind a moving car: relief painted in (a decal has no normal map), light from above left; borders ragged
m = 512; u = np.linspace(-1.25, 1.25, m)[None] * np.ones((m, 1)); v = np.linspace(0, 1, m)[:, None] * np.ones((1, m)); k = np.random.default_rng(3); def_ = Gf(k.normal(size=(m, m)), 3); def_ /= def_.std(); nf = def_ * .05; t = abs(u) + nf; ins = 1 - ss(.70, .92, t); tread = np.clip(np.sin((v * 8 + abs(u) * .9) * 2 * math.pi) * 2.5, -1, 1) * (t < .66) * (abs(t - .33) > .04); rim = np.exp(-((t - 1.02) / .10) ** 2); Hh = Gf(-2.6 * ins + .8 * tread + 2.2 * rim + def_ * .12, 1.2); sh = np.clip(-(np.gradient(Hh, axis=1) + np.gradient(Hh, axis=0) * .7) * 1.6, -1, 1); al = np.clip(.34 * ins + abs(sh) * .55 + rim * .30, 0, .85) * (1 - ss(1.08, 1.22, t)); dark = np.array([.34, .255, .165]); light = np.array([.95, .86, .70]); tt = np.clip(.18 + sh * .8 + rim * .5 - .1 * tread, 0, 1)[..., None]; save(np.concatenate([dark * (1 - tt) + light * tt, al[..., None]], -1), 'Sand_Print')
save(np.full((64, 64), .86), 'Sand_Rut_Rough')

# little picture for shells, pebbles, weed: 4 x 2 fields
b = np.zeros((256, 512, 3)); g = np.random.default_rng(6); nn = Gf(g.normal(size=(256, 512)), 1.1); nn /= nn.std()
for i, c in enumerate([(.90, .85, .77), (.86, .70, .60), (.93, .91, .86), (.42, .39, .36), (.55, .46, .38), (.68, .64, .58), (.24, .22, .21), (.24, .20, .10)]): y, x = i // 4 * 128, i % 4 * 128; b[y:y + 128, x:x + 128] = np.array(c) * (1 + .09 * nn[y:y + 128, x:x + 128, None] + (.10 * np.sin(np.arange(128) / 128 * 2 * math.pi * 11)[None, :, None] if i < 3 else 0))
save(b, 'Beach_Bits')
