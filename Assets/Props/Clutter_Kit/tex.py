# One picture for all street clutter: plain materials, boards, lanterns, flags, signs, lamps of the signals. Colour, roughness, metalness, glow.
import numpy as np, math, json
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as G, map_coordinates
S = 2048; F = lambda s, serif=False: ImageFont.truetype('/usr/share/fonts/opentype/noto/Noto%sCJK-Bold.ttc' % ('Serif' if serif else 'Sans'), int(s))
C = np.zeros((S, S, 3)) + .2; R = np.zeros((S, S)) + .7; ME = np.zeros((S, S)); GL = np.zeros((S, S)); CELL = {}
def tn(h, w, c, seed, o=5):
    r = np.random.default_rng(seed); yy, xx = np.mgrid[0:h, 0:w]; out = 0; a = 1; t = 0
    for k in range(o): n = max(1, int(c * 2 ** k)); g = r.normal(size=(n, n)); out = out + a * map_coordinates(g, [yy / h * n, xx / w * n], order=1, mode='grid-wrap'); t += a; a *= .55
    return out / t
def put(k, x, y, c, r=.7, m=0, g=None): h, w = c.shape[:2]; C[y:y + h, x:x + w] = np.clip(c, 0, 1); R[y:y + h, x:x + w] = r; ME[y:y + h, x:x + w] = m; GL[y:y + h, x:x + w] = 0 if g is None else g; CELL[k] = [x, y, w, h]
# plain materials, 128 each, in sRGB
MAT = {'concrete': ((.50, .49, .47), .85, 0, .10), 'steel': ((.52, .53, .54), .42, .8, .08), 'dark': ((.13, .135, .14), .5, .5, .06), 'rubber': ((.07, .07, .072), .9, 0, .05), 'red': ((.62, .13, .10), .45, 0, .08), 'blue': ((.12, .24, .44), .45, 0, .08), 'yellow': ((.78, .58, .14), .5, 0, .10), 'wood': ((.42, .29, .18), .75, 0, .16), 'white': ((.76, .75, .71), .4, 0, .08), 'leaf': ((.18, .30, .13), .7, 0, .40), 'pot': ((.47, .25, .16), .85, 0, .12), 'chrome': ((.74, .75, .76), .18, 1, .04), 'card': ((.58, .44, .29), .9, 0, .10), 'green': ((.12, .31, .23), .45, 0, .08), 'silver': ((.60, .61, .62), .35, .6, .05), 'bag': ((.66, .67, .68), .35, 0, .22), 'net': ((.16, .33, .58), .8, 0, .30), 'brown': ((.25, .17, .12), .6, 0, .12), 'cream': ((.72, .65, .50), .5, 0, .08), 'cable': ((.045, .046, .05), .7, 0, .04)}
for i, (k, (c, r, m, n)) in enumerate(MAT.items()):
    t = tn(128, 128, 5, i); yy = np.mgrid[0:128, 0:128][0] / 128; dirt = np.clip(tn(128, 128, 3, 60 + i) * .8, 0, 1) * (.35 + .5 * yy); put(k, i % 16 * 128, i // 16 * 128, np.array(c) * (1 + n * t)[..., None] * (1 - .32 * dirt)[..., None], np.clip(r + .15 * dirt, 0, 1), m * (1 - .5 * dirt))
CREAM, RED, NAVY, BLACK, YEL, GRN = (240, 228, 200), (164, 32, 26), (24, 42, 84), (22, 22, 24), (232, 184, 62), (26, 84, 60)
def art(w, h, bg, draw): im = Image.new('RGB', (w * 2, h * 2), bg); draw(ImageDraw.Draw(im), w * 2, h * 2); return np.asarray(im.resize((w, h), Image.LANCZOS)).astype(float) / 255
def col(d, t, x, y0, y1, fill, serif=True, wmax=1e9): n = len(t); s = min((y1 - y0) / n, wmax); y = (y0 + y1) / 2 - s * n / 2; [d.text((x, y + s * (i + .5)), {'ー': '｜'}.get(c, c), font=F(s * .9, serif), fill=fill, anchor='mm') for i, c in enumerate(t)]
# boards standing on the pavement: 6 of 224 x 352, they glow
B = [(CREAM, RED, '本日の', '焼鳥', '生ビール  三八〇'), (BLACK, CREAM, '珈琲', '喫茶', '自家焙煎  二階'), (NAVY, CREAM, '居酒屋', '個室', '地下一階'), (YEL, BLACK, '中華', '餃子', '六個  二九〇'), (CREAM, NAVY, '整体', '肩腰', '予約不要  三階'), (RED, CREAM, '激辛', '拉麺', '深夜営業')]
for i, (bg, fg, a, b, c) in enumerate(B):
    def f(d, w, h): d.rectangle([14, 14, w - 14, h - 14], outline=fg, width=6); d.text((w / 2, h * .15), a, font=F(w * .17), fill=fg, anchor='mm'); d.text((w / 2, h * .46), b, font=F(w * .38, True), fill=fg, anchor='mm'); d.text((w / 2, h * .76), c, font=F(w * .095), fill=fg, anchor='mm'); d.line([(w * .2, h * .28), (w * .8, h * .28)], fill=fg, width=5); d.line([(w * .2, h * .66), (w * .8, h * .66)], fill=fg, width=5)
    a_ = art(224, 352, bg, f); put('board%d' % i, i * 224, 256, a_, .35, 0, np.clip(a_.max(-1) * .8, 0, 1))
# lanterns: paper with ribs, light from inside. The picture goes once around, the word on two sides
for i, (bg, fg, t) in enumerate((((206, 46, 30), (30, 16, 14), '酒'), ((206, 46, 30), (30, 16, 14), '焼鳥'), ((246, 226, 186), (34, 24, 20), '麺'), ((246, 226, 186), (150, 30, 24), '祭'))):
    a_ = art(384, 256, bg, lambda d, w, h: [col(d, t, w * u, h * .12, h * .88, fg, True, h * .55) for u in (.25, .75)]); yy, xx = np.mgrid[0:256, 0:384]; rib = .90 + .10 * np.cos(yy / 256 * 2 * math.pi * 11); body = .72 + .36 * np.sin(yy / 256 * math.pi); a_ = a_ * (rib * body)[..., None]; cap = (yy < 14) | (yy > 241); a_[cap] = .05; put('lantern%d' % i, i * 384, 640, a_, .6, 0, np.where(cap, 0, np.clip(a_.max(-1) * .95, 0, 1)))
# tall flags 128 x 640, no glow
for i, (bg, fg, t) in enumerate(((RED, CREAM, '営業中'), (NAVY, CREAM, '手打うどん'), (YEL, RED, '大売出し'), (CREAM, GRN, '抹茶甘味'), (CREAM, RED, '味自慢'), (GRN, CREAM, '新装開店'))):
    a_ = art(128, 640, bg, lambda d, w, h: (d.rectangle([0, 0, w, h * .05], fill=fg), d.rectangle([0, h * .95, w, h], fill=fg), col(d, t, w / 2, h * .09, h * .91, fg, True, w * .9))); xx = np.mgrid[0:640, 0:128][1]; put('flag%d' % i, i * 128, 896, a_ * (.86 + .14 * np.sin(xx / 128 * 5))[..., None], .8)
# signs
def noparking(d, w, h): d.ellipse([8, 8, w - 8, h - 8], fill=(190, 30, 30)); d.ellipse([34, 34, w - 34, h - 34], fill=(30, 70, 150)); d.line([(w * .22, h * .22), (w * .78, h * .78)], fill=(190, 30, 30), width=26)
def oneway(d, w, h): d.rectangle([0, 0, w, h], fill=(28, 74, 156)); d.polygon([(w * .06, h * .5), (w * .34, h * .14), (w * .34, h * .36), (w * .94, h * .36), (w * .94, h * .64), (w * .34, h * .64), (w * .34, h * .86)], fill=(236, 236, 230))
put('noparking', 768, 896, art(192, 192, (90, 90, 92), noparking), .4); put('oneway', 960, 896, art(320, 128, (0, 0, 0), oneway), .4)
put('chome', 960, 1024, art(128, 384, (30, 70, 140), lambda d, w, h: col(d, '桜坂二丁目', w / 2, h * .06, h * .94, (240, 240, 236), False)), .4)
for i, (bg, fg, t) in enumerate((((236, 232, 220), (24, 60, 120), '内科'), ((40, 110, 84), (240, 236, 220), '質店'), ((232, 190, 60), (30, 30, 30), '学習塾'))): put('polead%d' % i, 1088 + i * 128, 1024, art(128, 384, bg, lambda d, w, h: (col(d, t, w / 2, h * .08, h * .72, fg, False, w * .8), d.text((w / 2, h * .86), '→', font=F(w * .5), fill=fg, anchor='mm'))), .45)
def cab(d, w, h): d.rectangle([w * .48, 0, w * .52, h], fill=(96, 100, 96)); [d.rectangle([w * u, h * .1 + k * 14, w * (u + .3), h * .1 + k * 14 + 6], fill=(92, 96, 92)) for u in (.1, .6) for k in range(6)]; d.polygon([(w * .25, h * .42), (w * .33, h * .55), (w * .17, h * .55)], fill=(220, 180, 50)); d.rectangle([w * .62, h * .44, w * .86, h * .7], fill=(214, 206, 186)); d.text((w * .74, h * .57), '貼紙禁止', font=F(w * .05), fill=(160, 40, 30), anchor='mm')
put('cabinet', 1280, 1408, art(256, 256, (148, 152, 142), cab) * (1 - .25 * np.clip(tn(256, 256, 4, 91), 0, 1))[..., None], .55)
# lamps of the signals: LED dots. off, red, amber, green; walkers
yy, xx = np.mgrid[0:128, 0:128]; q = np.hypot(xx - 64, yy - 64); dot = ((xx % 10 - 5) ** 2 + (yy % 10 - 5) ** 2 < 13) & (q < 58)
for i, (k, c) in enumerate((('off', (.10, .10, .10)), ('lred', (1, .16, .08)), ('lamber', (1, .68, .10)), ('lgreen', (.10, .95, .72)))): a_ = np.where(dot[..., None], np.array(c), np.array(c) * (.55 if i else .6)) * (q < 60)[..., None] + .03 * (q >= 60)[..., None]; put(k, 1536 + i * 128, 1408, a_, .4, 0, np.where(q < 60, 1.0 if i else 0, 0))
sh = np.clip(tn(128, 256, 4, 93), 0, 1); put('lampwarm', 1536, 1536, np.ones((128, 256, 3)) * np.array([1, .84, .60]), .4, 0, np.ones((128, 256)))
sv = lambda a, n: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('uint8')).save('tex/' + n + '.png'); sv(C, 'Clutter'); sv(R, 'Clutter_Rough'); sv(ME, 'Clutter_Metal'); sv(GL, 'Clutter_Glow'); json.dump(CELL, open('cells.json', 'w')); Image.open('tex/Clutter.png').resize((1000, 1000)).save('/tmp/cl.jpg')
