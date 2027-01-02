# Pictures for Shinbaya's streets. Road_Wear: one picture (colour with alpha, normal, roughness, metalness) with patches, cracks, tyre lanes, manholes, grates, stains, puddles, worn paint.
# Street_Pavers, Street_Tactile: two paving pictures that repeat (MaterialVariants).
import numpy as np, math, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import map_coordinates, gaussian_filter as G, distance_transform_edt as DT
S = 2048
def tn(h, w, c, seed, o=5, ax=1):
    r = np.random.default_rng(seed); yy, xx = np.mgrid[0:h, 0:w]; out = 0; a = 1; t = 0
    for k in range(o): cy = max(1, int(c * 2 ** k)); cx = max(1, int(c * ax * w / h * 2 ** k)); g = r.normal(size=(cy, cx)); out = out + a * map_coordinates(g, [yy / h * cy, xx / w * cx], order=1 if k > 3 else 3, mode='grid-wrap'); t += a; a *= .55
    return out / t
def grain(h, w, seed, size=1.0):  # stones in the asphalt
    r = np.random.default_rng(seed); g = G(r.normal(size=(h, w)), size, mode='wrap'); return g / g.std()
def nrm(h, k): gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; l = np.sqrt(gx ** 2 + gy ** 2 + 1); return np.stack([-gx / l, gy / l, 1 / l], -1) * .5 + .5
C = np.zeros((S, S, 3)) + .07; A = np.zeros((S, S)); N = np.zeros((S, S, 3)) + [.5, .5, 1]; R = np.zeros((S, S)) + .8; ME = np.zeros((S, S)); CELL = {}
def put(key, x, y, c, a, h=None, k=1, r=.8, m=0):
    hh, w = a.shape; C[y:y + hh, x:x + w] = c; A[y:y + hh, x:x + w] = a; R[y:y + hh, x:x + w] = r; ME[y:y + hh, x:x + w] = m; CELL[key] = [x, y, w, hh]
    if h is not None: N[y:y + hh, x:x + w] = nrm(h, k)
def edge(h, w): yy, xx = np.mgrid[0:h, 0:w]; return np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)).astype(float)
def rgb(v, t=(1, .99, .97)): return np.clip(v, 0, 1)[..., None] * np.array(t)
# patches: newer asphalt with a sealed saw cut
for i, (w, h, x, y, lum) in enumerate([(384, 512, 0, 0, .080), (512, 384, 384, 0, .120), (384, 384, 384, 384, .024)]):
    g = grain(h, w, i, 1.1); e = edge(h, w) + 5 * tn(h, w, 5, 20 + i); b = tn(h, w, 3, 30 + i); a = np.clip((e - 8) / 5, 0, 1); seal = np.exp(-((e - 20) / 7) ** 2); c = lum * (1 + .20 * g + .22 * b); c = c * (1 - .72 * seal); put('patch%d' % i, x, y, rgb(c), a, g * .25 - seal * 1.5 + np.clip(e / 24, 0, 1), 1.0, .78 - .36 * seal)
# trench: long strip
h, w = 1024, 224; g = grain(h, w, 9, 1.1); e = edge(h, w) + 4 * tn(h, w, 9, 29); seal = np.exp(-((e - 16) / 6) ** 2); c = .095 * (1 + .2 * g + .25 * tn(h, w, 6, 39)) * (1 - .7 * seal); put('trench', 896, 0, rgb(c), np.clip((e - 7) / 5, 0, 1), g * .25 - seal * 1.4, 1, .78 - .34 * seal)
# tyre lane: soft, darker and smoother, runs out at all ends
h, w = 1024, 192; yy, xx = np.mgrid[0:h, 0:w]; f = np.exp(-((xx / w - .5) / .22) ** 2) * np.clip(np.minimum(yy, h - 1 - yy) / 260, 0, 1) ** .8; f = np.clip((f - .03), 0, 1) * (1 + .35 * tn(h, w, 7, 41)); gr = grain(h, w, 42, .9); put('lane', 1120, 0, rgb(.014 * (1 + .2 * gr)), np.clip(f * (.78 + .12 * gr), 0, .85), gr * .15, 1, .30)
# cracks: walks that fork
def crack(h, w, seed, n, seal):
    r = np.random.default_rng(seed); im = Image.new('L', (w * 2, h * 2), 0); d = ImageDraw.Draw(im)
    def walk(x, y, a, L, t):
        for _ in range(int(L / 9)):
            a += r.normal() * .33 + (.10 * (math.pi / 2 - a) if t > 2.6 else 0); x2, y2 = x + math.cos(a) * 9, y + math.sin(a) * 9
            if not (24 < x2 < w * 2 - 24 and 24 < y2 < h * 2 - 24): break
            d.line([(x, y), (x2, y2)], fill=255, width=max(1, int(t * r.uniform(.7, 1.3)))); x, y = x2, y2; t *= .992
            if r.random() < .034 and t > 1.6: walk(x, y, a + r.choice([-1, 1]) * r.uniform(.6, 1.3), L * .4, t * .7)
    for _ in range(n): walk(r.uniform(.15, .85) * w * 2, 30, math.pi / 2 + r.normal() * .2, h * 2.1, 5 if not seal else 4)
    c = np.asarray(im.resize((w, h), Image.LANCZOS)).astype(float) / 255; return c
for i, (x, y, w, h, n) in enumerate([(1312, 0, 352, 640, 2), (1664, 0, 384, 640, 3)]):
    c = crack(h, w, 5 + i * 3, n, False); soft = G(c, 3.5); put('crack%d' % i, x, y, rgb(np.full((h, w), .007)), np.clip(c * 1.05 + soft * .55, 0, .95), -G(c, .8) * 2, 1.6, .9)
im = Image.new('L', (768, 768), 0); d_ = ImageDraw.Draw(im); q_ = np.random.default_rng(12)
for x0, y0, a0 in ((120, 30, 1.2), (600, 40, 1.9), (40, 420, .1)):  # cracks filled with shiny tar: three calm lines
    x_, y_ = x0, y0
    for _ in range(90): a0 += q_.normal() * .16; x2, y2 = x_ + math.cos(a0) * 9, y_ + math.sin(a0) * 9; ok = 20 < x2 < 748 and 20 < y2 < 748; d_.line([(x_, y_), (x2, y2)], fill=255, width=int(q_.uniform(15, 20))) if ok else None; x_, y_ = (x2, y2) if ok else (x_, y_)
e = G(np.asarray(im.resize((384, 384), Image.LANCZOS)).astype(float) / 255, 1.2); put('sealed', 1312, 640, rgb(np.full((384, 384), .012)), e * .94, e * 2, 1, .24)  # cracks filled with shiny tar
# alligator cracking
r = np.random.default_rng(4); P = r.uniform(0, 352, (150, 2)); yy, xx = np.mgrid[0:352, 0:352]; d = np.sort(np.hypot(xx[..., None] - P[:, 0], yy[..., None] - P[:, 1]), -1); v = np.exp(-((d[..., 1] - d[..., 0]) / 2.0) ** 2); f = np.clip(1.15 - np.hypot(xx - 176, yy - 176) / 165 + .25 * tn(352, 352, 4, 50), 0, 1); put('mesh', 1696, 640, rgb(np.full((352, 352), .007)), np.clip(v * f * 1.1 + .16 * f, 0, .9) * np.clip((150 - np.hypot(xx - 176, yy - 176) + 14 * np.sin(np.arctan2(yy - 176, xx - 176) * 5)) / 30, 0, 1), -v, 1.6, .88)
# iron: two round covers (own patterns), a square valve, a grate
def iron(s, fn, rnd, seed):
    yy, xx = np.mgrid[0:s, 0:s]; u, v = (xx + .5) / s * 2 - 1, (yy + .5) / s * 2 - 1; q = np.hypot(u, v) if rnd else np.maximum(abs(u), abs(v)); h = fn(u, v, q); rust = np.clip(tn(s, s, 4, seed) * .9, 0, 1); c = np.array([.17, .165, .16]) * (1 + .7 * np.clip(h, 0, 1))[..., None] * (1 - .25 * tn(s, s, 9, seed + 1))[..., None]; c = c * (1 - rust[..., None] * .6) + np.array([.16, .085, .045]) * rust[..., None] * .6; ring = np.exp(-((q - .905) / .018) ** 2); c = c * (1 - .92 * ring)[..., None]; a = np.clip((.985 - q) * s / 3, 0, 1); return c, a, h - 2 * ring, np.clip(.48 - .16 * np.clip(h, 0, 1) + .25 * rust, 0, 1), np.clip(.9 - rust, 0, 1) * .8
def petals(u, v, q): t = np.arctan2(v, u); f = np.cos(t * 8); a = ((q < .86) & (q > .50) & (f > -.1)) | ((q < .44) & (q > .22) & (np.cos(t * 8 + math.pi) > -.1)) | (q < .15) | (q > .93); return a.astype(float)
def tiles_(u, v, q): a = (((u * 7) % 1 > .22) & ((v * 7) % 1 > .22) & (q < .84)) | (q > .93) | ((abs(q - .55) < .03)); a &= ~((abs(abs(u) - .5) < .07) & (abs(v) < .05)); return a.astype(float)
for k, fn, x, y, s, rd in (('cover0', petals, 0, 1024, 256, True), ('cover1', tiles_, 256, 1024, 256, True), ('valve', tiles_, 512, 1024, 160, False)):
    c, a, h, ro, m = iron(s, fn, rd, 60 + x); put(k, x, y, c, a, G(h, 1), 1.4, ro, m)
h, w = 160, 320; yy, xx = np.mgrid[0:h, 0:w]; e = edge(h, w); slot = ((xx % 22) > 9) & (e > 20); h_ = (~slot).astype(float); ru = np.clip(tn(h, w, 4, 71), 0, 1); c = np.array([.13, .127, .12]) * (1 - .3 * ru[..., None]); c = np.where(slot[..., None], .006, c); put('grate', 672, 1024, c, np.ones((h, w)), G(h_, 1.2), 1.6, np.where(slot, .95, .5), np.where(slot, 0, .75))
# oil stains, puddles
for i, x in enumerate((992, 1248)):
    s = 256; yy, xx = np.mgrid[0:s, 0:s]; f = np.clip(1 - np.hypot(xx - 128, yy - 128) / 112 + .30 * tn(s, s, 3, 80 + i), 0, 1); put('stain%d' % i, x, 1024, rgb(np.full((s, s), .008)), np.clip(f * .85, 0, .62) * np.clip(edge(s, s) / 20, 0, 1), None, 1, .30)
for i, (x, w, h) in enumerate(((1504, 544, 320), (0, 512, 384), (512, 384, 384))):
    y = 1024 if i == 0 else 1344; yy, xx = np.mgrid[0:h, 0:w]; f = 1.05 - np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)) + .42 * tn(h, w, 3, 90 + i, 4); f *= np.clip(edge(h, w) / 30, 0, 1); a = np.clip((f - .24) / .10, 0, 1); damp = np.clip((f - .10) / .14, 0, 1); put('puddle%d' % i, x, y, rgb(.010 - .004 * a, (.95, 1, 1.08)), np.clip(damp * .55 + a * .37, 0, .93), None, 1, .50 - .46 * a)
# worn paint: STOP word of Japan, speed numbers, arrows. Seen from the driver they lie stretched along the road
def paint(key, x, y, w, h, draw, seed, col=(.60, .59, .56)):
    im = Image.new('L', (w * 2, h * 2), 0); draw(ImageDraw.Draw(im), w * 2, h * 2, im); m = np.asarray(im.resize((w, h), Image.LANCZOS)).astype(float) / 255; g = grain(h, w, seed, 1.2); wear = np.clip(1.25 - .62 * np.clip(tn(h, w, 5, seed + 1) + .45, 0, 2) - .16 * np.clip(g, 0, 3), 0, 1); c = np.array(col) * (1 + .07 * g)[..., None] * (1 - .12 * np.clip(tn(h, w, 3, seed + 2), 0, 1))[..., None]; put(key, x, y, c, np.clip(m * wear, 0, 1), G(m, 1) * .5, 1, .55)
def word(txt, wf, hf):
    def f(d, w, h, im):
        n = len(txt); ch = h / n
        for i, t in enumerate(txt): t_ = Image.new('L', (400, 400), 0); ImageDraw.Draw(t_).text((200, 200), t, font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 340), fill=255, anchor='mm'); b = t_.getbbox(); im.paste(t_.crop(b).resize((int(w * wf), int(ch * hf))), (int(w * (1 - wf) / 2), int(ch * i + ch * (1 - hf) / 2)))
    return f
paint('tomare', 896, 1344, 256, 704, word('止まれ', .90, .86), 100)
def num(t): return lambda d, w, h, im: (lambda q: im.paste(q.crop(q.getbbox()).resize((int(w * .86), int(h * .92))), (int(w * .07), int(h * .04))))((lambda q: (ImageDraw.Draw(q).text((300, 300), t, font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 400), fill=255, anchor='mm'), q)[1])(Image.new('L', (600, 600), 0)))
paint('n30', 1152, 1344, 224, 448, num('30'), 110, (.58, .40, .09)); paint('n40', 1376, 1344, 224, 448, num('40'), 113, (.58, .40, .09))
paint('arrow', 1600, 1344, 160, 640, lambda d, w, h, im: (d.polygon([(w * .5, h * .02), (w * .94, h * .36), (w * .62, h * .36), (w * .62, h * .98), (w * .38, h * .98), (w * .38, h * .36), (w * .06, h * .36)], fill=255)), 116)
paint('zig', 1760, 1344, 256, 640, lambda d, w, h, im: [d.line([(w * (.3 if k % 2 else .7), h * k / 6), (w * (.7 if k % 2 else .3), h * (k + 1) / 6)], fill=255, width=34) for k in range(6)], 119)
sv = lambda a, n, sz=None: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('uint8')).save('tex/' + n + '.png')
# colours above are linear light -> picture values. Colour under alpha 0 spreads outwards, so no light rims appear in the distance
srgb = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.clip(v, 1e-6, 1) ** (1 / 2.4) - .055); idx = DT(A < .02, return_distances=False, return_indices=True); C = C[idx[0], idx[1]]; sv(np.dstack([srgb(C), A]), 'Road_Wear'); sv(N, 'Road_Wear_Normal'); sv(R, 'Road_Wear_Rough'); sv(ME, 'Road_Wear_Metal'); json.dump(CELL, open('cells.json', 'w'))
# ---- pavers 1024 = 8 studs: 60 x 30 cm slabs in two greys and a warm one, joints, chewing gum, stains
n = 1024; yy, xx = np.mgrid[0:n, 0:n]; rw, rh = 256, 128; row = yy // rh; x = (xx + (row % 2) * 128) % n; col = x // rw; e = np.minimum(np.minimum(x % rw, rw - 1 - x % rw), np.minimum(yy % rh, rh - 1 - yy % rh)); j = np.clip((e - 1.5) / 3, 0, 1); rr = np.random.default_rng(8); t = rr.random((8, 4))[row, col]; kind = rr.choice(3, (8, 4), p=[.5, .32, .18])[row, col]; base = np.array([[.235, .228, .215], [.17, .167, .163], [.245, .205, .172]])[kind]; g = grain(n, n, 130, 1.3); b = tn(n, n, 3, 131); c = base * (1 + .22 * (t - .5) + .085 * g + .13 * b)[..., None]
gum = np.zeros((n, n))
for _ in range(34): px, py, s = rr.uniform(0, n), rr.uniform(0, n), rr.uniform(5, 11); q = np.hypot((xx - px + n / 2) % n - n / 2, ((yy - py + n / 2) % n - n / 2) * 1.2); gum = np.maximum(gum, np.clip((s - q) / 2.5, 0, 1))
c = c * (1 - .5 * gum)[..., None]; c = c * (.30 + .70 * j)[..., None] * (1 - .22 * np.clip(tn(n, n, 5, 133), 0, 1))[..., None]; tilt = (x % rw / rw - .5) * (rr.random((8, 4))[row, col] - .5) * 2; h = j * 2 + g * .12 + tilt; sv(srgb(c), 'Street_Pavers'); sv(nrm(h, .8), 'Street_Pavers_Normal'); sv(np.clip(.72 + .08 * g * .3 - .2 * np.clip(b, 0, 1) + .15 * (1 - j), 0, 1), 'Street_Pavers_Rough')
# tactile 512 = 1 slab of 30 cm with four raised bars along V
n = 512; yy, xx = np.mgrid[0:n, 0:n]; e = edge(n, n); j = np.clip((e - 2) / 4, 0, 1); bar = np.clip((26 - abs((xx % 128) - 64)) / 7, 0, 1) * np.clip((yy - 34) / 9, 0, 1) * np.clip((n - 34 - yy) / 9, 0, 1); g = grain(n, n, 140, 1.5); w_ = np.clip(tn(n, n, 3, 141) * .8 + .2, 0, 1); c = np.array([.50, .335, .055]) * (1 + .06 * g - .20 * w_)[..., None]; c = c * (1 - .30 * bar * w_ + .10 * bar)[..., None] * (.35 + .65 * j)[..., None]; sh = G(bar, 6) - bar; c = c * (1 - .5 * np.clip(sh, 0, 1))[..., None]; sv(srgb(c), 'Street_Tactile'); sv(nrm(G(bar, 2) * 5 + j * 2 + g * .05, .8), 'Street_Tactile_Normal'); sv(np.clip(.62 + .1 * w_ - .12 * bar, 0, 1), 'Street_Tactile_Rough')
o = Image.new('RGB', (2048, 2048), (50, 50, 54)); q = Image.open('tex/Road_Wear.png'); o.paste(q, (0, 0), q); o = o.resize((1200, 1200)); z = Image.new('RGB', (1800, 1200)); z.paste(o, (0, 0)); z.paste(Image.open('tex/Street_Pavers.png').resize((600, 600)), (1200, 0)); z.paste(Image.open('tex/Street_Tactile.png').resize((600, 600)), (1200, 600)); z.save('/tmp/st.jpg', quality=92)
