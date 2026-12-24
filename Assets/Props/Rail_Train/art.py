# Pictures of the train: digital screens -> screens.png, artwork -> livery.png, both read by build.py. Run once with normal Python (Pillow): python art.py
# Drawn small, one pixel per light dot, then enlarged. Ordinary words only: next station, station number, weather. No real names.
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont
FONT = "C:/Windows/Fonts/YuGothB.ttc"; O, C, W, P, G = (255, 150, 30), (70, 215, 255), (245, 245, 240), (255, 90, 190), (120, 240, 120)
sheet = np.zeros((1024, 1024, 3)); sheet[:] = (4, 5, 8)
def text(d, x, y, t, s, c): f = ImageFont.truetype(FONT, s); d.text((x, y), t, font=f, fill=c, anchor="lm"); return x+int(d.textlength(t, font=f))
def icon(d, k, x, y):
    if k == "sun":
        d.ellipse((x+5, y-5, x+15, y+5), fill=(255, 200, 40))
        for a in range(8): u, v = np.cos(a*np.pi/4), np.sin(a*np.pi/4); d.line((x+10+u*7, y+v*7, x+10+u*10, y+v*10), fill=(255, 200, 40))
    else:
        for a, b, r in ((6, 2, 5), (12, -2, 6), (18, 2, 5)): d.ellipse((x+a-r, y+b-r, x+a+r, y+b+r), fill=(200, 215, 230))
        d.rectangle((x+6, y+2, x+18, y+7), fill=(200, 215, 230))
    return x+26
def put(px, X, Y, w, h, draw):
    """w x h dots, px pixels each, upper left corner at X, Y"""
    im = Image.new("RGB", (w, h), (4, 5, 8)); draw(ImageDraw.Draw(im)); a = np.kron(np.asarray(im, float), np.ones((px, px, 1)))
    y, x = np.mgrid[0:h*px, 0:w*px]; dot = np.maximum(np.abs(x % px-(px-1)/2), np.abs(y % px-(px-1)/2)) < px/2-.6; sheet[Y:Y+h*px, X:X+w*px] = a*np.where(dot, 1, .35)[..., None]
def s0(d): x = text(d, 3, 12, "次は", 19, O); x = text(d, x+7, 12, "3番駅", 21, W); text(d, x+8, 12, "到着", 19, G)
def s1(d): x = icon(d, "sun", 2, 12); x = text(d, x, 12, "天気", 19, O); x = text(d, x+6, 12, "晴れ", 19, W); text(d, x+6, 12, "24℃", 19, C)
def s2(d): x = icon(d, "cloud", 2, 12); x = text(d, x, 12, "天気", 19, O); x = text(d, x+6, 12, "くもり", 18, W); text(d, x+3, 12, "19℃", 18, C)
def s3(d): x = text(d, 3, 12, "駅番号", 19, C); x = text(d, x+6, 12, "3", 22, W); text(d, x+9, 12, "各駅停車", 18, O)
for i, s in enumerate((s0, s1, s2, s3)): put(6, 0, i*152, 170, 24, s)
def front(d): d.rectangle((0, 0, 20, 21), fill=(190, 20, 130)); text(d, 4, 11, "3", 20, W); text(d, 25, 11, "各駅停車", 17, O)
put(6, 0, 620, 96, 22, front)
def square(d): text(d, 4, 8, "次の駅", 16, O); d.rectangle((3, 19, 25, 45), fill=(190, 20, 130)); text(d, 7, 32, "3", 26, W); icon(d, "sun", 31, 27); text(d, 28, 42, "24℃", 12, C)
put(7, 600, 620, 56, 48, square)
put(5, 0, 780, 30, 18, lambda d: text(d, 3, 9, "03", 17, W))      # number on the windscreen
Image.fromarray(sheet.clip(0, 255).astype(np.uint8)).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "screens.png"))

# ---- livery.png: our own artwork for the outside. The side of a car, 15.44 x 2.18 m, in two halves one above the other; below them the front panel and the cab corner
S = 264; LEN, HGT = 15.44, 2.18; SILVER = (182, 185, 190); PINK, VIOLET, TEAL, NAVY, WHITE, ROSE, SUN = (214, 26, 138), (104, 52, 186), (36, 186, 204), (28, 30, 84), (246, 246, 248), (255, 168, 208), (240, 70, 84)
class Pic:
    """drawing in metres, z up"""
    def __init__(s, w, h): s.w, s.h = w, h; s.im = Image.new("RGB", (round(w*S), round(h*S)), SILVER); s.d = ImageDraw.Draw(s.im)
    def p(s, q): return [(x*S, (s.h-z)*S) for x, z in q]
    def poly(s, q, c): s.d.polygon(s.p(q), fill=c)
    def disc(s, x, z, r, c): s.d.ellipse((*s.p([(x-r, z+r)])[0], *s.p([(x+r, z-r)])[0]), fill=c)
    def cloud(s, x, z, w, c):
        for i, (a, b, l) in enumerate(((0, 0, 1), (.18, .13, .6), (-.12, -.13, .7))): r = .055*S; X, Y = s.p([(x+a*w, z+b)])[0]; s.d.rounded_rectangle((X-l*w*S/2, Y-r, X+l*w*S/2, Y+r), r, fill=c)
    def flower(s, x, z, r, turn=0, c=ROSE, edge=PINK):
        for k in range(5):
            a = turn+k*2*np.pi/5; u, v = np.array((np.cos(a), np.sin(a))), np.array((-np.sin(a), np.cos(a))); o = np.array((x, z))
            for m, col in ((1.10, edge), (1, c)):
                s.poly([tuple(o+u*q*r*m+v*w*r*m) for q, w in ((0, 0), (.25, .20), (.55, .33), (.82, .30), (1, .14), (.88, 0), (1, -.14), (.82, -.30), (.55, -.33), (.25, -.20))], col)
        for k in range(5): a = turn+(k+.5)*2*np.pi/5; s.d.line(s.p([(x, z), (x+.36*r*np.cos(a), z+.36*r*np.sin(a))]), fill=PINK, width=max(2, int(r*S*.05)))
        s.disc(x, z, r*.13, (255, 214, 90))
    def petal(s, x, z, r, a): u, v = np.array((np.cos(a), np.sin(a))), np.array((-np.sin(a), np.cos(a))); s.poly([tuple(np.array((x, z))+u*q*r+v*w*r) for q, w in ((-1, 0), (-.3, .5), (.5, .5), (1, .2), (.75, 0), (1, -.2), (.5, -.5), (-.3, -.5))], ROSE)
    def ribbon(s, mid, thick, c, line=True):
        x = np.linspace(-.1, s.w+.1, 700); a = [(q, mid(q)+thick(q)/2) for q in x]; b = [(q, mid(q)-thick(q)/2) for q in x]; s.poly(a+b[::-1], c)
        if line: s.d.line(s.p(a), fill=WHITE, width=int(.022*S))
    def waves(s, z0, rows, r=.24):
        """rows of overlapping round waves, an old Japanese pattern"""
        for k in range(rows, -1, -1):
            for i in range(-1, int(s.w/(2*r))+2):
                x = (i+.5*(k % 2))*2*r; z = z0+k*r*.5-r*.5
                for q, c in ((1, WHITE), (.90, NAVY), (.70, WHITE), (.60, TEAL), (.36, WHITE), (.27, NAVY)): s.disc(x, z, r*q, c)
g = np.random.default_rng(8); W2 = 2*np.pi/LEN; A = Pic(LEN, HGT)
A.disc(5.05, 1.12, .98, SUN)                                                             # sun with clouds
A.poly([(8.9, .3), (10.5, 1.55), (10.9, 1.98), (11.05, 1.93), (11.2, 2.02), (11.4, 1.92), (11.8, 1.50), (13.4, .3)], VIOLET)      # mountain with a snow cap
A.poly([(10.5, 1.55), (10.9, 1.98), (11.05, 1.93), (11.2, 2.02), (11.4, 1.92), (11.8, 1.50), (11.62, 1.58), (11.45, 1.36), (11.25, 1.56), (11.05, 1.30), (10.85, 1.56), (10.68, 1.42)], WHITE)
for x, z, w_ in ((3.9, 1.50, 1.5), (6.1, .98, 1.3), (9.6, 1.62, 1.2), (12.6, 1.30, 1.5), (1.2, 1.82, 1.2), (14.6, 1.80, 1.1)): A.cloud(x, z, w_, WHITE)
A.ribbon(lambda x: .72+.30*np.sin(3*W2*x+.4), lambda x: .34+.14*np.sin(2*W2*x), VIOLET); A.ribbon(lambda x: .56+.30*np.sin(3*W2*x+.1), lambda x: .34+.12*np.sin(4*W2*x+1), PINK); A.ribbon(lambda x: .38+.24*np.sin(3*W2*x-.3), lambda x: .26, TEAL)
A.waves(0, 2)
for x, z, r, t in ((.55, 1.25, .40, .2), (1.02, .72, .24, .9), (2.62, 1.30, .36, .5), (2.95, .74, .26, .1), (3.55, .62, .24, 1.3), (6.72, 1.36, .40, .8), (6.95, .70, .26, .2), (8.75, 1.34, .36, .3), (8.60, .74, .24, 1), (10.10, .60, .22, .4), (12.9, .78, .30, .7), (12.72, 1.62, .24, .2), (14.72, 1.18, .42, .6), (15.1, .62, .22, 0)): A.flower(x, z, r, t, *((WHITE, ROSE) if r < .25 else ()))
for _ in range(46): A.petal(g.uniform(0, LEN), g.uniform(.6, 2.1), g.uniform(.04, .075), g.uniform(0, 6.3))
f = ImageFont.truetype(FONT, int(.54*S))
for x, z in ((4.57, .43), (10.87, .43)): A.disc(x, z, .36, WHITE); A.disc(x, z, .325, PINK); A.d.text(A.p([(x, z)])[0], "桜", font=f, fill=WHITE, anchor="mm")      # "cherry blossom"
front_ = Pic(2.44, .60); front_.poly([(0, 0), (2.44, 0), (2.44, .6), (0, .6)], PINK); front_.ribbon(lambda x: .28+.10*np.sin(5.2*x), lambda x: .18, VIOLET); front_.waves(0, 1, .20)
for x, z, r, t in ((1.22, .34, .24, 1.57), (.86, .27, .13, .4), (1.58, .27, .13, .9)): front_.flower(x, z, r, t)
corner = Pic(.94, .62); corner.poly([(0, 0), (.94, 0), (.94, .62), (0, .62)], PINK); corner.ribbon(lambda x: .30+.08*np.sin(6*x), lambda x: .18, VIOLET); corner.waves(0, 1, .20); corner.flower(.50, .38, .19, .5)
out = Image.new("RGB", (1024, 1024), SILVER); side = A.im.resize((2048, 290), Image.LANCZOS)
out.paste(side.crop((0, 0, 1024, 290)), (0, 0)); out.paste(side.crop((1024, 0, 2048, 290)), (0, 300)); out.paste(front_.im.resize((640, 157), Image.LANCZOS), (0, 600)); out.paste(corner.im.resize((240, 158), Image.LANCZOS), (660, 600))
out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "livery.png"))
