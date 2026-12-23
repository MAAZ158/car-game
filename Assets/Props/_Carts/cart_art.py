# Paints cart_art.png and cart_art_plain.png (the same without words): the one 1024 px sheet of all food carts. Run once with normal Python (needs Pillow and
# a Japanese font); cart.py only reads the pictures. Words are plain food words (sushi, soba, oden, ...). No brands; everything is drawn here, nothing comes from the photos.
import os, random, sys
import numpy as np
try: from PIL import Image, ImageDraw, ImageFont
except ImportError: pass                                               # inside Blender only the tables below are used
N = 1024; FONT = "C:/Windows/Fonts/YuGothB.ttc"; HERE = os.path.dirname(os.path.abspath(__file__))
# strips, full width, repeating sideways: name: (top row, height, colour, kind)
STRIPS = {"brown": (0, 48, (128, 78, 48), "wood"), "dark": (48, 48, (74, 45, 31), "wood"), "light": (96, 48, (226, 188, 134), "wood"), "bamboo": (144, 48, (208, 170, 84), "bamboo"),
          "metal": (192, 32, (176, 180, 184), "metal"), "rubber": (224, 24, (30, 30, 32), "flat"), "iron": (248, 24, (62, 62, 66), "metal"), "planks": (272, 112, (132, 78, 48), "planks"),
          "tiles": (384, 80, (92, 98, 104), "ribs"), "ribs": (464, 64, (98, 62, 42), "ribs"), "canvas": (528, 64, (196, 180, 150), "cloth"), "weave": (592, 64, (206, 164, 96), "weave"), "reed": (656, 48, (98, 84, 68), "reed")}
FLAT = {"white": (240, 238, 232), "cream": (248, 228, 200), "black": (28, 27, 27), "navy": (38, 52, 116), "blue": (40, 96, 190), "sky": (120, 196, 236), "red": (204, 38, 42), "darkred": (150, 24, 30), "pink": (244, 146, 176), "lightpink": (252, 206, 218),
        "orange": (244, 138, 60), "salmon": (250, 146, 110), "tuna": (214, 62, 84), "yellow": (250, 202, 60), "gold": (222, 164, 62), "green": (74, 160, 74), "lime": (168, 214, 106), "leaf": (40, 104, 52), "mint": (168, 226, 206), "purple": (122, 38, 78),
        "bun": (224, 156, 84), "sausage": (178, 72, 44), "choc": (92, 54, 36), "waffle": (212, 140, 62), "tea": (150, 98, 44), "bottle": (58, 178, 74), "amber": (196, 98, 28), "dough": (236, 200, 142), "nori": (30, 42, 36), "rice": (250, 248, 242), "grey": (128, 130, 134), "teal": (60, 140, 150)}
FY, FS = 704, 32                                                      # flat colours: one row of 32 cells of 32 px
PIC = {"noren_wave": (0, 736, 128, 128), "noren_word": (128, 736, 256, 128), "label": (384, 736, 128, 128), "open": (512, 736, 64, 128), "sushi": (576, 736, 224, 128), "coffer": (800, 736, 224, 128),
       "dumpling": (0, 864, 160, 160), "mochi": (160, 864, 160, 160), "waffle": (320, 864, 160, 160), "parfait": (480, 864, 160, 160), "ice": (640, 864, 192, 80), "hotdog": (640, 944, 192, 80), "oden": (832, 864, 192, 80), "potato": (832, 944, 192, 80)}
def main(words):
    g = np.random.RandomState(7); a = np.zeros((N, N, 3)); u = np.arange(N)/N
    def soft(h, k, seed): r = np.random.RandomState(seed); y, x = np.mgrid[0:h, 0:N]; s = sum(np.sin(2*np.pi*(r.randint(1, k)*x/N+r.uniform(-1.5, 1.5)*y/h)+r.uniform(0, 6))/(1+i*.3) for i in range(8)); return (s-s.min())/np.ptp(s)
    for i, (n, (y0, h, c, k)) in enumerate(STRIPS.items()):
        y = (np.arange(h)+.5)/h; Y = np.repeat(y[:, None], N, 1); t = np.ones((h, N)); s = soft(h, 6, i)
        if k in ("wood", "planks"):
            r = np.random.RandomState(50+i); grain = np.stack([np.convolve(np.r_[q, q, q], np.ones(41)/41, "same")[N:2*N] for q in r.rand(h, N)]); grain = (grain-grain.mean())/grain.std()*.05; t = .95+grain+.1*s
        if k == "planks":                                             # upright boards 1/8 of the sheet wide
            r = np.random.RandomState(9); col = r.rand(N//2).repeat(2); col = np.convolve(np.r_[col, col, col], np.ones(3)/3, "same")[N:2*N]; t = .9+.14*(col[None]-.5)+.1*s; b = (np.arange(N) % 128); t *= (1+.12*(r.rand(8)-.5))[np.arange(N)//128][None]; t = t*np.where((b < 3) | (b > 125), .5, 1)[None]
        if k == "bamboo": d = np.arange(N) % 205; t = .93+.12*s-.35*(np.abs(d-100) < 3)[None]+.14*((d > 104) & (d < 110))[None]
        if k == "ribs": t = .78+.32*np.sin(np.pi*((np.arange(N) % 32)+.5)/32)[None]+.08*s
        if k == "weave": x = (np.arange(N)//16)[None]; q = (np.arange(h)//16)[:, None]; e = np.minimum(np.arange(N) % 16, 15-np.arange(N) % 16)[None]; f = np.minimum(np.arange(h) % 16, 15-np.arange(h) % 16)[:, None]; t = np.where((x+q) % 2, .78+.05*np.minimum(e, 6), .68+.05*np.minimum(f, 6))
        if k == "reed": t = .75+.35*((np.arange(h) % 6) > 1)[:, None]*(.85+.2*s)
        if k == "cloth": t = .95+.08*s+.03*g.rand(h, N)
        if k == "metal": t = .9+.14*s
        if k in ("wood", "bamboo", "metal"): t = t*(1-.16*np.clip(1-np.minimum(Y, 1-Y)*h/4, 0, 1))
        a[y0:y0+h] = np.array(c)*(t if t.shape == (h, N) else np.broadcast_to(t, (h, N)))[..., None]
    for i, c in enumerate(FLAT.values()): a[FY:FY+FS, i*FS:(i+1)*FS] = c
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d0 = ImageDraw.Draw(im)
    def pic(n, bg):                                                   # drawn 4 times larger, then scaled down
        x, y, w, h = PIC[n]; p = Image.new("RGB", (w*4, h*4), bg); return p, ImageDraw.Draw(p), w*4, h*4
    def put(n, p): x, y, w, h = PIC[n]; im.paste(p.resize((w, h), Image.LANCZOS), (x, y))
    def text(d, t, box, col, vertical=False, stroke=0, sc=None):
        if not words: return
        x0, y0, x1, y1 = box
        if vertical:
            h = (y1-y0)/len(t); [text(d, c, (x0, y0+i*h+6, x1, y0+(i+1)*h-6), col, False, stroke, sc) for i, c in enumerate(t)]; return
        s = 700
        while True:
            f = ImageFont.truetype(FONT, s); b = d.textbbox((0, 0), t, font=f, stroke_width=stroke)
            if b[2]-b[0] <= x1-x0 and b[3]-b[1] <= y1-y0: break
            s -= 6
        d.text(((x0+x1-b[0]-b[2])/2, (y0+y1-b[1]-b[3])/2), t, col, font=f, stroke_width=stroke, stroke_fill=sc)
    E = lambda d, x, y, r, c, ry=None, **k: d.ellipse((x-r, y-(ry or r), x+r, y+(ry or r)), c, **k)
    def face(d, x, y, s, cheek=(250, 150, 150)):
        for q in (-1, 1): E(d, x+q*s, y, s*.2, (50, 34, 30), s*.28); E(d, x+q*s+s*.05, y-s*.1, s*.07, (255, 255, 255)); E(d, x+q*s*1.55, y+s*.45, s*.25, cheek, s*.16)
        d.arc((x-s*.4, y-s*.1, x+s*.4, y+s*.6), 20, 160, (50, 34, 30), max(3, int(s*.12)))
    NAVY, W = (36, 50, 112), (244, 242, 236)
    p, d, w, h = pic("noren_wave", NAVY)                              # one curtain panel: white waves along the hem
    for i in range(3): x = (i+.5)*w/3; [d.arc((x-r, h*.86-r, x+r, h*.86+r), 180, 360, W, 9) for r in (76, 50, 24)]
    d.rectangle((0, h*.875, w, h*.9), W); put("noren_wave", p)
    p, d, w, h = pic("noren_word", (42, 46, 150)); text(d, "味", (w*.36, h*.12, w*.64, h*.84), W); (words or [E(d, w/2, h*.62, 150, W, 70), d.pieslice((w/2-150, h*.62-150, w/2+150, h*.62+150), 0, 180, W)]); put("noren_word", p)
    p, d, w, h = pic("label", (250, 240, 214)); d.rectangle((0, 0, w, 26), (180, 30, 30)); d.rectangle((0, h-26, w, h), (180, 30, 30)); text(d, "そば", (w*.18, 48, w*.82, h-48), (20, 18, 18), True); put("label", p)
    p, d, w, h = pic("open", (232, 204, 150)); d.rectangle((6, 6, w-6, h-6), None, (120, 80, 40), 8); text(d, "営業中", (44, 34, w-44, h-34), (24, 20, 18), True); put("open", p)
    p, d, w, h = pic("sushi", (176, 44, 48)); d.rectangle((14, 14, w-14, h-14), None, (236, 200, 150), 8); text(d, "お寿司", (w*.2, 44, w*.8, h*.5), (252, 240, 214))
    for i, c in enumerate(((250, 146, 110), (222, 70, 92), (250, 206, 92))): x = w*(.22+.28*i); d.rounded_rectangle((x-94, h*.70, x+94, h*.88), 40, W); d.rounded_rectangle((x-106, h*.58, x+106, h*.77), 46, c); [d.line((x-60+44*q, h*.6, x-84+44*q, h*.75), tuple(min(255, v+40) for v in c), 9) for q in range(4)]
    put("sushi", p)
    p, d, w, h = pic("coffer", (66, 40, 27))                          # 4 by 2 sunken wood panels
    for i in range(4):
        for j in range(2): x, y = i*w/4, j*h/2; d.rectangle((x+16, y+16, x+w/4-16, y+h/2-16), (44, 26, 18)); d.rectangle((x+26, y+28, x+w/4-20, y+h/2-20), (92, 57, 38)); [d.line((x+30, y+50+k*34, x+w/4-24, y+44+k*34), (80, 48, 32), 5) for k in range(5)]
    put("coffer", p)
    def disc(n, bg, ring, word): p, d, w, h = pic(n, bg); E(d, w/2, h/2, w*.47, ring); E(d, w/2, h/2, w*.425, tuple((v+255)//2 for v in bg)); text(d, word, (w*.2, h*.66, w*.8, h*.84), ring, False, 7, (255, 255, 255)); return p, d, w, h*(.86 if words else 1)
    p, d, w, h = disc("dumpling", (248, 206, 116), (226, 142, 40), "点心"); E(d, w/2, h*.5, 150, (255, 250, 238), 124); [d.line((w/2, h*.31, w/2+q*46, h*.4), (222, 206, 180), 9) for q in (-2, -1, 0, 1, 2)]; E(d, w/2, h*.3, 26, (255, 250, 238)); face(d, w/2, h*.5, 50); put("dumpling", p)
    p, d, w, h = disc("mochi", (248, 158, 180), (220, 48, 96), "もち"); E(d, w/2-60, h*.5, 128, (255, 252, 250), 112); E(d, w/2+112, h*.56, 82, (250, 178, 198), 74); E(d, w/2+122, h*.56, 44, (92, 44, 40), 40); face(d, w/2-70, h*.48, 46); put("mochi", p)
    p, d, w, h = disc("waffle", (140, 206, 244), (40, 116, 206), "ワッフル"); E(d, w/2, h*.49, 158, (196, 122, 48)); E(d, w/2, h*.49, 142, (232, 168, 84))
    for q in (-84, -28, 28, 84): d.line((w/2+q, h*.49-116, w/2+q, h*.49+116), (196, 122, 48), 13); d.line((w/2-116, h*.49+q, w/2+116, h*.49+q), (196, 122, 48), 13)
    E(d, w/2, h*.3, 66, (255, 252, 246), 42); E(d, w/2, h*.23, 28, (220, 40, 50), 34); face(d, w/2, h*.51, 48); put("waffle", p)
    p, d, w, h = disc("parfait", (178, 224, 122), (62, 146, 60), "パフェ"); d.polygon([(w/2-112, h*.42), (w/2+112, h*.42), (w/2+76, h*.72), (w/2-76, h*.72)], (255, 252, 244)); [E(d, w/2+x, h*y, 62, c, 54) for x, y, c in ((-62, .38, (250, 222, 120)), (62, .38, (250, 170, 190)), (0, .32, (255, 250, 240)))]; E(d, w/2, h*.23, 26, (220, 40, 50)); d.line((w/2+70, h*.33, w/2+120, h*.14), (62, 146, 60), 15); face(d, w/2, h*.53, 40); put("parfait", p)
    def board(n, bg, edge, word, col): p, d, w, h = pic(n, bg); d.rectangle((10, 10, w-10, h-10), None, edge, 12); text(d, word, (w*.27 if n in ("ice", "hotdog") else w*.12, h*.2, w*.93 if n in ("ice", "hotdog") else w*.88, h*.82), col); return p, d, w, h
    p, d, w, h = board("ice", (255, 244, 248), (240, 120, 160), "アイス", (222, 70, 120)); x = w*(.15 if words else .5); d.polygon([(x-50, h*.5), (x+50, h*.5), (x, h*.9)], (222, 156, 78)); E(d, x, h*.4, 62, (250, 170, 195), 56); E(d, x, h*.22, 44, (255, 246, 232), 40); put("ice", p)
    p, d, w, h = board("hotdog", (252, 212, 74), (200, 36, 36), "ホットドッグ", (190, 28, 30)); x = w*(.15 if words else .5); d.rounded_rectangle((x-78, h*.36, x+78, h*.74), 60, (226, 156, 84)); d.rounded_rectangle((x-92, h*.4, x+92, h*.6), 32, (176, 66, 40)); d.line([(x-74+i*18, h*(.46 if i % 2 else .54)) for i in range(9)], (255, 224, 80), 11); put("hotdog", p)
    p, d, w, h = board("oden", (170, 34, 36), (244, 214, 160), "おでん", (255, 244, 222)); words or [E(d, w*.5, h*(.28+.22*i), 38, c) for i, c in enumerate(((250, 226, 180), (190, 120, 60), (240, 240, 230)))]; put("oden", p)
    p, d, w, h = board("potato", (232, 204, 150), (110, 66, 38), "焼きいも", (110, 34, 60)); words or [E(d, w*.5, h*.5, 180, (128, 42, 82), 80)]; put("potato", p)
    im.save(os.path.join(HERE, "cart_art.png" if words else "cart_art_plain.png"), optimize=True)
if __name__ == "__main__": main(True); main(False)
