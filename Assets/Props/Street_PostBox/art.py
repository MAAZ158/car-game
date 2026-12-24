# Pictures for the post boxes -> art.png (Pillow, run once with normal Python). Ordinary words only: mail, letters and cards, large mail, collection times. No company name or logo.
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); font = lambda s: ImageFont.truetype("C:/Windows/Fonts/YuGothB.ttc", int(s))
K = 3; RED, W, INK = (190, 26, 22), (240, 236, 224), (50, 52, 58); A = Image.new("RGB", (512*K, 512*K), RED); D = ImageDraw.Draw(A)
def T(x, y, t, s, c, a="mm"): D.text((x*K, y*K), t, font=font(s*K), fill=c, anchor=a)
def R(x, y, w, h, c, r=0): D.rounded_rectangle((x*K, y*K, (x+w)*K, (y+h)*K), r*K, fill=c)
def mark(x, y, s, c): R(x-s/2, y-s*.5, s, s*.15, c); R(x-s/2, y-s*.2, s, s*.15, c); R(x-s*.075, y-s*.2, s*.15, s*.7, c)      # postal sign
T(120, 46, "郵便", 66, W); mark(120, 118, 58, W); T(120, 186, "POST", 50, W)                               # front of the square box: 0, 0, 240 x 240
for x, t in ((250, "手紙・はがき"), (382, "大きい郵便")):                                                    # slanted plates with notices: 126 x 150
    R(x, 0, 126, 150, (168, 170, 172)); R(x+12, 14, 102, 104, W, 3); R(x+12, 14, 102, 24, (44, 84, 150), 3); T(x+63, 26, t, 13, W); T(x+63, 50, "あつめる時間", 12, INK)
    for i, q in enumerate((("9", "12", "16"), ("10", "13", "17"), ("11", "15", "18"))): y = 64+i*17; R(x+18, y, 90, 14, ((214, 226, 214), (228, 224, 208))[i % 2]); [T(x+33+j*30, y+7, n+":00", 9, INK) for j, n in enumerate(q)]
    R(x, 154, 126, 66, (120, 122, 126)); R(x+14, 172, 98, 30, (18, 18, 20), 3); R(x+14, 168, 98, 6, (196, 198, 200))        # slot
mark(60, 300, 74, W)                                                                                          # side: 10, 250, 100 x 100
R(130, 250, 170, 176, RED); R(142, 258, 146, 26, (20, 16, 16), 5); T(215, 322, "郵便", 54, W); T(215, 382, "POST", 40, W)      # round box: slot and words, 130, 250, 170 x 176
R(310, 250, 200, 262, RED); R(318, 258, 184, 246, (150, 18, 16), 6); R(323, 263, 174, 236, RED, 5); R(340, 290, 140, 88, W, 3); T(410, 306, "あつめる時間", 17, INK); [T(410, 330+i*19, t, 14, INK) for i, t in enumerate(("9:00   13:00", "11:00   17:00"))]      # door, 310, 250, 200 x 262
D.ellipse((396*K, 410*K, 424*K, 438*K), fill=(180, 160, 110)); R(407, 416, 6, 16, (20, 16, 16)); R(350, 456, 120, 10, (120, 14, 12), 3)
A.resize((512, 512), Image.LANCZOS).save(os.path.join(H, "art.png"))
