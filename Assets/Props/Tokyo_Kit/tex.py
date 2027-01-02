# Pictures for the Tokyo fronts. Walls: 4 x 4 fields of 512 (colour, normal, roughness). Lit: windows with rooms behind them, shopfronts, signs (colour and what glows).
# All words are everyday words (ramen, pub, chemist ...), no names, no brands. Two versions A and B of the lit picture.
import numpy as np, math, json, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter as G, map_coordinates
S = 2048; rng = np.random.default_rng(3)
F = lambda s, w='Bold': ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-%s.ttc' % w, int(s), index=0)
FS = lambda s, w='Bold': ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-%s.ttc' % w, int(s), index=0)
def tn(n, c, seed, o=5, ay=1):
    r = np.random.default_rng(seed); yy, xx = np.mgrid[0:n, 0:n]; out = 0; a = 1; t = 0
    for k in range(o): cx, cy = int(c * 2 ** k), max(1, int(c * ay * 2 ** k)); g = r.normal(size=(cy, cx)); out = out + a * map_coordinates(g, [yy / n * cy, xx / n * cx], order=3, mode='grid-wrap'); t += a; a *= .5
    return out / t
mix = lambda a, b, t: np.asarray(a) * (1 - t[..., None]) + np.asarray(b) * t[..., None]
# ---- walls. One field = 3.3 m wide, one floor (3.1 m) high, joins itself left and right and up and down
WALLS = ['cream_tile', 'brown_tile', 'concrete', 'white_panel', 'grey_tile', 'dark_stone', 'metal', 'beige_plaster', 'red_brick', 'slab_edge', 'black_metal', 'roof', 'green_tile', 'sand_tile', 'glass_dark', 'shutter']
def wall(name, i):
    n = 512; yy, xx = np.mgrid[0:n, 0:n]; h = np.zeros((n, n)); f = tn(n, 24, 10 + i, 4); b = tn(n, 2, 40 + i, 4); rough = np.full((n, n), .7)
    def grid(w, hh, j, stag=True):
        row = (yy // hh).astype(int); x = (xx + (row % 2) * (w // 2) * stag) % n; g = np.minimum(np.minimum(x % w, w - 1 - x % w), np.minimum(yy % hh, hh - 1 - yy % hh)); t = np.random.default_rng(i).random((n // hh + 1, n // w + 2))[row, x // w]; return np.clip(g / j, 0, 1), t
    if 'tile' in name:
        c0 = {'cream_tile': (.66, .60, .50), 'brown_tile': (.30, .205, .15), 'grey_tile': (.40, .41, .42), 'green_tile': (.20, .27, .25), 'sand_tile': (.52, .43, .32)}[name]; j, t = grid(64, 32, 2.5, name != 'grey_tile'); c = np.array(c0) * (1 + .22 * (t - .5))[..., None]; c = mix(np.array(c0) * .55, c, j); h = j * .9 + .1 * f; rough = .42 + .3 * (1 - j) + .1 * t
    elif name == 'red_brick': j, t = grid(64, 21, 2.2); c = mix((.30, .28, .26), np.array((.34, .15, .105)) * (1 + .5 * (t - .5))[..., None], j); h = j + .25 * f; rough = .85 * np.ones_like(h)
    elif name in ('concrete', 'beige_plaster', 'roof'):
        c0 = {'concrete': (.42, .415, .40), 'beige_plaster': (.56, .50, .42), 'roof': (.24, .245, .25)}[name]; c = np.array(c0) * (1 + .10 * f + .10 * b)[..., None]; h = .25 * f
        if name == 'concrete':
            seam = np.minimum(np.minimum(xx % 256, 255 - xx % 256), np.minimum(yy % 256, 255 - yy % 256)); s = np.clip(seam / 2.5, 0, 1); hole = ((xx % 256 - 64) ** 2 + (yy % 128 - 64) ** 2 < 30) | ((xx % 256 - 192) ** 2 + (yy % 128 - 64) ** 2 < 30); c = c * (.75 + .25 * s)[..., None] * np.where(hole, .55, 1)[..., None]; h = h + s * .6 - hole * .8
        rough = .86 * np.ones_like(h)
    elif name in ('white_panel', 'dark_stone', 'glass_dark'):
        w, hh = {'white_panel': (171, 512), 'dark_stone': (256, 171), 'glass_dark': (256, 512)}[name]; c0 = {'white_panel': (.62, .62, .60), 'dark_stone': (.10, .10, .105), 'glass_dark': (.030, .042, .055)}[name]; s = np.clip(np.minimum(np.minimum(xx % w, w - 1 - xx % w), np.minimum(yy % hh, hh - 1 - yy % hh)) / 3.0, 0, 1); c = np.array(c0) * (1 + (.30 if name == 'dark_stone' else .05) * f + .06 * b)[..., None]; c = mix(np.array((.05, .05, .05)) if name != 'glass_dark' else (.20, .21, .22), c, s); h = s; rough = {'white_panel': .5, 'dark_stone': .22, 'glass_dark': .10}[name] * np.ones_like(h)
    elif name in ('metal', 'black_metal', 'shutter'):
        p = {'metal': 32, 'black_metal': 64, 'shutter': 16}[name]; q = (yy if name == 'shutter' else xx) % p / p; h = np.clip(np.sin(q * 2 * math.pi) * 1.6, -1, 1) * .5; c = np.array({'metal': (.40, .42, .43), 'black_metal': (.075, .078, .082), 'shutter': (.44, .44, .42)}[name]) * (1 + .12 * h + .05 * f)[..., None]; rough = .45 * np.ones_like(h)
    else: c = np.array((.36, .36, .35)) * (1 + .12 * f)[..., None]; h = .2 * f; rough = .8 * np.ones_like(h)
    # weather: streaks running down, dirt under the top edge, patches
    st = np.clip(tn(n, 22, 70 + i, 3, .12) * 1.4 - .25, 0, 1) * np.clip(1.15 - yy / n * .7, 0, 1); k = {'dark_stone': .15, 'glass_dark': .12, 'black_metal': .2}.get(name, .42); c = c * (1 - k * st)[..., None]; c = mix(c, np.array((.30, .22, .15)) * .8, np.clip(tn(n, 5, 90 + i, 5) - .55, 0, .35) * (.8 if name in ('metal', 'shutter', 'concrete') else .3)); ao = np.clip(1 - .28 * np.exp(-yy / 26) - .10 * np.exp(-(n - yy) / 20), 0, 1); c = c * ao[..., None]; rough = np.clip(rough + .12 * st, .05, 1)
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 1.3; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 1.3; l = np.sqrt(gx ** 2 + gy ** 2 + 1); return c, np.stack([-gx / l, gy / l, 1 / l], -1) * .5 + .5, rough
C, N, Ro = np.zeros((S, S, 3)), np.zeros((S, S, 3)), np.zeros((S, S))
for i, nme in enumerate(WALLS): y, x = i // 4 * 512, i % 4 * 512; C[y:y + 512, x:x + 512], N[y:y + 512, x:x + 512], Ro[y:y + 512, x:x + 512] = wall(nme, i)
sv = lambda a, n: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('uint8')).save('tex/' + n + '.png')
sv(C, 'Tokyo_Wall'); sv(N, 'Tokyo_Wall_Normal'); sv(Ro, 'Tokyo_Wall_Rough')
# ---- lit picture. colour + glow (0..1). Fields in pixels: see CELLS
CELLS = {}
WARM, WHITE, COOL, AMB = (255, 214, 158), (255, 236, 204), (238, 230, 208), (255, 178, 96)
class Pic:
    def __init__(s): s.c = Image.new('RGB', (S, S), (12, 14, 18)); s.g = Image.new('L', (S, S), 0)
    def put(s, key, x, y, im, gl): s.c.paste(im, (x, y)); s.g.paste(gl, (x, y)); CELLS[key] = [x, y, im.width, im.height]
def room(w, h, kind, r):  # a window: frame, room in depth, things in it. returns colour, glow
    k = 2; W, H = w * k, h * k; im = Image.new('RGB', (W, H), (16, 20, 26)); d = ImageDraw.Draw(im); g = np.zeros((H, W)); tone = {'office': COOL, 'flat': WARM, 'bar': AMB, 'dim': AMB, 'shop': WHITE}.get(kind, WARM); yy, xx = np.mgrid[0:H, 0:W]
    if kind == 'dark':
        base = np.array([15, 20, 28]) * (1.5 - yy / H)[..., None]; im = Image.fromarray(np.clip(base, 0, 255).astype('uint8')); d = ImageDraw.Draw(im)
        if r.random() < .6: d.rectangle([0, 0, W * r.uniform(.2, .5), H], fill=(46, 44, 42))
        if r.random() < .4: d.rectangle([W * .8, 0, W, H], fill=(52, 48, 44))
    else:
        lv = {'office': .78, 'flat': .74, 'bar': .70, 'dim': .36, 'shop': .7}[kind] * r.uniform(.72, 1.05); back = np.array(tone) * lv; x0, x1, y0, y1 = W * .18, W * .82, H * .20, H * .78; px = np.minimum(np.clip(xx / x0, 0, 1), np.clip((W - xx) / (W - x1), 0, 1)); py = np.minimum(np.clip(yy / y0, 0, 1), np.clip((H - yy) / (H - y1), 0, 1)); dep = np.minimum(px, py); ceil = (yy < y0) & (py < px); flo = (yy > y1) & (py < px); sh = .42 + .36 * dep; sh = np.where(ceil, .55 + .25 * dep, sh); sh = np.where(flo, .20 + .16 * dep, sh); sh = sh * (1 + .28 * np.exp(-((xx / W - r.uniform(.3, .7)) / .3) ** 2 - ((yy / H - .3) / .35) ** 2)); im = Image.fromarray(np.clip(back * sh[..., None] * .86, 0, 255).astype('uint8')); d = ImageDraw.Draw(im); T = lambda f: tuple(int(v * f) for v in tone)
        if kind == 'office':
            fx = [(.5,), (.33, .67), (.24, .5, .76), ()][r.integers(4)]; q_ = r.uniform(.5, 1)
            for u in fx: d.polygon([(W * (u - .055), H * .05), (W * (u + .055), H * .05), (W * (.5 + (u - .5) * .7 + .035), H * .15), (W * (.5 + (u - .5) * .7 - .035), H * .15)], fill=T(1.0))
            for u in r.choice(6, int(r.integers(2, 5)), replace=False): x = W * (.03 + u * .16); hh = r.uniform(.60, .72); d.rectangle([x, H * hh, x + W * .15, H * .97], fill=T(r.uniform(.2, .32))); d.rectangle([x + W * .03, H * (hh - .10), x + W * .09, H * hh], fill=(58, 74, 86)) if r.random() < .7 else None
            x = W * r.uniform(.15, .7); d.rectangle([x, H * r.uniform(.28, .45), x + W * r.uniform(.08, .22), H * .76], fill=T(r.uniform(.28, .5)))
            if r.random() < .5: x = W * r.uniform(.2, .8); d.ellipse([x - 11, H * .44, x + 11, H * .53], fill=(40, 34, 32)); d.polygon([(x - 20, H * .97), (x - 17, H * .56), (x + 17, H * .56), (x + 20, H * .97)], fill=(44, 44, 50))
        elif kind == 'flat':
            d.ellipse([W * .44, H * .10, W * .56, H * .19], fill=(255, 246, 220)); d.rectangle([W * .24, H * .34, W * .40, H * .50], fill=T(.34)); d.rectangle([W * .56, H * .52, W * .80, H * .82], fill=T(.30)); d.rectangle([W * .1, H * .70, W * .46, H * .86], fill=T(.25)); cw = r.uniform(.10, .30); cc = [(150, 118, 88), (120, 116, 112), (136, 92, 74), (168, 152, 126)][r.integers(4)]
            for s0, s1 in ((0, cw), (1 - cw * .8, 1)):
                for x in range(int(W * s0), int(W * s1)): q = .62 + .25 * math.sin(x / 7); d.line([(x, 0), (x, H)], fill=tuple(int(v * q) for v in cc))
        elif kind in ('bar', 'dim'):
            for s in range(3): y = H * (.28 + s * .13); d.rectangle([W * .2, y + H * .09, W * .8, y + H * .105], fill=T(.3)); [d.rectangle([W * (.21 + b * .029), y + H * r.uniform(.0, .04), W * (.229 + b * .029), y + H * .09], fill=[(150, 70, 36), (60, 90, 50), (190, 150, 70), (90, 40, 30)][r.integers(4)]) for b in range(20)]
            for u in (.25, .5, .75): d.line([(W * u, 0), (W * u, H * .17)], fill=(40, 30, 24), width=3); d.ellipse([W * u - 15, H * .15, W * u + 15, H * .15 + 30], fill=(255, 226, 160))
            d.rectangle([0, H * .76, W, H * .84], fill=T(.34)); [d.ellipse([W * u - 20, H * .58, W * u + 20, H * .58 + 40], fill=(34, 26, 24)) or d.rectangle([W * u - 32, H * .67, W * u + 32, H * .9], fill=(38, 32, 34)) for u in r.uniform(.1, .9, 3)]
        if r.random() < .28 and kind != 'bar':  # blinds
            for y in range(0, int(H * r.uniform(.35, .9)), 9): d.line([(0, y), (W, y)], fill=T(.62), width=5)
        a = np.asarray(im).astype(float).max(-1) / 255; g = np.clip(a * 1.05 - .05, 0, 1)
    im = im.filter(ImageFilter.GaussianBlur(1.6)); d = ImageDraw.Draw(im); a = np.asarray(im).astype(float); sheen = np.clip(1 - abs((xx / W + yy / H * .5) - r.uniform(.4, 1.0)) / .16, 0, 1) * 15; a += sheen[..., None] * np.array([.7, .9, 1.1]); im = Image.fromarray(np.clip(a, 0, 255).astype('uint8')); d = ImageDraw.Draw(im); fr = (38, 40, 43) if r.random() < .6 else (120, 120, 118); t = 9
    for q in ([0, 0, W, t], [0, H - t, W, H], [0, 0, t, H], [W - t, 0, W, H], [W / 2 - 5, 0, W / 2 + 5, H]): d.rectangle(q, fill=fr)
    gl = np.asarray(g, float).copy(); m = np.zeros((H, W)); m[t:H - t, t:W - t] = 1; m[:, W // 2 - 5:W // 2 + 5] = 0; gl *= m; return im.resize((w, h), Image.LANCZOS), Image.fromarray((np.clip(gl, 0, 1) * 255).astype('uint8')).resize((w, h), Image.LANCZOS)
RED, NAVY, CREAM, BLACK, GREEN, YEL, TEAL, MAG = (168, 30, 24), (22, 42, 86), (244, 232, 206), (18, 18, 20), (24, 92, 62), (232, 178, 44), (26, 120, 128), (170, 44, 104)
WORDS = {'A': ['居酒屋', 'ラーメン', 'カラオケ', '焼鳥', '薬局', '珈琲', '寿司', '古着', '整体', '書店', '麻雀', '餃子', '喫茶', '質屋', '眼鏡', '酒場'], 'B': ['焼肉', 'うどん', '美容室', '串焼', '薬店', '甘味', 'カレー', '雑貨', '鍼灸', '文具', '囲碁', '天ぷら', '食堂', '中古', '時計', '小料理']}
SUB = ['営業中', '二階', '地下一階', '年中無休', '生ビール', '二十四時間', '三階', '個室あり', 'ご予約', '四階', '五階', '深夜営業']
STY = [(CREAM, RED), (RED, CREAM), (BLACK, (246, 206, 130)), (CREAM, NAVY), (NAVY, CREAM), (YEL, BLACK), (CREAM, BLACK), (GREEN, CREAM), (CREAM, GREEN), (TEAL, CREAM), (BLACK, CREAM), (CREAM, MAG), (MAG, CREAM), (CREAM, TEAL)]
FOOD = {'居酒屋', 'ラーメン', '焼鳥', '珈琲', '寿司', '餃子', '喫茶', '酒場', '焼肉', 'うどん', '串焼', '甘味', 'カレー', '天ぷら', '食堂', '小料理', 'カラオケ'}
def sign(w, h, word, sub, st, r, vertical):
    if word not in FOOD and sub in ('生ビール', '個室あり', '深夜営業', '地下一階'): sub = ['営業中', '年中無休', '二階', 'ご予約'][int(st) % 4]
    k = 2; W, H = w * k, h * k; bg, fg = STY[st % len(STY)]; im = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(im); font = F if r.random() < .6 else FS
    if r.random() < .35: d.rectangle([0, H * (0 if vertical else .80), W, H * (.10 if vertical else 1)], fill=fg)
    if vertical:
        n = len(word); s = min(W * .80, H * .78 / n); y = H * .12
        for ch in word: ch = {'ー': '｜'}.get(ch, ch); d.text((W / 2, y + s / 2), ch, font=font(s * .92), fill=fg, anchor='mm'); y += s * 1.03
        if H - y > W * .5: d.text((W / 2, H * .94), sub[:3], font=F(W * .24), fill=fg, anchor='mm')
    else:
        s = min(H * .66, W * .74 / len(word)); d.text((W * (.5 if len(word) * s > W * .5 else .40), H * .47), word, font=font(s), fill=fg, anchor='mm')
        if len(word) * s < W * .55: d.text((W * .80, H * .48), sub, font=F(H * .22), fill=fg, anchor='mm')
    d.rectangle([0, 0, W - 1, H - 1], outline=(30, 30, 32), width=7); a = np.asarray(im).astype(float) / 255; yy, xx = np.mgrid[0:H, 0:W]; tube = .80 + .20 * np.cos((xx / W - .5) * math.pi * (1 if vertical else 2)) ; a = a * tube[..., None] * (1 - .12 * np.clip(tn(1024, 6, int(r.integers(999)), 4)[:H, :W] if H <= 1024 and W <= 1024 else 0, 0, 1))[..., None]; gl = a.max(-1) * .9 + .1; gl[:8] = gl[-8:] = 0; gl[:, :8] = gl[:, -8:] = 0; f = lambda q: Image.fromarray((np.clip(q, 0, 1) * 255).astype('uint8')).resize((w, h), Image.LANCZOS); return f(a), f(gl)
def shop(w, h, kind, word, st, r):  # a whole shopfront, 6.6 x 3.1 m, seen from the front
    k = 2; W, H = w * k, h * k; tone = {'pub': AMB, 'noodle': AMB, 'cafe': WARM, 'store': (255, 226, 182), 'clothes': (255, 216, 166), 'chemist': (250, 238, 212), 'closed': WARM, 'game': COOL}[kind]; r_, g_ = room(w, h, 'bar' if kind in ('pub', 'noodle', 'cafe') else 'shop', r); im = r_.resize((W, H)); d = ImageDraw.Draw(im); gl = np.asarray(g_.resize((W, H))).astype(float) / 255; gd = Image.fromarray((gl * 255).astype('uint8')); dg = ImageDraw.Draw(gd); T = lambda f: tuple(int(v * f) for v in tone)
    def R(q, c, g=0): d.rectangle(q, fill=c); dg.rectangle(q, fill=int(g * 255))
    if kind in ('store', 'chemist', 'clothes', 'game'):  # a deep room in perspective: floor, ceiling lights, rows of goods running to the back
        lv = {'store': .95, 'chemist': .88, 'clothes': .78, 'game': .52}[kind]; vx, vy = W * r.uniform(.42, .60), H * .40; yy, xx = np.mgrid[0:H, 0:W]; bx0, bx1, by0, by1 = vx - W * .17, vx + W * .17, vy - H * .13, vy + H * .15
        def dep(p, a, b, hi): return np.where(p < a, p / max(a, 1), np.where(p > b, (hi - p) / (hi - b), 1.0))
        de = np.clip(np.minimum(dep(xx, bx0, bx1, W), dep(yy, by0, by1, H)), 0, 1); wallz = np.where(yy < by0, .95, .62); fl = (yy > by1) & (dep(yy, by0, by1, H) <= dep(xx, bx0, bx1, W) + .0); base = np.where(fl, .44, wallz) * (1 - .35 * de) * lv; im = Image.fromarray(np.clip(np.array(tone) * base[..., None], 0, 255).astype('uint8')); d = ImageDraw.Draw(im); gd = Image.fromarray((np.clip(base * 1.0, 0, 1) * 255).astype('uint8')); dg = ImageDraw.Draw(gd)
        def pt(x, y, t): return (x + (vx - x) * t, y + (vy - y) * t)
        def poly(q, c, g): d.polygon(q, fill=tuple(int(max(0, min(255, v))) for v in c)); dg.polygon(q, fill=int(max(0, min(1, g)) * 255))
        for u in (.22, .78):  # light strips in the ceiling
            for t in (0, .22, .42, .58, .70): a, b = t, t + .13 * (1 - t); poly([pt(W * u - 26, 6, a), pt(W * u + 26, 6, a), pt(W * u + 26, 6, b), pt(W * u - 26, 6, b)], (255, 250, 236) if kind != 'game' else (190, 120, 200), .95)
        PAL = {'store': [(150, 58, 44), (176, 140, 66), (70, 96, 120), (186, 178, 160), (78, 108, 72), (168, 104, 60)], 'chemist': [(190, 192, 186), (70, 130, 128), (196, 168, 90), (168, 78, 92), (120, 150, 176)], 'clothes': [(58, 54, 56), (132, 104, 76), (72, 82, 98), (156, 146, 128), (104, 56, 50), (86, 92, 74)], 'game': [(150, 60, 130), (50, 120, 150), (170, 110, 40), (70, 60, 140)]}[kind]
        for side in (0, 1):  # shelves along both walls
            xw = W * (.0 if side == 0 else 1.0); N = 5 if kind != 'clothes' else 2
            for k_ in range(N):
                y0, y1 = H * (.16 + k_ * .76 / N), H * (.16 + (k_ + 1) * .76 / N) - 8; t = 0.0
                while t < .64:
                    st_ = r.uniform(.010, .026) * (1 - t) * (1 if kind != 'game' else 5); c = np.array(PAL[r.integers(len(PAL))]) * (1.05 - .5 * t) * (lv / .6); yt = y0 + (y1 - y0) * r.uniform(.15, .5); poly([pt(xw, y1, t), pt(xw, yt, t), pt(xw, yt, t + st_ * .9), pt(xw, y1, t + st_ * .9)], c, .30 * lv / .6); t += st_
                poly([pt(xw, y1, 0), pt(xw, y1 + 7, 0), pt(xw, y1 + 7, .64), pt(xw, y1, .64)], np.array(tone) * .5 * lv, .3)
        for cx in ((.30, .70) if kind != 'clothes' else (.24, .52, .78)):  # islands in the middle
            if kind == 'clothes':  # dressed figures in the window
                q = np.array(PAL[r.integers(len(PAL))]) * 1.1; X = W * cx; poly([(X - 30, H * .42), (X + 30, H * .42), (X + 24, H * .66), (X + 30, H * .90), (X + 4, H * .90), (X, H * .70), (X - 4, H * .90), (X - 30, H * .90), (X - 24, H * .66)], q, .34); d.ellipse([X - 12, H * .32, X + 12, H * .41], fill=(170, 156, 136)); dg.ellipse([X - 12, H * .32, X + 12, H * .41], fill=110)
            else:
                X = W * cx; t0, t1 = .12, .55; top_, bot = H * .58, H * .93; a_, b_ = (X - 62, X + 62); poly([pt(a_, top_, t0), pt(b_, top_, t0), pt(b_, top_, t1), pt(a_, top_, t1)], np.array(tone) * .55 * lv, .3); poly([pt(a_, top_, t0), pt(b_, top_, t0), pt(b_, bot, t0), pt(a_, bot, t0)], np.array(tone) * .30 * lv, .12)
                for row in range(3):
                    for b in range(9): q = np.array(PAL[r.integers(len(PAL))]) * (lv / .6); x0 = a_ + 4 + b * 13; y_ = top_ + 8 + row * (bot - top_) / 3; poly([pt(x0, y_, t0), pt(x0 + 11, y_, t0), pt(x0 + 11, y_ + (bot - top_) / 3 - 14, t0), pt(x0, y_ + (bot - top_) / 3 - 14, t0)], q, .26)
        if kind == 'game':
            for u in (.10, .24, .76, .90): R([W * u - 34, H * .34, W * u + 34, H * .92], (30, 30, 40), .05); R([W * u - 26, H * .42, W * u + 26, H * .60], PAL[r.integers(4)], .8)
    for u in (0, .30, .62, 1): R([W * u - 9, 0, W * u + 9, H], (34, 35, 37) if kind != 'noodle' else (70, 44, 28))
    R([0, H * .93, W, H], (40, 38, 36)); R([0, 0, W, H * .05], (34, 34, 36))
    if kind in ('pub', 'noodle'):
        bg, fg = [(NAVY, CREAM), (RED, CREAM), ((58, 40, 30), CREAM)][r.integers(3)]; n = 5; x0, x1 = W * .32, W * .61
        for i in range(n): a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n - 5; R([a, H * .06, b, H * .44], bg, .28); d.text(((a + b) / 2, H * .25), (word * 3)[i], font=FS((b - a) * .8), fill=fg, anchor='mm')
        R([0, H * .56, W * .29, H * .93], (74, 46, 28)); [d.line([(x, H * .56), (x, H * .93)], fill=(48, 30, 20), width=4) for x in np.arange(0, W * .29, 22)]; [d.line([(x, 0), (x, H * .93)], fill=(66, 42, 26), width=7) for x in np.arange(W * .64, W, 44)]
        for i in range(4): y = H * .12; x = W * (.045 + i * .064); R([x, y, x + W * .045, y + H * .36], (240, 228, 196), .7); d.text((x + W * .0225, y + H * .18), '刺身揚物煮込焼魚'[i * 2] + '\n' + '刺身揚物煮込焼魚'[i * 2 + 1], font=FS(W * .034), fill=(40, 24, 18), anchor='mm', align='center')
    if kind == 'closed':
        R([0, 0, W, H], (92, 92, 88)); [d.line([(0, y), (W, y)], fill=(60, 60, 58), width=4) for y in range(0, H, 15)]; d.text((W * .5, H * .5), word, font=F(H * .22), fill=(70, 70, 68), anchor='mm')
    if kind == 'cafe': R([0, H * .74, W * .29, H * .93], (52, 62, 54)); [d.ellipse([W * u, H * .60, W * u + 60, H * .80], fill=(46, 66, 40)) for u in (.02, .09, .17, .22)]
    for _ in range(r.integers(2, 6)):  # notes on the glass
        x, y = W * r.choice([.03, .12, .20, .66, .76, .86]), H * r.uniform(.5, .74); R([x, y, x + W * .045, y + H * .15], [(238, 232, 214), (214, 176, 72), (196, 84, 66)][r.integers(3)], .35)
    f = lambda q: q.resize((w, h), Image.LANCZOS); return f(im), f(gd)
def make(v):
    r = np.random.default_rng(ord(v)); p = Pic(); W = WORDS[v]
    kinds = ['office', 'office', 'office', 'flat', 'flat', 'flat', 'bar', 'dim', 'dim', 'dark', 'dark', 'dark', 'dark', 'dark', 'office', 'flat']
    for i, k in enumerate(kinds): p.put('win%d' % i, i % 8 * 256, i // 8 * 192, *room(256, 192, k, r))
    for i, k in enumerate(['pub', 'noodle', 'store', 'cafe', 'clothes', 'chemist', 'closed', 'pub']): p.put('shop%d' % i, i % 4 * 512, 384 + i // 4 * 248, *shop(512, 248, k, W[[0, 1, 9, 5, 7, 4, 8, 3][i]], i + (v == 'B') * 3, r))
    for i in range(16): p.put('fascia%d' % i, i % 4 * 512, 880 + i // 4 * 96, *sign(512, 96, W[i], SUB[r.integers(12)], int(r.integers(14)), r, False))
    for i in range(16): p.put('blade%d' % i, i * 128, 1264, *sign(128, 400, W[(i * 5 + 3) % 16], SUB[r.integers(12)], i + (v == 'B') * 5, r, True))
    for i in range(16): p.put('panel%d' % i, i * 128, 1664, *sign(128, 128, W[(i * 3 + 1) % 16][:2], '', int(r.integers(14)), r, False))
    for i in range(8):  # curtain wall: two floors of glass, 3.3 m wide
        a, b = Image.new('RGB', (256, 256)), Image.new('L', (256, 256))
        for k in (0, 1): q = room(256, 128, ['office', 'dark', 'dark', 'dark', 'dim', 'office', 'dark', 'dark', 'dark', 'flat', 'office', 'dark', 'dark', 'dark', 'dim', 'dark'][i * 2 + k], r); a.paste(q[0], (0, k * 128)); b.paste(q[1], (0, k * 128))
        p.put('curtain%d' % i, i * 256, 1792, a, b)
    g = np.asarray(p.g).astype(float) / 255; p.c.save('tex/Tokyo_Lit_%s.png' % v); Image.fromarray((np.clip(g, 0, 1) * 255).astype('uint8')).save('tex/Tokyo_Lit_%s_Glow.png' % v)
make('A'); make('B'); json.dump({'cells': CELLS, 'walls': WALLS}, open('cells.json', 'w'))
ro = np.full((S, S), .16); ro[880:1792] = .35; sv(ro, 'Tokyo_Lit_Rough')
