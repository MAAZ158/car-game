# Pictures for the coast, all computed: rock with bedding and weathering, needle sprays, bark, foam, caustics, tracks
import numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter, map_coordinates
rng = np.random.default_rng(5)
def tn(n, cells, seed, oct=5, ay=1):  # noise that tiles
    r = np.random.default_rng(seed); out = np.zeros((n, n)); a = 1; t = 0
    for o in range(oct):
        cx, cy = cells * 2 ** o, max(1, int(cells * ay * 2 ** o)); g = r.normal(size=(cy, cx)); yy, xx = np.mgrid[0:n, 0:n]
        out += a * map_coordinates(g, [yy / n * cy, xx / n * cx], order=3, mode='grid-wrap'); t += a; a *= .5
    return out / t
def worley(n, k, seed, sx=1, sy=1):
    r = np.random.default_rng(seed); p = r.random((k, 2)); P = np.concatenate([p + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]); from scipy.spatial import cKDTree
    yy, xx = np.mgrid[0:n, 0:n] / n; d, _ = cKDTree(P * [sx, sy]).query(np.stack([xx.ravel() * sx, yy.ravel() * sy], 1), k=2); return d[:, 0].reshape(n, n), d[:, 1].reshape(n, n)
def save(a, name): Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).save('tex/' + name + '.png')
def normal(h, k):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; l = np.sqrt(gx ** 2 + gy ** 2 + 1); return np.stack([-gx / l, gy / l, 1 / l], -1) * .5 + .5
mix = lambda a, b, t: np.array(a) * (1 - t[..., None]) + np.array(b) * t[..., None]; n = 1024
yy, xx = np.mgrid[0:n, 0:n]
# bedding: thin layers of different hardness, a little wavy; upright joints that stop at some layers; grain
warp = tn(n, 2, 1, 4) * 30; lay = np.zeros((n, n)); r = np.random.default_rng(6); L = np.sort(np.concatenate([[0], r.random(20)])); yw = ((yy + warp) / n) % 1; idx = np.searchsorted(L, yw) - 1; hard = r.random(21); top_ = np.append(L[1:], 1)[idx]; dist = np.minimum(yw - L[idx], top_ - yw)
bed = hard[idx]; seam = np.exp(-(dist / .003) ** 2) * np.clip(tn(n, 4, 13, 4, 3) * 2 + .45, .12, 1); jx = (xx + tn(n, 3, 2, 4) * 70 + yy * .22 * 0) / n; ncol = 5 + (hard[idx] * 9).astype(int); off = r.random(21)[idx]; cellx = ((jx * ncol + off) % 1); joint = np.exp(-(np.minimum(cellx, 1 - cellx) / ncol / .003) ** 2) * np.clip(tn(n, 5, 3, 4) * 3 - .5, 0, 1)
tone = np.random.default_rng(9).random((21, 20))[idx, ((jx * ncol + off).astype(int)) % 20]
fine = tn(n, 24, 4, 6, 1.6); big = tn(n, 2, 5, 3); h = .5 + .22 * (bed - .5) + .12 * (tone - .5) + .13 * fine - .30 * np.maximum(seam * .8, joint * .6); h = gaussian_filter(h, .8, mode='wrap'); cav = np.clip((gaussian_filter(h, 9, mode='wrap') - h) * 5, 0, 1); edge = np.clip((h - gaussian_filter(h, 5, mode='wrap')) * 6, 0, 1)
c = mix((.335, .315, .29), (.50, .468, .415), np.clip(.15 + .45 * bed + .3 * tone + .3 * big, 0, 1)); c = mix(c, (.43, .345, .255), np.clip(tn(n, 3, 8, 5, .5) * 1.1 - .35, 0, .4)); c = c * (1 + .30 * fine[..., None]); c = mix(c, (.62, .59, .52), edge * .45); c = mix(c, (.15, .14, .125), np.clip(cav * 1.2 - .1, 0, .8))
c = mix(c, (.33, .36, .22), np.clip(tn(n, 7, 12, 6) * 1.5 - .95, 0, .35)); save(c, 'Coast_Rock'); save(normal(h, 11), 'Coast_Rock_Normal'); save(np.clip(.78 - .1 * edge + .1 * cav, 0, 1), 'Coast_Rock_Rough')
w = c * .46 * np.array([.9, .98, 1.0]); w = mix(w, (.10, .125, .065), np.clip(tn(n, 8, 15, 5) * 1.3 - .35, 0, .6)); w = mix(w, (.42, .41, .37), np.clip(worley(n, 2600, 21)[0] < .004, 0, 1) * np.clip(tn(n, 5, 22, 3) * 2, 0, .5)); save(w, 'Coast_Rock_Wet'); save(np.clip(.36 + .2 * fine, .2, .7), 'Coast_Rock_Wet_Rough')
# black pine bark: plates, grey-brown
n = 512; d1, d2 = worley(n, 60, 31, 1, .42); pl = np.clip((d2 - d1) * 24, 0, 1); f = tn(n, 8, 32, 5); h = pl * .7 + .25 * f; c = mix((.15, .125, .11), (.42, .345, .29), np.clip(pl * .95 + .3 * f, 0, 1)); c = mix(c, (.45, .42, .37), np.clip(tn(n, 5, 33, 3) - .1, 0, .5) * pl); save(c, 'Coast_Bark'); save(normal(h, 7), 'Coast_Bark_Normal')
# needle sprays: 2 x 2 cells, each a twig with bundles of thin needles
n = 2048; im = Image.new('RGBA', (n, n), (38, 58, 34, 0)); dr = ImageDraw.Draw(im)
for cell in range(4):
    ox, oy = (cell % 2) * n // 2, (cell // 2) * n // 2; r = np.random.default_rng(50 + cell)
    tips = []
    for b in range(26):
        a = -math.pi / 2 + np.clip(r.normal(0, .95), -1.7, 1.7); L = r.uniform(.12, .62) * n / 2; x, y = ox + n / 4 + L * math.cos(a) * .72, oy + n * .42 + L * math.sin(a) * .9; tips.append((x, y, a)); dr.line([(ox + n / 4, oy + n * .485), ((ox + n / 4 + x) / 2 + r.normal(0, 9), (oy + n * .485 + y) / 2 + 12), (x, y)], fill=(70, 55, 42, 255), width=7)
    tips.sort(key=lambda t: t[1])
    for lay in range(3):
        for x, y, a in tips:
            for k in range(62):
                t = a + r.normal(0, .95); L = r.uniform(80, 135); x0, y0 = x + r.normal(0, 8), y + r.normal(0, 8); x1, y1 = x0 + L * math.cos(t), y0 + L * math.sin(t); x1 = min(max(x1, ox + 8), ox + n / 2 - 8); y1 = min(max(y1, oy + 8), oy + n / 2 - 8)
                v = r.uniform(.75, 1.2) * (.82 + .24 * lay); col = np.array([(74, 98, 50), (58, 86, 48), (96, 112, 58), (46, 74, 46)][r.integers(4)]) * v; dr.line([(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2 - 3), (x1, y1)], fill=tuple(int(q) for q in col) + (255,), width=4)
im = im.resize((1024, 1024), Image.LANCZOS); a = np.array(im).astype(float); al = a[..., 3:] / 255; rgb = np.stack([gaussian_filter(a[..., i] * al[..., 0], 6) / np.maximum(gaussian_filter(al[..., 0], 6), .02) for i in range(3)], -1); a[..., :3] = np.where(al > .5, a[..., :3], np.clip(rgb, 20, 255)); Image.fromarray(a.astype('uint8')).save('tex/Coast_Needles.png')
# foam: lace = edges of cells of several sizes, torn by noise
def lace(n, ks, seed, ay=1, warp=18):
    o = np.zeros((n, n)); wx, wy = tn(n, 4, seed + 90, 4) * warp, tn(n, 4, seed + 91, 4) * warp; yy, xx = np.mgrid[0:n, 0:n]
    for i, (k, w, g) in enumerate(ks): a, b = worley(n, k, seed + i, 1, ay); e = np.clip(1 - (b - a) * w, 0, 1) ** 1.6; o = np.maximum(o, g * map_coordinates(e, [(yy + wy) % n, (xx + wx) % n], order=1, mode='grid-wrap'))
    return o
def white(a, name, col=(.97, .985, .98)): Image.fromarray((np.concatenate([np.broadcast_to(col, a.shape + (3,)), np.clip(a, 0, 1)[..., None]], -1) * 255).astype('uint8')).save('tex/' + name + '.png')
n = 1024; v = np.linspace(0, 1, n)[:, None] * np.ones((1, n)); L = lace(n, [(110, 24, 1), (380, 36, .8), (1300, 56, .55)], 61); no = tn(n, 4, 70, 5)
# swash: top = sea side, bottom = its front on the sand: bright lip, lace behind, thin towards the sea
front = .93 + .035 * tn(n, 5, 71, 4)[:1] ; lip = np.exp(-((v - front) / .018) ** 2) * (.8 + .5 * no) + np.exp(-((v - front + .035) / .05) ** 2) * .55; body = L * np.clip((v - .08) / .5, 0, 1) ** 1.3 * (v < front); white(np.clip(lip + body * (1.0 + .5 * no), 0, 1) * (v < front + .03), 'Foam_Swash')
c = np.exp(-((v - .55 - .06 * tn(n, 6, 72, 4)) / (.13 + .05 * no)) ** 2); white(np.clip(c * (1.0 + .5 * no) * (.45 + .8 * lace(n, [(260, 20, 1), (900, 34, .8)], 80)) + c ** 6 * .55, 0, 1), 'Foam_Crest')
white(np.clip(lace(n, [(70, 20, 1), (300, 34, .7)], 85) * np.clip(.55 + 1.1 * tn(n, 3, 73, 4), 0, 1), 0, 1) * .85, 'Foam_Old')
ca = lace(n, [(70, 17, 1), (170, 24, .7)], 95, 1, 40) ** 1.7; white(ca, 'Coast_Caustic', (.86, 1, .96))
g = np.clip(np.sin(v * math.pi), 0, 1) ** .6; white(g * (.75 + .12 * no), 'Wet_Sheen', (.33, .29, .235))
# tyre: two edges pressed up, tread between; runs along v
u = np.linspace(-1, 1, 256)[None] * np.ones((256, 1)); vv = np.linspace(0, 1, 256)[:, None] * np.ones((1, 256)); tread = (np.sin(vv * 2 * math.pi * 8 + np.abs(u) * 5) > .1) * (np.abs(u) < .62); al = np.clip((.72 - np.abs(u)) * 8, 0, 1) * (.34 + .18 * tread); rim = np.exp(-((np.abs(u) - .78) / .07) ** 2) * .5
col = np.where((rim > al)[..., None], (.93, .85, .68), (.34, .27, .19)); Image.fromarray((np.concatenate([col, np.maximum(al, rim)[..., None]], -1) * 255).astype('uint8')).save('tex/Sand_Track.png')
e = np.exp(-((u / .33) ** 2 + ((vv - .32) / .2) ** 2) ** 2) + np.exp(-((u / .26) ** 2 + ((vv - .74) / .13) ** 2) ** 2); Image.fromarray((np.concatenate([np.broadcast_to((.36, .29, .2), (256, 256, 3)), np.clip(e * .6, 0, 1)[..., None]], -1) * 255).astype('uint8')).save('tex/Sand_Foot.png')
# ripples of dry sand, for the preview and the smooth parts
n = 1024; r = np.sin((yy[:n, :n] + tn(n, 3, 41, 4) * 60) / n * 2 * math.pi * 26) * .5 + .5; gr = np.random.default_rng(2).random((n, n)); s = mix((.80, .70, .53), (.90, .81, .645), np.clip(r * .45 + .3 + .35 * tn(n, 5, 42, 4), 0, 1)) * (.94 + .1 * gr[..., None]); save(s, 'Coast_Sand'); save(normal(gaussian_filter(r + .15 * gr, 1.5, mode='wrap'), 5), 'Coast_Sand_Normal')
blades = Image.new('RGBA', (1024, 1024), (120, 128, 78, 0)); dr = ImageDraw.Draw(blades); r = np.random.default_rng(8)
for k in range(230):
    x = 512 + r.normal(0, 130); a = (x - 512) / 420 + r.normal(0, .25); L = r.uniform(420, 930); pts = [(x + math.sin(a * t) * L * t, 1020 - L * t * math.cos(a * t * .9)) for t in np.linspace(0, 1, 9)]; cc = [(140, 146, 92), (168, 160, 108), (112, 128, 82), (186, 174, 122)][r.integers(4)]
    for i in range(8): dr.line([pts[i], pts[i + 1]], fill=tuple(int(q * (.72 + .05 * i)) for q in cc) + (255,), width=max(2, 9 - i))
blades.resize((512, 512), Image.LANCZOS).save('tex/Beach_Grass.png'); Image.new('RGB', (64, 64), (184,) * 3).save('tex/Coast_Leaf_Rough.png')

# weathered vermilion and dark timber: upright grain, chips, salt bloom, darker foot comes from the second material
n = 512; gr = tn(n, 20, 61, 5, .12); g2 = tn(n, 5, 62, 5); chip = np.clip((tn(n, 12, 63, 6, .35) - .32) * 6, 0, 1); c = mix((.52, .115, .06), (.66, .19, .095), np.clip(.5 + .6 * gr, 0, 1)); c = c * (1 + .18 * g2[..., None]); c = mix(c, (.34, .27, .22), chip * .8); c = mix(c, (.72, .60, .52), np.clip(g2 - .35, 0, .3)); save(c, 'Coast_Red'); save(np.clip(.58 + .25 * chip, 0, 1), 'Coast_Red_Rough')
c = mix((.085, .08, .078), (.20, .185, .17), np.clip(.5 + .7 * gr, 0, 1)); c = mix(c, (.33, .35, .30), np.clip(g2 - .2, 0, .35)); save(c, 'Coast_Dark')
