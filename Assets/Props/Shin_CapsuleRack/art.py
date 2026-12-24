# Pictures for the capsule machines -> art.png (Pillow, run once with normal Python). Own drawing, ordinary words: capsule, one turn, yen.
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); font = lambda s: ImageFont.truetype("C:/Windows/Fonts/YuGothB.ttc", int(s))
K = 3; A = Image.new("RGB", (1024*K, 1024*K), (210, 208, 200)); g = np.random.default_rng(5)
PAINT = ((200, 34, 34), (236, 178, 28), (48, 142, 206), (44, 146, 66), (222, 104, 152), (226, 112, 30)); TOY = ((214, 40, 44), (44, 118, 206), (244, 196, 40), (50, 160, 76), (236, 120, 170), (240, 130, 40), (120, 84, 190))
def capsule(im, x, y, r, c, a):
    """ball with a coloured and a clear half"""
    n = int(2*r); Y, X = np.mgrid[0:n, 0:n]; u, v = (X+.5-r)/r, (Y+.5-r)/r; d = np.hypot(u, v); z = np.sqrt(np.clip(1-d*d, 0, 1)); s = u*np.cos(a)+v*np.sin(a); L = np.clip(.62+.38*(-.45*u-.6*v+.65*z), 0, 1.1)[..., None]
    toy = np.array(TOY[g.integers(7)]); clear = np.where((np.hypot(u+.42*np.cos(a), v+.42*np.sin(a)) < .34)[..., None], toy, np.array((226, 232, 234))); p = np.where((s > 0)[..., None], np.array(c), clear)*L
    p = np.where((np.abs(s) < .05)[..., None], p*.7, p); p = np.where((np.hypot(u+.38, v+.46) < .16)[..., None], 250, p); p = np.where((d > .93)[..., None], p*.72, p)
    im.paste(Image.fromarray(p.clip(0, 255).astype(np.uint8)), (int(x-r), int(y-r)), Image.fromarray(((d < 1)*255).astype(np.uint8)))
for k in range(2):                                                      # what is behind the clear front: left side, front, right side in one strip
    W, h = 1024*K, 300*K; y, x = np.mgrid[0:h, 0:W]; b = np.array((236, 214, 176))*(1.02-.45*(y/h))[..., None]; im = Image.fromarray(b.clip(0, 255).astype(np.uint8)); r = 47*K
    for j in range(5, -1, -1):
        for i in range(13):
            if j == 5 and g.random() < .55: continue
            capsule(im, (i*86+(j % 2)*43-10+g.uniform(-8, 8))*K, h-(20+j*42+g.uniform(-7, 7))*K, r, TOY[g.integers(7)], g.uniform(0, 6.3))
    gl = Image.new("L", im.size, 0); d = ImageDraw.Draw(gl)
    for a, w, o in ((330, 46, 46), (400, 16, 34), (90, 40, 34), (900, 40, 34)): d.polygon([((a+70)*K, 0), ((a+70+w)*K, 0), ((a+w-50)*K, h), ((a-50)*K, h)], fill=o)
    im.paste((255, 255, 255), (0, 0), gl); A.paste(im, (0, k*302*K))
D = ImageDraw.Draw(A)
for i, c in enumerate(PAINT):                                           # lower half of a machine, 336 x 197 px = .545 x .32 m
    X, Y = (i % 3)*340*K, (608+(i//3)*202)*K; e = lambda *q: [X+q[0]*K, Y+q[1]*K, X+q[2]*K, Y+q[3]*K]; dark = tuple(int(q*.62) for q in c); D.rectangle(e(0, 0, 336, 197), fill=c)
    D.ellipse(e(78, 20, 182, 124), fill=(244, 240, 228)); D.ellipse(e(84, 26, 176, 118), fill=dark)      # round the knob
    D.ellipse(e(222, 22, 274, 74), fill=(150, 152, 156)); D.ellipse(e(227, 27, 269, 69), fill=(206, 208, 210)); D.rectangle(e(245, 33, 251, 63), fill=(24, 24, 26))
    D.rounded_rectangle(e(200, 104, 300, 184), 8*K, fill=dark); D.rounded_rectangle(e(207, 111, 293, 180), 5*K, fill=(26, 24, 26)); D.rounded_rectangle(e(207, 111, 293, 130), 5*K, fill=(60, 58, 60))
    D.rounded_rectangle(e(24, 134, 186, 186), 6*K, fill=(244, 240, 228)); D.text((X+105*K, Y+150*K), "カプセル", font=font(27*K), fill=dark, anchor="mm"); D.text((X+105*K, Y+174*K), "1かい %d円" % ((300, 200, 400, 300, 200, 500)[i]), font=font(17*K), fill=(40, 40, 44), anchor="mm")
A.resize((1024, 1024), Image.LANCZOS).save(os.path.join(H, "art.png"))
