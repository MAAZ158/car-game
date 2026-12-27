# Nishi (sizes and rules: NISHI_BUILDINGS.md): the shared Nishi_Sheet and helpers for small workshops and homes. Real rooms: furniture and Room_Sheet come from _Building/building.py.
# In Nishi_<Name>/build.py:  sys.path.insert(0, <.../_Nishi>); from nishi import *; nishi_sheet(); inside(); B, R, L = Plant("Body"), Plant("Rooms"), Plant("Lamps"); H = House(B, X0, X1, YF, YB)
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Tekko"))
from math import floor; from tekko import *                                                     # only Plant and the maths, not Tekko_Sheet

def nishi_sheet(tones=()):
    """Nishi_Sheet: the same file for every model. Never change it once a model is finished.
    tones: (name, {strip: other strip of the same height, or (r, g, b) or a picture (h, G, 3) that multiplies its colour}) -> Nishi_Sheet_<name>, the sheet with those strips swapped, for "versions" in prop.json"""
    s = Sheet("Nishi_Sheet"); X = lambda h: np.mgrid[0:h, 0:G]; n = lambda h, a, b, k: soft(G, h, a, b, k); C = lambda c: np.array(c)[None, None, :]; J = lambda x, m: (x*W10/G) % m < .035      # J: joint every m metres
    def mix(c, d, k): k = np.clip(k, 0, 1)[..., None]; return c*(1-k)+C(d)*k
    def corr(h, c, k, count=45, worn=1., rusty=(.44, .25, .15)):
        """upright corrugated sheet, faded, rain marks from the top, rust and bare spots at the bottom"""
        y, x = X(h); v = y/h; p = (x*count/G) % 1; rib = .97+.13*np.sin(2*pi*p)-.27*np.exp(-((p-.80)/.080)**2); c = C(c)*(.86+.20*n(h, 40, 2, k)+.10*n(h, 9, 1, k+1))[..., None]
        c = mix(c, (.66, .63, .58), worn*.42*np.clip((n(h, 70, 2, k+2)*.7+n(h, 200, 5, k+3)*.5-.72)*4, 0, 1)); c = mix(c, rusty, worn*.75*np.clip((n(h, 60, 2, k+4)*.65+n(h, 170, 4, k+5)*.5-.62-.35*v)*4, 0, 1))
        c = c*(1-.16*np.clip(n(h, 160, 1, k+6)*2-1, 0, 1)-.24*np.exp(-(1-v)/.05)-.20*np.exp(-v/.05))[..., None]; return c*np.where(J(x, 2.5), .72, rib)[..., None], np.clip(.5+.45*np.sin(2*pi*p), 0, 1)
    for i, (key, c) in enumerate((("corr_red", (.675, .310, .255)), ("corr_teal", (.265, .480, .475)), ("corr_ochre", (.765, .575, .290)), ("corr_green", (.420, .505, .415)), ("corr_cream", (.810, .745, .600)), ("corr_grey", (.560, .575, .580)))):
        a, hh = corr(56, c, 11+10*i); s.strip(key, 56, W10, a, .75, .1, hh, .05)
    a, hh = corr(72, (.565, .585, .605), 201, 52, 1.25, (.50, .315, .205)); s.strip("roofing", 72, W10, a, .65, .25, hh, .04)
    def wall(h, c, k, j=2.5, drip=.22, wide=False):
        """concrete or plaster: clouds, drips from the top, dark foot; wide: for walls much higher than the strip, no fine grain that would be drawn out into planks"""
        y, x = X(h); v = y/h; a = C(c)*((.88+.15*n(h, 14, 3, k)+.07*n(h, 34, 6, k+1)) if wide else (.80+.20*n(h, 40, 4, k)+.14*n(h, 130, 3, k+1)+.08*n(h, 256, 24, k+2)))[..., None]; d = np.clip(n(h, 46 if wide else 110, 1, k+3)*1.8-.9, 0, 1)*np.clip(v*1.5-.25*n(h, 90, 1, k+4), 0, 1)
        a = a*(1-drip*d-.26*np.exp(-v/.10)*(.5+n(h, 60, 2, k+5)))[..., None]; return np.where(J(x, j)[..., None], a*.72, a)
    s.strip("concrete", 64, W10, wall(64, (.690, .665, .600), 301, 2.5, .34), .9, 0, .5, .05)
    for i, (key, c) in enumerate((("plaster_cream", (.900, .850, .745)), ("plaster_grey", (.690, .690, .675)), ("plaster_brown", (.600, .470, .370)))):      # one storey high, clean, a thin line where two storeys meet
        y, x = X(48); v = y/48; k = 321+10*i; a = C(c)*(.93+.06*n(48, 10, 2, k)+.05*n(48, 26, 4, k+1)-.09*np.clip(n(48, 60, 1, k+2)*2-1.1, 0, 1)*v-.07*np.exp(-v/.08))[..., None]; s.strip(key, 48, W10, np.where((y > 46)[..., None], a*.80, a), .85, 0, .5, .05)
    y, x = X(48); g = ((x*40/G) % 1 < .05) | (y % 6 < 1); k = np.random.RandomState(7).rand(8, 40)[(y//6) % 8, (x*40//G) % 40]; a = C((.845, .785, .670))*(.88+.12*k)[..., None]*(.94+.10*n(48, 30, 2, 8))[..., None]; s.strip("tilewall", 48, W10, np.where(g[..., None], C((.60, .55, .47)), a), .45, 0, np.where(g, .2, .7), .05)      # tiles .25 x .12 m, 8 rows = TILE m
    q = (y % 6)/6; a = C((.610, .625, .630))*(.80+.22*n(48, 50, 3, 361))[..., None]*(.72+.42*q)[..., None]; a = mix(a, (.45, .28, .18), np.clip((n(48, 90, 3, 362)-.66)*2.5, 0, .7)); s.strip("roller", 48, W10, np.where((y % 6 < 1)[..., None], a*.55, a), .55, .3, q, .05)
    def panes(h, on, k):                                                # only light behind the glass, no furniture (Maaz)
        y, x = X(h); w = G//PANES; r = np.random.RandomState(k); a = r.uniform(.80, 1, PANES)[x//w]; m = .5*n(h, 60, 2, k)+.5*n(h, 20, 2, k+1); f = x % w; b = (f < 4) | (f >= w-3) | (y < 2) | (y >= h-2); q = a*(.72+.45*m)
        c = C((1., .765, .455))*q[..., None] if on else C((.17, .20, .225))*(.7+.8*m*a)[..., None]; return np.where(b[..., None], C((.40, .40, .39)), np.clip(c, 0, 1)), np.where(b, .05, np.clip(q*.9, 0, 1) if on else .05), np.where(b, .9, .2)
    c, e, hh = panes(40, 1, 371); s.strip("win", 40, PANE*PANES, c, .3, 0, hh, e); c, e, hh = panes(24, 0, 381); s.strip("win_off", 24, PANE*PANES, c, .15, 0, hh, e)
    y, x = X(64); v = y/64; a = wall(64, (.735, .675, .545), 391, 1.25, .16, True)*(.68+.46*v**.8)[..., None]; a = np.where((np.abs(v-.52) < .010)[..., None], a*.7, a); s.strip("shop", 64, W10, a, .85, 0, .5, .30+.40*v)      # inside of a workshop, lit from above
    a = wall(48, (.615, .590, .530), 401, 5., 0, True); o = np.clip((n(48, 16, 2, 402)*.7+n(48, 40, 4, 403)*.4-.62)*2.5, 0, 1); s.strip("slab_in", 48, W10, a*(1-.24*o)[..., None], .7, 0, .5, .28)
    y, x = X(32); v = y/32; edge = np.exp(-v/.14)+np.exp(-(1-v)/.14); o = np.clip((n(32, 50, 3, 411)*.6+n(32, 150, 6, 412)*.5-.74+.16*edge)*4, 0, 1); a = mix(C((.880, .835, .715))*(.88+.15*n(32, 30, 2, 413))[..., None], (.60, .40, .26), o*.75); s.strip("signface", 32, W10, a, .6, 0, .5, .42*(1-.6*o))
    def paint(c, k): y, x = X(16); g = np.clip((n(16, 256, 4, k)*.6+n(16, 60, 1, k+1)*.5-.78)*4, 0, 1); a = mix(C(c)*(.84+.24*n(16, 50, 1, k+2))[..., None], (.46, .36, .30), g*.55); return np.where(((y < 1) | (y > 14))[..., None], a*.75, a)
    s.strip("frame", 16, W10, paint((.560, .575, .580), 421), .6, .2, .5, .05); s.strip("beam_red", 16, W10, paint((.430, .175, .130), 431), .6, .1, .5, .12)
    for k, c, r, m, g in (("zinc", (150, 153, 154), .5, .3, .05), ("steel_dk", (76, 79, 83), .5, .3, .05), ("iron", (52, 50, 49), .7, .2, .04), ("hollow", (17, 16, 16), .9, 0, .02), ("ac", (208, 204, 192), .55, 0, .06), ("bulb", (255, 206, 132), .4, 0, 1.), ("signlit", (255, 226, 176), .5, 0, .8), ("doorgrey", (116, 128, 136), .6, .1, .05),
                          ("rustflat", (134, 78, 48), .8, 0, .05), ("tar", (54, 54, 56), .9, 0, .03), ("rubber", (28, 27, 27), .9, 0, .03), ("tank_cream", (206, 196, 172), .6, 0, .05), ("railgreen", (88, 116, 98), .6, .1, .05), ("woodlight", (178, 136, 88), .7, 0, .06), ("wooddark", (92, 64, 44), .7, 0, .05), ("brass", (178, 138, 66), .4, .5, .05),
                          ("paint_red", (184, 52, 40), .35, .1, .06), ("paint_yellow", (226, 164, 44), .35, .1, .06), ("paint_blue", (48, 92, 150), .35, .1, .06), ("paint_white", (224, 218, 204), .35, .1, .06), ("paint_black", (36, 37, 40), .35, .1, .04), ("paint_green", (62, 110, 84), .35, .1, .06), ("paint_orange", (208, 104, 42), .35, .1, .06), ("paint_silver", (158, 162, 166), .3, .4, .06),
                          ("awn_red", (168, 58, 46), .9, 0, .07), ("awn_green", (74, 118, 90), .9, 0, .07), ("awn_cream", (222, 206, 172), .9, 0, .08), ("awn_blue", (72, 104, 138), .9, 0, .07), ("wash_white", (222, 220, 212), .95, 0, .07), ("wash_blue", (118, 148, 178), .95, 0, .07), ("wash_pink", (204, 146, 138), .95, 0, .07), ("wash_yellow", (222, 188, 112), .95, 0, .07),
                          ("plant", (62, 104, 52), .9, 0, .05), ("plant2", (92, 134, 62), .9, 0, .05), ("pot", (156, 92, 62), .9, 0, .05), ("bristle_blue", (58, 104, 164), .95, 0, .08), ("bristle_red", (180, 62, 50), .95, 0, .08), ("pin_white", (236, 230, 216), .3, 0, .20), ("pin_red", (190, 44, 36), .3, 0, .20), ("carglass", (40, 48, 56), .1, .1, .05), ("asphalt", (74, 74, 77), .9, 0, .03), ("sand", (196, 170, 122), .95, 0, .05)): s.flat(k, c, r, m, g, 32)
    # pictures in single cells, for art(): one window pane each (a slider = the same cell twice, mirrored), front door. Only light and curtains behind the glass (Maaz)
    y, x = np.mgrid[0:32, 0:32]; v = y/31; fr = (x < 2) | (y < 2) | (y > 29) | (x > 30); warm = C((1., .765, .455))*(.66+.34*np.exp(-((v-.62)/.38)**2-((x-20)/16)**2))[..., None]; dark = C((.235, .285, .280))*(.80+.35*np.clip((x+y)/62, 0, 1))[..., None]; cur = x < 12; fold = (.80+.16*np.sin(x*1.9))[..., None]
    def cell(key, c, e, rough=.3): s.flat(key, None, rough, 0, np.where(fr, .05, e), 32, np.where(fr[..., None], C((.40, .385, .365)), np.clip(c, 0, 1)))
    cell("pane_curtain", np.where(cur[..., None], C((.86, .80, .70))*fold, warm), np.where(cur, .34, .85)); cell("pane_lit", warm, .85); cell("pane_dark", dark, .05, .15)
    cell("pane_slats", C((.52, .52, .50))*np.where(y % 4 < 1, .45, .75+.10*(y % 4))[..., None], .05, .6); cell("pane_bars", np.where((x % 5 < 2)[..., None], C((.66, .63, .57)), dark*.8), .05, .5)
    q = np.abs(x-19) < 3; q = q & (y > 4) & (y < 28); a = C((.500, .465, .425))*(.93+.07*np.sin(x*1.3))[..., None]; a = np.where(q[..., None], warm*.9, a); a = np.where(((np.abs(x-6) < 1) & (y > 10) & (y < 19))[..., None], C((.80, .78, .74)), a); s.flat("door_home", None, .5, 0, np.where(q, .7, .05), 32, a)
    for key, k in (("brush_a", 1), ("brush_b", 2)):                     # washing brush, one blue and yellow band: ragged strands
        r = np.random.RandomState(k); lo, hi = 9+r.randint(-4, 5, 32), 22+r.randint(-4, 5, 32); y1 = np.mgrid[0:32, 0:32][0]; yel = (y1 >= lo) & (y1 < hi) ^ (r.rand(32, 32) < .02)
        s.flat(key, None, .95, 0, .10, 32, np.where(yel[..., None], C((.80, .655, .250)), C((.130, .345, .520)))*(r.uniform(.62, 1.15, 32)[None, :]*r.uniform(.90, 1.08, (32, 32)))[..., None])
    y, x = np.mgrid[0:32, 0:32]; r = np.random.RandomState(5)               # tyres: tread across one tyre (upwards), across four tyres, side; yellow awning cloth
    def tread(v): lug = ((x+np.where(v > .5, 4, 0)) % 8 < 1.5) & (np.abs(v-.5) > .18); return np.where((np.abs(np.abs(v-.5)-.17) < .045) | lug | (np.abs(v-.5) > .46), .055, .165+.10*np.exp(-((np.abs(v-.5)-.36)/.07)**2))[..., None]*C((1., .98, .97))
    s.flat("tread", None, .85, 0, .04, 32, tread((y+.5)/32)); s.flat("tread4", None, .85, 0, .04, 32, tread(((y+.5)/8) % 1)*np.where(y % 8 < 1, .35, 1)[..., None])
    q = np.hypot(x-15.5, y-15.5)/15.5; s.flat("tyreface", None, .85, 0, .04, 32, np.where(q < .50, .035, np.where(q < .60, .34, np.where(np.abs(q-.80) < .035, .20, .125)))[..., None]*C((1., .98, .97)))
    k = (.90+.10*np.sin(x*pi/31))*(.90+.12*r.rand(32)[None, :])*(1-.22*np.exp(-y/2.5)); a = mix(C((.905, .735, .370))*k[..., None], (.66, .52, .30), np.clip((n(32, 40, 3, 511)[:, :32]-.62)*1.6, 0, .35)); s.flat("cloth_yellow", None, .95, 0, .12, 32, a)
    for key, c in (("car_white", (.86, .82, .74)), ("car_blue", (.42, .52, .60)), ("car_red", (.66, .27, .20))):      # right half of an invented car seen from the front, x from its middle: face up to row 18, windscreen above
        y, x = np.mgrid[0:32, 0:32]; a = C(c)*(.72+.30*np.clip(y/18, 0, 1)-.10*(x/31)**2)[..., None]; e = np.full((32, 32), .30)
        def put(m, col, g): a[m] = col; e[m] = g
        put(y < 3, (.07, .07, .07), .05); put((y >= 8) & (y < 13) & (x < 15), (.10, .10, .11), .10); put((y == 10) & (x < 15), (.42, .41, .39), .25); put((y >= 4) & (y < 7) & (x < 6), (.88, .86, .78), .40); put((y >= 9) & (y < 14) & (x > 18) & (x < 30), (1., .93, .76), .75); put((y == 7) | (y == 17), np.array(c)*.45, .15)
        w = (y >= 18) & (y < 30) & (x < 28); put(w, (.17, .20, .21), .15); put(w & (y > 25), (.40, .37, .31), .25); s.flat(key, None, .35, 0, e, 32, a)
    y, x = np.mgrid[0:32, 0:32]; r = np.random.RandomState(9); q, w = np.hypot(x-15.5, y-15.5)/15.5, np.arctan2(y-15.5, x-15.5)      # food truck: window glass, steel wheel with round holes, wooden board (grain runs sideways)
    a = C((.455, .485, .475))*(.62+.50*y/31+.20*(np.abs(x+y*.6-26) < 3.5))[..., None]; a = np.where(((np.hypot((x-21)/5.5, (y-3)/8) < 1) & (y < 12))[..., None], a*.62, a); s.flat("glass_van", None, .12, .1, .06, 32, a)
    k = .46+.12*(q > .88)-.14*(np.abs(q-.84) < .05)+.10*np.exp(-((q-.42)/.08)**2)-.16*(np.abs(q-.30) < .04); k = np.where((np.abs(q-.65) < .10) & (np.abs((w*8/(2*pi)) % 1-.5) < .27), .07, k); k = np.where((np.abs(q-.42) < .05) & (np.abs((w*5/(2*pi)) % 1-.5) < .13), .22, k)
    s.flat("wheel_van", None, .6, .3, .05, 32, mix((k*(.90+.16*r.rand(32, 32)))[..., None]*C((1., .97, .92)), (.42, .27, .18), np.clip(n(32, 90, 3, 521)[:, :32]*1.6-1., 0, .4)))
    k = .84+.055*np.sin(y*1.15+1.2*np.sin(x*.20))+.10*r.rand(32)[:, None]+.05*r.rand(32, 32)-.22*(y % 16 < 1); s.flat("board", None, .75, 0, .08, 32, C((.590, .440, .300))*k[..., None])
    s.flat("glow_pink", (255, 70, 150), .4, 0, .95, 32); s.flat("glow_cyan", (50, 215, 235), .4, 0, .95, 32)      # coloured bulbs
    assert s.y >= 64, "Nishi_Sheet: strips reach the flat cells (%d)" % s.y; s.n = 16; s.write(.45)      # new 32 px cells only at the end; a new one only while no model is finished
    for name, swap in tones:
        px = s.px.copy()
        for a, b in swap.items():
            if isinstance(b, (tuple, np.ndarray)): _, _, y0, _, h, _ = REG[a]; px[y0:y0+h] = np.clip(s.px[y0:y0+h]*np.array(b), 0, 1); continue
            (_, _, y0, _, h, _), (_, _, y1, _, h1, _) = REG[a], REG[b]; assert h == h1; px[y0:y0+h] = s.px[y1:y1+h] if h > 32 or a.startswith("corr") else px[y0:y0+h]
        write_png(os.path.join(TEX, "Nishi_Sheet_%s.png" % name), px)
    return s

F0 = lambda n: ([0]*n, [0]*n)                                           # for uvs() of flat colours
def flat(part, c, pts): return pts, part.uvs(c, *F0(len(pts)))
TILE = .96                                                              # metres that the 8 rows of "tilewall" cover upwards
def art(part, key, pts, flip=False):
    """a picture cell on four points (lower left, lower right, upper right, upper left seen from outside)"""
    _, x, y, w, h, _ = REG[key]; a, b, c, d = (x+.5)/G, (x+w-.5)/G, (y+.5)/G, (y+h-.5)/G; a, b = (b, a) if flip else (a, b); return pts, [(a, c), (b, c), (b, d), (a, d)]
def tube(part, c, path, r=.05, n=6, r2=None):
    """round pipe in one flat colour with mitred corners"""
    k = len(part.uv); part.pipe("roofing", path, r, n, r2); part.uv[k:] = [part.uvs(c, *F0(4)) for _ in part.uv[k:]]
def lathe(part, c, rows, at=(0, 0), n=8, top=None):
    """round upright thing in one flat colour; rows (r, z) from the bottom up; top: colour of a flat lid"""
    g = [part.circle(r, z, n, at) for r, z in rows]; part.grid(g, lambda i, j: part.uvs(c, *F0(4)))
    if top: part.skin([flat(part, top, g[-1])])
def stroke(pts, w):
    """brush line of a letter, even width (w = half), mitred corners -> four-cornered pieces"""
    q = [Vector(p) for p in pts]; d = [(b-a).normalized() for a, b in zip(q, q[1:])]; l, r = [], []
    for i, p in enumerate(q): e, g = d[max(i-1, 0)], d[min(i, len(d)-1)]; n = Vector((-e.y-g.y, e.x+g.x)).normalized(); n *= w/max(.5, n.dot(Vector((-e.y, e.x)))); l.append(p+n); r.append(p-n)
    return [(r[i], r[i+1], l[i+1], l[i]) for i in range(len(d))]
class House:
    """four outside walls at x0, x1, yf, yb. A place is (face, a, o, z): face f k l r = front, back, left, right; a: x or y in the world; o: metres in front of the wall"""
    def __init__(self, B, x0, x1, yf, yb): self.B, self.x0, self.x1, self.yf, self.yb = B, x0, x1, yf, yb
    def at(self, face, a, o, z): return {"f": (a, self.yf-o, z), "k": (a, self.yb+o, z), "l": (self.x0-o, a, z), "r": (self.x1+o, a, z)}[face]
    def wall(self, face, c, a0, a1, z0, z1, o=0, top=None):
        """upright skin with a strip of the sheet; top: heights at a0 and a1"""
        if face in "kl": a0, a1, top = a1, a0, top and top[::-1]
        self.B.skin([self.B.sheet(c, self.at(face, a0, o, 0)[:2], self.at(face, a1, o, 0)[:2], z0, z1, top=top)])
    def box(self, face, c, a0, a1, o0, o1, z0, z1, skip="b", part=None):
        """box on a wall; skip "w": the side at the wall"""
        p, q = self.at(face, a0, o0, z0), self.at(face, a1, o1, z1); (part or self.B).block(c, tuple(map(min, p, q)), tuple(map(max, p, q)), skip.replace("w", {"f": "k", "k": "f", "l": "r", "r": "l"}[face]))
    def quad(self, face, c, a0, a1, o, z0, z1): p = [self.at(face, a, o, z) for a, z in ((a0, z0), (a1, z0), (a1, z1), (a0, z1))]; self.B.skin([flat(self.B, c, p if face in "fr" else p[::-1])])
    def tiles(self, face, a0, a1, z0, z1, o=0):
        """tiled wall; the rows are cut at the same heights on every face, so they meet round corners"""
        z = z0
        while z < z1-.005:
            n = floor((z-.48)/TILE+1e-6); lo = .48+n*TILE; e = min(z1, lo+TILE); p, q = self.at(face, a0, o, 0)[:2], self.at(face, a1, o, 0)[:2]; self.B.skin([self.B.sheet("tilewall", *((q, p) if face in "kl" else (p, q)), z, e, v=((z-lo)/TILE, (e-lo)/TILE))]); z = e
    def window(self, face, a0, a1, z0, z1, panes, o=0, d=.05, c="zinc", skip="w"):
        """frame and panes in picture cells, from left to right seen from outside; a cell name with "-" in front is mirrored"""
        self.box(face, c, a0-.05, a1+.05, o-.01, o+d, z0-.05, z1+.05, skip); n = len(panes); s = -1 if face in "kl" else 1; b = a1 if s < 0 else a0; w = s*(a1-a0)/n
        self.B.skin([art(self.B, k.lstrip("-"), [self.at(face, a, o+d+.004, z) for a, z in ((b+i*w, z0), (b+(i+1)*w, z0), (b+(i+1)*w, z1), (b+i*w, z1))], k[0] == "-") for i, k in enumerate(panes)])
    def louvre(self, face, a, z, w=.78, h=.78):
        self.box(face, "zinc", a-w/2, a+w/2, -.01, .06, z-h/2, z+h/2, "w"); n = 5
        for i in range(n): y = z-h/2+.08+(h-.16)*i/n; self.quad(face, "hollow", a-w/2+.07, a+w/2-.07, .064, y+.02, y+(h-.16)/n-.02)
    def ac(self, face, a, z, w=1.10, h=.80, d=.42, gap=.06, foot=True, n=14):
        """wall unit with its fan; z: its foot"""
        self.box(face, "ac", a-w/2, a+w/2, gap, gap+d, z, z+h, "w" if gap < 0 else ""); o = gap+d+.006; c = a-w*.17; r = h*.38; ring = [self.at(face, c+r*cos(2*pi*(i+.5)/n), o, z+h/2+r*sin(2*pi*(i+.5)/n)) for i in range(n)]
        if face in "kl": ring = ring[::-1]
        self.B.skin([flat(self.B, "steel_dk", ring)]); self.quad(face, "ac", c-r*.24, c+r*.24, o+.003, z+h/2-r*.24, z+h/2+r*.24); self.quad(face, "zinc", a+w*.27, a+w*.42, o, z+h*.18, z+h*.82)
        if foot:
            for s in (-1, 1): self.box(face, "steel_dk", a+s*w*.32-.03, a+s*w*.32+.03, -.01, gap+d, z-.07, z+.01, "w")
    def meter(self, face, a, z, w=.42, h=.62, d=.20, c="zinc"): self.box(face, c, a-w/2, a+w/2, -.01, d, z, z+h, "w")
    def pipe(self, face, pts, r=.045, o=.10, c="steel_dk", n=5): tube(self.B, c, [self.at(face, a, o, z) for a, z in pts], r, n)
    def lamp(self, face, a, z, w=.40):
        """small hood with a lit underside over a door"""
        self.box(face, "steel_dk", a-w/2, a+w/2, -.01, .30, z, z+.16, "wb"); self.box(face, "bulb", a-w/2+.03, a+w/2-.03, -.01, .28, z-.05, z+.03, "wt")
