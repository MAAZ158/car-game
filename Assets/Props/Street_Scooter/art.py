# Pictures for the scooter -> art.png (Pillow, run once with normal Python): wheel, headlight, dials, tail light, invented number plate.
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); font = lambda s: ImageFont.truetype("C:/Windows/Fonts/YuGothB.ttc", int(s))
K = 4; A = Image.new("RGB", (512*K, 512*K), (40, 41, 44)); D = ImageDraw.Draw(A)
def R(x, y, w, h, c, r=0): D.rounded_rectangle((x*K, y*K, (x+w)*K, (y+h)*K), r*K, fill=c)
def O(x, y, r, c): D.ellipse(((x-r)*K, (y-r)*K, (x+r)*K, (y+r)*K), fill=c)
O(128, 128, 127, (30, 30, 32)); O(128, 128, 92, (92, 94, 98)); O(128, 128, 88, (178, 180, 184)); O(128, 128, 76, (24, 25, 27)); O(128, 128, 40, (112, 114, 118))      # tyre, rim, gap, brake disc
for i in range(5):
    a = i*2*np.pi/5+.3; u, v = np.array((np.cos(a), np.sin(a))), np.array((-np.sin(a), np.cos(a)))
    for c, k in (((120, 122, 126), 1.35), ((186, 188, 192), 1)): D.polygon([tuple((128+q*u+w*k*v)*K) for q, w in ((10, 9), (80, 13), (80, -13), (10, -9))], fill=c)
O(128, 128, 20, (150, 152, 156)); O(128, 128, 11, (60, 61, 64))
R(256, 0, 256, 96, (206, 212, 216)); R(256, 0, 256, 10, (120, 126, 132)); R(256, 0, 34, 96, (226, 128, 30)); R(478, 0, 34, 96, (226, 128, 30)); O(384, 50, 40, (150, 156, 162)); O(384, 50, 34, (238, 238, 230)); O(384, 50, 13, (178, 184, 190))
[R(300+i*20, 14, 2, 74, (170, 178, 184)) for i in range(9)]; O(384, 50, 26, (240, 240, 232)); O(384, 50, 11, (184, 190, 196))
R(256, 100, 256, 120, (30, 31, 34)); O(384, 164, 52, (150, 152, 156)); O(384, 164, 48, (236, 234, 224))
for i in range(9): a = np.pi*(.85+1.3*i/8); u = np.array((np.cos(a), np.sin(a))); D.line([tuple((np.array((384, 164))+u*r)*K) for r in (36, 45)], fill=(30, 30, 34), width=3*K)
D.line([(384*K, 164*K), (356*K, 142*K)], fill=(214, 40, 30), width=4*K); O(384, 164, 6, (30, 30, 34)); O(310, 190, 11, (52, 160, 80)); O(458, 190, 11, (226, 128, 30))
R(256, 224, 256, 96, (170, 16, 16)); R(256, 224, 44, 96, (226, 118, 28)); R(468, 224, 44, 96, (226, 118, 28)); [R(306, 236+i*15, 156, 4, (206, 40, 34)) for i in range(5)]
R(0, 260, 160, 120, (226, 224, 214), 6); D.text((80*K, 288*K), "さくら", font=font(26*K), fill=(30, 74, 50), anchor="mm"); D.text((80*K, 342*K), "12-34", font=font(48*K), fill=(30, 74, 50), anchor="mm")
A.resize((512, 512), Image.LANCZOS).save(os.path.join(H, "art.png"))
