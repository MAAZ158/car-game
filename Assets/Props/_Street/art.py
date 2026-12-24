# Paints street_art.png (signs) and street_glass.png (see-through pictures of the bus stop). Run once with normal Python (needs Pillow and a Japanese font); street.py only reads the pictures.
# Words: 桜通り (cherry street), 桜町三丁目 (an invented stop), 止まれ (stop). No brands, nothing copied from the photos.
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); FONT = "C:/Windows/Fonts/YuGothB.ttc"
WHITE, BLUE, RED, BROWN = (238, 238, 232), (28, 62, 140), (186, 28, 32), (62, 44, 38)
def text(d, box, t, col, stroke=0):
    x0, y0, x1, y1 = box
    for s in range(200, 8, -2):
        f = ImageFont.truetype(FONT, s); b = d.textbbox((0, 0), t, font=f, stroke_width=stroke)
        if b[2]-b[0] <= x1-x0 and b[3]-b[1] <= y1-y0: break
    d.text(((x0+x1-b[0]-b[2])/2, (y0+y1-b[1]-b[3])/2), t, col, font=f, stroke_width=stroke, stroke_fill=col)
def bus(d, cx, cy, r, disc, ink):
    d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=disc) if disc else None; q = lambda a, b, c, e, k, **o: d.rounded_rectangle((cx+a*r, cy+b*r, cx+c*r, cy+e*r), k*r, **o)
    q(-.52, -.56, .52, .42, .16, fill=ink); q(-.40, -.38, .40, .04, .06, fill=disc or RED); q(-.42, .36, -.20, .60, .05, fill=ink); q(.20, .36, .42, .60, .05, fill=ink)
    for s in (-1, 1): d.ellipse((cx+(s*.32-.08)*r, cy+.14*r, cx+(s*.32+.08)*r, cy+.30*r), fill=disc or RED)
im = Image.new("RGB", (1024, 512), (120, 122, 124)); d = ImageDraw.Draw(im)
d.rectangle((0, 0, 255, 95), fill=WHITE); d.rounded_rectangle((5, 5, 250, 90), 8, outline=BLUE, width=4); text(d, (20, 16, 236, 80), "桜通り", BLUE)
d.rectangle((0, 100, 419, 163), fill=BROWN); text(d, (30, 108, 390, 156), "桜町三丁目", WHITE)
d.rectangle((440, 0, 679, 207), fill=RED); d.line([(462, 13), (658, 13), (560, 183), (462, 13), (658, 13)], fill=WHITE, width=6, joint="curve"); text(d, (500, 30, 620, 84), "止まれ", WHITE, 1)
d.rectangle((700, 0, 875, 419), fill=(236, 236, 230)); d.rectangle((700, 0, 875, 139), fill=RED); bus(d, 788, 70, 74, None, WHITE); text(d, (710, 148, 866, 180), "桜町三丁目", (40, 40, 44))
d.rectangle((700, 188, 875, 196), fill=(52, 50, 48)); d.rectangle((700, 328, 875, 336), fill=(52, 50, 48))
for y in range(208, 320, 10): d.line((718, y, 858, y), fill=(90, 90, 94), width=2)
for x in (718, 764, 811, 858): d.line((x, 208, x, 318), fill=(90, 90, 94), width=2)
d.rectangle((880, 0, 943, 95), fill=(222, 170, 20)); d.ellipse((894, 44, 930, 80), fill=(40, 40, 42)); d.ellipse((901, 51, 923, 73), fill=RED); d.rectangle((892, 12, 932, 32), fill=(245, 240, 225))
im.save(os.path.join(HERE, "street_art.png"))
# see-through: red disc for the roof ends, the bus is left open so the light behind it shows
g = Image.new("RGBA", (512, 512), (247, 176, 194, 0)); d = ImageDraw.Draw(g)
bus(d, 384, 100, 62, RED+(255,), RED+(0,))
g.save(os.path.join(HERE, "street_glass.png"))
