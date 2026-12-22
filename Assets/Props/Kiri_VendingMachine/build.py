# Kiri_VendingMachine: snack machine with a lit sign, one mesh and three colour maps (yellow, light blue, pink). Sides and back stay plain, the front has the detail.
# Kiri_Vending.png (1024 px): the painted front, 20 snack packs, shelf strip, backdrop, side, back, flat colours. All snacks are made up. The only writing is on the sign: lettering.png, 'vending machine' in Japanese.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriLamps"))
from kit import *
N = 1024; W, Z0, Z1 = 1.25, .07, 1.83                                   # cabinet width, bottom and top
BODY = [(.96, .77, .22), (.52, .78, .91), (.95, .62, .74)]; DEEP = [(.80, .55, .10), (.25, .53, .72), (.78, .36, .52)]
CREAM, WHITE, DARK, BROWN, CORAL = (.98, .91, .78), (.95, .94, .92), (.13, .12, .13), (.45, .26, .15), (.82, .34, .20)
# regions: x, y (pixels, from the bottom left), width, height, units across
REG = {"front": (0, 213, 576, 811, W), "side": (4, 4, 200, 200, 1), "back": (208, 4, 200, 200, 1), "back_wall": (576, 112, 448, 188, 1), "shelf": (576, 8, 448, 40, 8)}
for i in range(20): REG["pack%d" % i] = (576+112*(i % 4), 880-144*(i//4), 112, 144, 1)
for i, n in enumerate(("body", "deep", "white", "dark", "metal", "grey", "inside")): REG[n] = (412+40*(i % 4), 4+40*(i//4), 40, 40, 1)
def T(n, a, b):
    """uv in region n: a, b = 0..1 across and up (a little inside the edge)"""
    x, y, w, h, _ = REG[n]; return ((x+1.5+a*(w-3))/N, (y+1.5+b*(h-3))/N)
F = lambda x, z: T("front", x/W+.5, (z-Z0)/(Z1-Z0))

def rr(cx, cy, w, h, r=0, t=0):
    def f(x, y):
        x, y = x-cx, y-cy; x, y = x*cos(t)+y*sin(t), y*cos(t)-x*sin(t); a, b = np.abs(x)-w/2+r, np.abs(y)-h/2+r
        return np.hypot(np.maximum(a, 0), np.maximum(b, 0))+np.minimum(np.maximum(a, b), 0)-r
    return f
def el(cx, cy, a, b=None, t=0):
    b = b or a
    def f(x, y): x, y = x-cx, y-cy; return (np.hypot((x*cos(t)+y*sin(t))/a, (y*cos(t)-x*sin(t))/b)-1)*min(a, b)
    return f
def line(pts, w):
    def f(x, y):
        d = 1e9
        for (a, b), (c, e) in zip(pts, pts[1:]):
            k = np.clip(((x-a)*(c-a)+(y-b)*(e-b))/((c-a)**2+(e-b)**2+1e-12), 0, 1); d = np.minimum(d, np.hypot(x-a-k*(c-a), y-b-k*(e-b)))
        return d-w/2
    return f
def star(cx, cy, r): return lambda x, y: (np.hypot(x-cx, y-cy)-r*(.74+.26*np.cos(5*(np.arctan2(y-cy, x-cx)-pi/2))))*.7
def pretzel(cx, cy, s):
    h = [(.45, -.5), (.08, -.02), (-.14, .28), (-.42, .56), (-.8, .38), (-.78, -.12), (-.45, -.58), (0, -.74)]; p = h+[(-x, y) for x, y in h[-2::-1]]; q = []
    for i in range(len(p)-1):                                           # smooth curve through the points
        a, b, c, d = (np.array(p[min(max(j, 0), len(p)-1)]) for j in range(i-1, i+3))
        q += [.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for t in (0, .33, .67)]
    return line([(cx+s*x, cy+s*y) for x, y in q+[np.array(p[-1])]], s*.27)

class Art:
    """paints shapes given as distances (negative inside) in one region at a time, edges smoothed"""
    def __init__(s): s.rgb, s.a, s.h = np.zeros((N, N, 3)), np.zeros((N, N)), np.full((N, N), .5)
    def on(s, n, reg=None):
        x, y, w, h, units = reg or REG[n]; s.k = w/units; s.box = slice(y, y+h), slice(x, x+w); s.X, s.Y = np.meshgrid((np.arange(w)+.5)/s.k, (np.arange(h)+.5)/s.k); s.top = h/s.k; return s
    def put(s, shape, col, h=None, a=1):
        c = np.clip(.5-shape(s.X, s.Y)*s.k, 0, 1)*a; r = s.rgb[s.box]; r[:] = r*(1-c[..., None])+np.array(col)*c[..., None]; al = s.a[s.box]; al[:] = np.maximum(al, c)
        if h is not None: g = s.h[s.box]; g[:] = g*(1-c)+h*c
        return s
    def fill(s, col, h=.5): return s.put(lambda x, y: x*0-9, col, h)
    def shade(s, m): s.rgb[s.box] *= m[..., None]; return s
    def face(s, x, y, r, col=DARK):
        for i in (-1, 1): s.put(el(x+i*r, y, r*.2, r*.27), col).put(el(x+i*r*1.5, y-r*.45, r*.26, r*.17), (.95, .5, .5), a=.75)
        return s.put(line([(x+r*.42*sin(t), y-r*.18-r*.32*cos(t)) for t in (-1.3, -.6, 0, .6, 1.3)], r*.15), col)
    def motif(s, k, x, y, r):
        """0 sticks, 1 crisps, 2 cookie, 3 candy, 4 berries, 5 star, 6 pretzel, 7 noodle bowl, 8 chocolate"""
        if k == 0:
            for i, q in ((-.5, .55), (-.17, .85), (.17, .7), (.5, .9)): s.put(line([(x+i*r-.12*r, y-r*.8), (x+i*r+.12*r, y+r*q)], r*.2), (.90, .68, .38)).put(line([(x+i*r-.06*r, y-r*.4), (x+i*r+.12*r, y+r*q)], r*.25), (.36, .18, .11))
        elif k == 1:
            for i, j, t in ((-.4, .25, .5), (.4, .3, -.4), (0, -.3, .1)): s.put(el(x+i*r, y+j*r, r*.62, r*.42, t), (.78, .52, .14)).put(el(x+i*r, y+j*r+.03*r, r*.55, r*.35, t), (.97, .80, .36))
        elif k == 2:
            s.put(el(x, y, r*.85), (.58, .34, .16)).put(el(x, y+.03*r, r*.77), (.83, .58, .31))
            for i, j in ((-.35, .3), (.25, .42), (.45, -.1), (-.05, -.02), (-.45, -.25), (.12, -.48)): s.put(el(x+i*r, y+j*r, r*.13), (.32, .17, .10))
        elif k == 3:
            for i in (-1, 1): s.put(line([(x+i*r*.5, y), (x+i*r*.95, y+r*.32), (x+i*r*.95, y-r*.32), (x+i*r*.5, y)], r*.16), (.95, .45, .5))
            s.put(el(x, y, r*.58), (.95, .45, .5)).put(line([(x-r*.3, y-r*.3), (x+r*.3, y+r*.3)], r*.18), WHITE)
        elif k == 4:
            for i, j, c in ((-.4, .1, (.86, .22, .25)), (.4, .15, (.86, .22, .25)), (0, -.4, (.93, .36, .36))): s.put(el(x+i*r, y+j*r, r*.4), c).put(el(x+(i-.12)*r, y+(j+.14)*r, r*.1), WHITE)
            s.put(line([(x-.4*r, y+.45*r), (x, y+.85*r), (x+.4*r, y+.5*r)], r*.1), (.3, .55, .25))
        elif k == 5: s.put(star(x, y, r*.95), (.97, .78, .25))
        elif k == 6: s.put(pretzel(x, y-.01, r), (.50, .27, .12)).put(lambda a, b: pretzel(x, y, r)(a, b)+r*.06, (.80, .50, .25))
        elif k == 7:
            for i in (-.35, 0, .35): s.put(line([(x+i*r, y+r*.35), (x+(i+.12)*r, y+r*.6), (x+i*r, y+r*.9)], r*.09), WHITE)
            s.put(lambda a, b: np.maximum(el(x, y+.15*r, r*.85)(a, b), b-y-.15*r), (.85, .25, .2)).put(rr(x, y+.17*r, r*1.8, r*.16, r*.07), WHITE)
        else:
            s.put(rr(x, y, r*1.5, r*1.3, r*.1, .15), (.33, .17, .10))
            for i in (-.36, .36):
                for j in (-.3, .3): s.put(rr(x+i*r-j*r*.15, y+j*r+i*r*.15, r*.55, r*.45, r*.08, .15), (.48, .27, .16))
        return s

PACKS = "bpbppb" "pcpbpp" "ppcpbp"                                      # per shelf from the top: b box, p pouch, c cup
MOTIF = [0, 1, 8, 2, 4, 0, 6, 7, 3, 2, 5, 1, 4, 6, 7, 1, 8, 3]
WRAP = [(.93, .50, .60), (.90, .30, .25), (.30, .55, .36), (.38, .62, .82), (.96, .78, .28), (.62, .45, .72), (.95, .58, .25), (.55, .78, .72)]
def paint(k):
    """the sheet in colour k; shapes and heights are the same for all three, so they share the normal and roughness maps"""
    A = Art(); body, deep = BODY[k], DEEP[k]
    for n, c in (("body", body), ("deep", deep), ("white", WHITE), ("dark", DARK), ("metal", (.68, .69, .71)), ("grey", (.42, .42, .44)), ("inside", (.80, .74, .68))): A.on(n).fill(c)
    A.on("side").fill(body); A.put(rr(.115, .5, .012, 2), deep, .3); A.shade(.90+.1*np.clip(A.Y/.12, 0, 1))                    # door joint near the front, a little dirt at the foot
    A.on("back").fill(body).put(rr(.5, .5, .84, .88, .03), deep, .3).put(rr(.5, .5, .825, .868, .025), body, .5)
    for i in range(6): A.put(rr(.5, .14+.03*i, .5, .013, .006), deep, .2)
    A.shade(.90+.1*np.clip(A.Y/.12, 0, 1))
    # front, metres from the bottom left corner of the cabinet; p(x, z) turns model coordinates into these
    A.on("front").fill(body); p = lambda x, z: (x+W/2, z-Z0)
    A.put(rr(*p(0, .775), 2, .009), deep, .2)                            # joint between the door and the coin section
    A.put(rr(*p(-.105, 1.2675), .95, .955, .03), WHITE, .7)                # window frame
    A.put(rr(*p(-.318, .57), .444, .32, .03), deep, .5).put(rr(*p(-.318, .57), .43, .306, .025), CREAM, .6)                  # picture panel
    x, y = p(-.318, .57); A.motif(1, x-.135, y+.045, .068).motif(6, x+.135, y+.05, .07).motif(7, x, y+.035, .095)
    for i in range(7): A.motif(5, x-.18+.06*i, y-.115, .017) if i % 2 else A.put(el(x-.18+.06*i, y-.115, .011), CORAL)
    A.face(x, y+.02, .035, WHITE)
    A.motif(6, *p(.505, 1.655), .075); A.motif(2, *p(.50, 1.44), .045); A.motif(3, *p(.51, 1.27), .055); A.put(star(*p(.50, 1.11), .058), WHITE).motif(5, *p(.50, 1.11), .045)   # stickers beside the window
    A.put(rr(*p(.505, .87), .10, .05, .025), (.42, .42, .44), .7).put(rr(*p(.505, .87), .06, .018, .009), DARK, .3)               # door lock
    A.put(rr(*p(.125, .73), .14, .05, .008), DARK, .6).put(rr(*p(.125, .73), .10, .022, .003), (.35, .85, .55), .6)              # price display
    A.put(rr(*p(.13, .60), .16, .185, .035), (.95, .56, .25), .8).put(rr(*p(.13, .607), .10, .115, .02), WHITE, .7); A.face(*p(.13, .615), .028)   # card reader
    A.put(rr(*p(.285, .62), .12, .12, .012), DARK, .8).put(rr(*p(.285, .625), .08, .05, .005), (.42, .42, .44), .7).put(rr(*p(.285, .625), .066, .012), (.03, .03, .03), .2)   # note slot
    A.put(rr(*p(.46, .665), .20, .17, .05), DARK, .6).put(rr(*p(.42, .715), .055, .012, .004), (.7, .7, .72), .3)                  # coin panel and slot
    A.put(rr(*p(-.065, .28), .70, .20, .02), (.42, .42, .44), .7)            # tray surround
    for i in range(24): A.put(rr(*p(-.41+.03*i, .125), .014, .035, .006), DARK, .2)     # air grille
    def pack(x, z, w, h, t, col, m):                                     # snack stickers in the corners
        x, y = p(x, z); A.put(rr(x, y, w+.014, h+.014, .012, t), WHITE, .55).put(rr(x, y, w, h, .008, t), col, .55).motif(m, x, y+h*.12, w*.36); A.face(x+h*.27*sin(t), y-h*.27*cos(t), w*.17)
    pack(-.50, .235, .13, .20, .15, (.88, .30, .27), 0); pack(.44, .30, .17, .24, -.12, [(.38, .62, .82), (.96, .78, .28), (.55, .78, .72)][k], 1)
    A.shade(.88+.12*np.clip(A.Y/.10, 0, 1))
    A.on("back_wall").fill((.98, .88, .80)); A.shade(.86+.14*A.Y/A.top)
    A.on("shelf").fill(WHITE, .5)                                        # 8 price tags and buttons
    for i in range(8): A.put(rr(i+.5, .52, .56, .20, .03), CORAL if i % 3 else BROWN, .5).put(rr(i+.5, .52, .34, .05), CREAM, .5).put(el(i+.5, .22, .23, .12), DARK, .9).put(el(i+.5, .235, .13, .05), (.38, .38, .4), .9)
    for i in range(18):
        c = np.array(WRAP[(i*3+i//6+2*k) % 8]); t = PACKS[i]; A.on("pack%d" % i).fill(c); H = A.top
        if t == "p":
            for y in (.045, H-.045): A.put(rr(.5, y, 2, .09), c*.8, .4)
            for j in range(12): A.put(rr(.04+.084*j, .045, .02, .09), c*.95, .6).put(rr(.04+.084*j, H-.045, .02, .09), c*.95, .6)
        if t == "c": A.put(rr(.5, H-.06, 2, .12), WHITE, .7).put(rr(.5, .12, 2, .06), WHITE)
        if t == "b": A.put(rr(.5, .5*H, .90, H-.10, .03), np.minimum(c*1.12, 1), .55)
        A.put(el(.5, .60*H, .41, .37), CREAM, .55).motif(MOTIF[i], .5, .60*H, .30)
        if i % 2: A.face(.5, .25*H, .15)
        else: A.put(rr(.5, .20*H, .64, .13, .04), WHITE).put(rr(.5, .20*H, .44, .04, .02), c*.75)
        A.shade(.86+.14*np.sin(pi*np.clip(A.X, 0, 1))**.6)
    return np.dstack([A.rgb, np.ones((N, N)), A.h])
texture("Kiri_Vending.png", N, lambda u, v: paint(0))
for k, n in ((1, "Blue"), (2, "Pink")): write_png(os.path.join(TEX, "Kiri_Vending_%s.png" % n), paint(k)[..., :4])
SW, SH = 1.09, .27                                                     # lit sign face
def sign(u, v):
    A = Art(); A.rgb[:] = CORAL; A.on("", (0, 0, N, 256, SW)); A.top = 256/A.k; y = A.top/2
    im = bpy.data.images.load(os.path.join(ROOT, "lettering.png")); im.colorspace_settings.name = "Non-Color"; w, h = im.size    # white on black: "vending machine" in Japanese
    m = np.array(im.pixels[:]).reshape(h, w, -1)[..., 0]; bpy.data.images.remove(im); r, c = (256-h)//2, (N-w)//2; A.a[r:r+h, c:c+w] = m
    A.motif(6, .085, y, .062).motif(3, SW-.073, y, .046)
    for q in (.018, A.top-.018): A.put(rr(SW/2, q, SW-.06, .008, .004), CORAL)
    px = np.dstack([A.rgb, A.a, np.full((N, N), .5)])[:256]; return np.repeat((px[:, ::2]+px[:, 1::2])/2, 2, 0)          # 512 px square, stretched back by the uvs
texture("Kiri_Vending_Sign.png", 512, sign)

B, G, M = Faces(), Faces(), Faces()                                    # Body, Light, Mark
sw = lambda n: [T(n, .5, .5)]*4
def quad(x0, x1, z0, z1, y, uv, f=B, up=(), dn=()):
    """upright face towards the front; up, dn: extra points along the top and bottom edge, where neighbours have corners"""
    p = [(x0, z0), *((x, z0) for x in dn), (x1, z0), (x1, z1), *((x, z1) for x in up[::-1]), (x0, z1)]; f.add([(x, y, z) for x, z in p], [uv(x, z) for x, z in p], -Y)
def slab(x0, x1, z0, z1, y0, y1, uv, side, faces="tblr", back=False):
    """a raised piece: front at y0, sides back to y1"""
    quad(x0, x1, z0, z1, y0, uv)
    for c, a, b, n in (("t", (x0, z1), (x1, z1), Z), ("b", (x0, z0), (x1, z0), -Z), ("l", (x0, z0), (x0, z1), -X), ("r", (x1, z0), (x1, z1), X)):
        if c in faces: B.add([(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], sw(side), n)
def hole(x0, x1, z0, z1, y0, y1, side):
    """the four inner walls of an opening"""
    for a, b, n in (((x0, z1), (x1, z1), -Z), ((x0, z0), (x1, z0), Z), ((x0, z0), (x0, z1), X), ((x1, z0), (x1, z1), -X)):
        B.add([(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], sw(side), n)
h, D = W/2, .70
# cabinet: plain sides, back, top, underside
for s in (-1, 1): B.add([(s*h, 0, Z0), (s*h, D, Z0), (s*h, D, Z1), (s*h, 0, Z1)], [T("side", a, b) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], X*s)
B.add([(-h, D, Z0), (h, D, Z0), (h, D, Z1), (-h, D, Z1)], [T("back", a, b) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], Y)
B.add([(-h, 0, Z1), (h, 0, Z1), (h, D, Z1), (-h, D, Z1)], sw("body"), Z); B.add([(-h, 0, Z0), (h, 0, Z0), (h, D, Z0), (-h, D, Z0)], sw("dark"), -Z)
# front with two openings: tray and window
a0, a1, t0, t1 = -.385, .255, .21, .35; x0, x1, w0, w1 = -.545, .335, .825, 1.71
quad(-h, h, Z0, t0, 0, F, up=(a0, a1)); quad(-h, a0, t0, t1, 0, F); quad(a1, h, t0, t1, 0, F); quad(-h, h, t1, w0, 0, F, up=(x0, x1), dn=(a0, a1))
quad(-h, x0, w0, w1, 0, F); quad(x1, h, w0, w1, 0, F); quad(-h, h, w1, Z1, 0, F, dn=(x0, x1))
# window: raised frame, inner walls, back wall
o0, o1, v0, v1, f = -.58, .37, .79, 1.745, -.02
for q, n in ((((o0, v1), (o1, v1), (x1, w1), (x0, w1)), Z), (((o0, v0), (o1, v0), (x1, w0), (x0, w0)), -Z), (((o0, v0), (o0, v1), (x0, w1), (x0, w0)), -X), (((o1, v0), (o1, v1), (x1, w1), (x1, w0)), X)):
    B.add([(x, f, z) for x, z in q], [F(x, z) for x, z in q], -Y); B.add([(x, y, z) for (x, z), y in ((q[0], f), (q[1], f), (q[1], 0), (q[0], 0))], sw("white"), n)
hole(x0, x1, w0, w1, f, .15, "inside"); quad(x0, x1, w0, w1, .15, lambda x, z: T("back_wall", (x-x0)/(x1-x0), (z-w0)/(w1-w0)))
# shelves (leaning price strip, top) and snacks
PW = (x1-x0)/6
for r, z in enumerate((1.375, 1.10, .825)):
    s = z+.078; B.add([(x0, .02, z), (x1, .02, z), (x1, .04, s), (x0, .04, s)], [T("shelf", *c) for c in ((0, 0), (1, 0), (1, 1), (0, 1))], -Y)
    B.add([(x0, .04, s), (x1, .04, s), (x1, .15, s), (x0, .15, s)], sw("white"), Z)
    if r < 2: B.add([(x0, .02, z), (x1, .02, z), (x1, .15, z), (x0, .15, z)], sw("inside"), -Z)
    for i in range(6):
        k = r*6+i; t = PACKS[k]; c = x0+(i+.5)*PW; H = (.175 if r else .19)*(1, .93, .97)[k % 3]*(.88 if t == "c" else 1); w = PW*(.40 if t == "b" else .45); e = "pack%d" % k
        # half width, front and back at each height: box straight, cup wider at the top, pouch thin at both ends and fat in the middle
        P3 = {"b": ((0, w, .06, .12), (1, w, .06, .12)), "c": ((0, w*.72, .065, .12), (1, w*.95, .05, .13)), "p": ((0, w, .085, .095), (.45, w*.94, .055, .125), (1, w, .085, .095))}[t]
        for (l, p, y, yb), (m, q, u, ub) in zip(P3, P3[1:]):
            B.add([(c-p, y, s+l*H), (c+p, y, s+l*H), (c+q, u, s+m*H), (c-q, u, s+m*H)], [T(e, .5+a/w/2, b) for a, b in ((-p, l), (p, l), (q, m), (-q, m))], -Y)
            for d in (-1, 1): B.add([(c+d*p, y, s+l*H), (c+d*p, yb, s+l*H), (c+d*q, ub, s+m*H), (c+d*q, u, s+m*H)], [T(e, .5+d*.49, .5)]*4, X*d)
        if t != "p": B.add([(c-q, u, s+H), (c+q, u, s+H), (c+q, ub, s+H), (c-q, ub, s+H)], [T(e, .5, .97)]*4, Z)
# coin section: raised pieces show the painted front
slab(.05, .21, .5075, .6925, -.018, 0, F, "body"); slab(.225, .345, .56, .68, -.012, 0, F, "body"); slab(.055, .195, .705, .755, -.008, 0, F, "body"); slab(.36, .56, .58, .75, -.008, 0, F, "body")
slab(.465, .545, .855, .885, -.01, 0, F, "grey")
def knob(c, r, y0, y1, col, n=8):                                       # round turning handle
    q = [Vector((c[0]+r*cos(2*pi*(j+.5)/n), 0, c[1]+r*sin(2*pi*(j+.5)/n))) for j in range(n)]; B.add([p+Y*y0 for p in q], [T(col, .5, .5)]*n, -Y)
    for i in range(n): a, b = q[i], q[(i+1) % n]; B.add([a+Y*y0, b+Y*y0, b+Y*y1, a+Y*y1], sw(col), (a+b)/2-Vector((c[0], 0, c[1])))
knob((.50, .655), .036, -.016, -.008, "metal"); B.add([(.40, -.02, .625), (.41, -.02, .61), (.515, -.02, .65), (.505, -.02, .67)], [T("deep", .5, .5)]*4, -Y)
B.add([(.505, -.02, .67), (.40, -.02, .625), (.40, -.008, .625), (.505, -.008, .67)], sw("deep"), Z); B.add([(.515, -.02, .65), (.41, -.02, .61), (.41, -.008, .61), (.515, -.008, .65)], sw("deep"), -Z)
# tray: dark opening with a leaning metal flap
hole(a0, a1, t0, t1, 0, .09, "dark"); quad(a0, a1, t0, t1, .09, lambda x, z: T("dark", .5, .5))
B.add([(a0, .035, t0+.03), (a1, .035, t0+.03), (a1, .008, t1), (a0, .008, t1)], sw("metal"), -Y); slab(-.16, .03, t0+.03, t0+.048, .006, .035, lambda x, z: T("grey", .5, .5), "grey")
# sign box on top, open at the front around the lit face
g0, g1, gy, gd = .585, 2.18, .01, .14; lx, l0, l1 = SW/2, 1.87, 1.87+SH
for q in (((-g0, g1), (g0, g1), (lx, l1), (-lx, l1)), ((-g0, Z1), (g0, Z1), (lx, l0), (-lx, l0)), ((-g0, Z1), (-g0, g1), (-lx, l1), (-lx, l0)), ((g0, Z1), (g0, g1), (lx, l1), (lx, l0))): B.add([(x, gy, z) for x, z in q], sw("body"), -Y)
for s in (-1, 1): B.add([(s*g0, gy, Z1), (s*g0, gd, Z1), (s*g0, gd, g1), (s*g0, gy, g1)], sw("body"), X*s)
B.add([(-g0, gd, Z1), (g0, gd, Z1), (g0, gd, g1), (-g0, gd, g1)], sw("body"), Y); B.add([(-g0, gy, g1), (g0, gy, g1), (g0, gd, g1), (-g0, gd, g1)], sw("body"), Z)
hole(-lx, lx, l0, l1, gy, .03, "deep")
for x in (-.55, .55):
    for y in (.07, .63): B.rev([(.042, 0), (.016, .022), (.016, Z0)], 6, c=(x, y), uv=lambda a, z: T("metal", .5, .5))
# glow: sign face and a light strip inside the window frame, joined by hidden slivers
n0 = lambda x, z: (0, 0); quad(-lx, lx, l0, l1, .03, n0, G, dn=(0,)); e = .014
quad(x0, x1, w1-e, w1, .005, n0, G, up=(0,))
for a in (x0, x1-e): quad(a, a+e, w0, w1-e, .005, n0, G)
G.wire((0, .005, w1), (0, .03, 1.79), (0, .03, l0))
M.add([(x, .022, z) for x, z in ((-lx, l0), (lx, l0), (lx, l1), (-lx, l1))], [(0, 0), (1, 0), (1, 1), (0, 1)], -Y)
finish(B, G, ("Mark", M))
