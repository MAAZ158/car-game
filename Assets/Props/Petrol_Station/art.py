# Paints signs_art.png (pump fronts, labels, price board, shop goods). Run once with normal Python (needs Pillow and a Japanese font), build.py only reads the picture.
# All words are plain ones: regular, high-octane, diesel, self-service, welcome, no open flames, staff only, open. No brands, everything drawn here.
import os, random
from PIL import Image, ImageDraw, ImageFont
N = 1024; im = Image.new("RGB", (N, N), (60, 70, 82)); d = ImageDraw.Draw(im); FONT = "C:/Windows/Fonts/YuGothB.ttc"
W, K, BLUE, RED, YEL, GRN, SLATE, CY = (242, 242, 238), (24, 25, 28), (28, 98, 178), (206, 32, 36), (240, 186, 24), (26, 142, 74), (74, 98, 122), (120, 235, 245)
def text(t, box, col, s=900, vertical=False):
    x0, y0, x1, y1 = box
    if vertical:
        h = (y1-y0)/len(t); [text(c, (x0, y0+i*h+2, x1, y0+(i+1)*h-2), col, s) for i, c in enumerate(t)]; return
    while True:
        f = ImageFont.truetype(FONT, s); b = d.textbbox((0, 0), t, font=f)
        if b[2]-b[0] <= x1-x0 and b[3]-b[1] <= y1-y0: break
        s -= 1 if s < 60 else 8
    d.text(((x0+x1-b[0]-b[2])/2, (y0+y1-b[1]-b[3])/2), t, col, font=f)
R = lambda x0, y0, x1, y1, c, r=0: d.rounded_rectangle((x0, y0, x1, y1), r, c)
# pump front, 0..420 x 0..560 = 0.92 x 1.33 m: black console with screen, white panel with a blue wave
R(0, 0, 420, 560, W); d.polygon([(0, 470)]+[(x, 470-105*(x/420)**.6) for x in range(0, 421, 12)]+[(420, 560), (0, 560)], BLUE); R(302, 300, 305, 560, (170, 175, 180))
R(0, 0, 302, 300, K); R(306, 0, 420, 300, (34, 35, 39)); R(18, 16, 186, 142, (10, 12, 18), 6); R(24, 22, 180, 136, (22, 62, 128), 4); text("いらっしゃいませ", (30, 26, 174, 52), W)
for i, (t, c) in enumerate((("レギュラー", RED), ("ハイオク", YEL), ("軽油", GRN))): R(30, 58+26*i, 102, 80+26*i, c, 3); text(t, (33, 61+26*i, 99, 77+26*i), W); text(("172", "183", "151")[i], (112, 60+26*i, 170, 79+26*i), CY)
R(204, 22, 286, 60, (10, 12, 14), 4); text("20.00", (210, 27, 280, 55), (255, 90, 70)); R(204, 68, 286, 106, (10, 12, 14), 4); text("3440", (210, 73, 280, 101), (255, 90, 70)); text("円", (214, 112, 240, 136), W); text("給油中", (242, 114, 288, 134), CY)
R(18, 160, 186, 226, (92, 98, 106), 5); R(28, 170, 176, 216, (44, 48, 54), 4); text("カード", (60, 176, 144, 194), W); R(50, 200, 154, 207, (8, 8, 8), 3)
for i in range(12): x, y = 208+27*(i % 3), 160+22*(i//3); R(x, y, x+20, y+15, (180, 184, 188) if i != 9 else RED, 3)
R(18, 252, 284, 292, RED, 5); text("火気厳禁", (40, 257, 262, 288), W); text("セルフ", (30, 316, 280, 400), BLUE); text("給油", (318, 318, 408, 356), BLUE); R(318, 14, 408, 48, RED, 4); text("レギュラー", (322, 18, 404, 44), W); R(332, 62, 394, 280, (14, 14, 16), 12)
# crown label 420..1024 x 0..96, plates 1-4, fuel tags
R(420, 0, 1024, 96, W); [(R(432+198*i, 12, 618+198*i, 84, c, 8), text(t, (442+198*i, 22, 608+198*i, 74), W)) for i, (t, c) in enumerate((("レギュラー", RED), ("ハイオク", YEL), ("軽油", GRN)))]
for i in range(4): R(420+100*i, 96, 520+100*i, 196, SLATE); R(428+100*i, 104, 512+100*i, 188, W, 40); text(str(i+1), (446+100*i, 118, 494+100*i, 174), BLUE)
for i, (t, c) in enumerate((("ハイオク", YEL), ("軽油", GRN))): R(820+100*i, 96, 920+100*i, 196, c); text(t, (826+100*i, 112, 914+100*i, 180), W)
# welcome banner 420..1024 x 196..276, staff door 420..560 x 276..320, open sign
R(420, 196, 1024, 276, BLUE); text("いらっしゃいませ", (450, 204, 994, 268), W); R(420, 276, 580, 326, W); text("従業員専用", (428, 282, 572, 320), RED); R(580, 276, 740, 326, RED); text("営業中", (592, 281, 728, 321), W); R(740, 276, 1024, 326, GRN); text("入口", (820, 281, 944, 321), W)
# no open flames, upright 420..520 x 326..726; price board labels 520..820 x 326..786 (the numbers are neon)
R(420, 326, 520, 726, W); R(426, 332, 514, 720, RED, 8); text("火気厳禁", (436, 342, 504, 710), W, vertical=True)
R(520, 326, 820, 786, (18, 22, 30)); [(R(532, 338+152*i, 808, 394+152*i, c, 6), text(t, (548, 344+152*i, 792, 388+152*i), W)) for i, (t, c) in enumerate((("レギュラー", RED), ("ハイオク", YEL), ("軽油", GRN)))]
# self-service poster 820..1024 x 326..626
R(820, 326, 1024, 626, W); R(820, 326, 1024, 396, BLUE); text("セルフ給油", (832, 336, 1012, 386), W)
for i, (t, c) in enumerate((("油種を選ぶ", RED), ("給油する", YEL), ("支払い", GRN))): y = 408+72*i; d.ellipse((830, y+6, 878, y+54), c); text(str(i+1), (844, y+16, 864, y+44), W); text(t, (888, y+14, 1016, y+46), K)
# shop goods 0..420 x 560..1024: four shelves; drinks fridge 520..1024 x 786..1024
g = random.Random(5); C = [(214, 60, 56), (242, 190, 60), (70, 150, 90), (60, 120, 190), (236, 236, 230), (226, 130, 60), (150, 90, 160), (90, 190, 200)]
R(0, 560, 420, 1024, (226, 224, 216))
for s in range(4):
    y = 560+116*(s+1); x = 6; d.rectangle((0, y-8, 420, y), (120, 126, 134))
    while x < 400: w, h, c = g.randint(20, 40), g.randint(54, 92), g.choice(C); w = min(w, 414-x); R(x, y-8-h, x+w, y-8, c, 4); R(x+4, y-h+8, x+w-4, y-h+26, W, 2); x += w+3
R(420, 726, 520, 1024, SLATE); R(520, 786, 1024, 1024, (30, 36, 44))
for q in range(3):
    R(526+166*q, 792, 684+166*q, 1018, (205, 232, 244), 4)
    for s in range(3):
        y = 792+74*(s+1); d.rectangle((526+166*q, y-5, 684+166*q, y), (130, 140, 150))
        for i in range(8): x = 531+166*q+19*i; c = C[(i//2+s*3+q) % 8]; R(x, y-52, x+15, y-5, c, 4); R(x+4, y-62, x+11, y-50, c, 2); R(x+2, y-38, x+13, y-24, W)
im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "signs_art.png"), optimize=True)
