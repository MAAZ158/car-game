import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
colours(unit=(214, 214, 208), grille=(56, 58, 62, "metal"), steel=(110, 114, 120, "metal"), pipe=(176, 178, 180, "metal"), back=(90, 90, 92))

def posters():
    """five posters on one 2.0 x 1.5 m sheet, our own pictures, clear between them; row 0 is the bottom"""
    H, W = 768, 1024; z, x = np.meshgrid((np.arange(H)+.5)/H*1.5, (np.arange(W)+.5)/W*2.0, indexing="ij"); r = np.random.RandomState(4)
    c = np.ones((H, W, 3)); a = np.zeros((H, W))
    def poster(x0, x1, z0, z1, paint):
        m = (x >= x0) & (x <= x1) & (z >= z0) & (z <= z1); s, t = (x-x0)/(x1-x0), (z-z0)/(z1-z0); a[m] = 1; c[m] = (.97, .96, .93)   # white edge
        i = m & (s > .04) & (s < .96) & (t > .03) & (t < .97); p = paint(s, t); c[i] = p[i]
    def city(s, t):
        p = np.dstack([.9-.75*t, .35-.2*t, .55-.15*t]); p[(r.random(s.shape) > .995) & (t > .5)] = 1
        for k in range(9): b0 = k/9; h = .25+.35*((k*37) % 7)/7; q = (s > b0+.01) & (s < b0+.1) & (t < h); p[q] = (.12, .1, .26); p[q & (np.sin(s*160)*np.sin(t*220) > .7)] = (1, .85, .45)
        p[(np.abs(s-.55) < .012*(1.2-t)) & (t < .9)] = (1, .45, .6); return p                       # slim lit mast
    def wave(s, t):
        p = np.ones(s.shape+(3,))*np.array((.93, .88, .76)); y = .38+.18*np.sin(s*7+1)+.08*np.sin(s*17); w = t < y
        p[w] = (.15, .30, .60); p[w & (np.sin((y-t)*60) > .6)] = (.45, .65, .88); d = np.hypot(s-.65, t-.62); p[(d < .2) & (d > .13) & (t > .5)] = (.97, .97, .95)
        p[(d < .13) & (t > .55)] = (.15, .30, .60); return p
    def blossom(s, t):
        p = np.ones(s.shape+(3,))*np.array((.95, .70, .78)); br = (np.abs(s-(.5+.12*np.sin(t*5))) < .02*(1.3-t)) | ((np.abs(t-(.55+.5*(s-.5))) < .012) & (s > .5)) | ((np.abs(t-(.7-.6*(s-.45))) < .012) & (s < .45))
        p[br] = (.40, .22, .18)
        for k in range(40): cx, cy, q = r.uniform(.1, .9), r.uniform(.35, .95), r.uniform(.025, .05); p[np.hypot(s-cx, (t-cy)*1.6) < q] = ((1, .88, .92), (.98, .55, .70))[k % 2]
        return p
    def noodles(s, t):
        p = np.ones(s.shape+(3,))*np.array((.80, .20, .15)); e = ((s-.5)/.38)**2+((t-.42)/.22)**2; bowl = (e < 1) & (t < .42); p[bowl] = (.97, .95, .90)
        p[(e < 1) & (t >= .38) & (t < .5)] = (.98, .80, .30); p[(e < 1) & (t >= .38) & (t < .5) & (np.sin(s*90+t*40) > .5)] = (1, .9, .5)
        for o in (0, .07): p[(np.abs(t-(.45+1.2*(s-.35-o))) < .012) & (t > .45) & (t < .9)] = (.55, .35, .2)
        return p
    def fox(s, t):
        p = np.ones(s.shape+(3,))*np.array((.36, .20, .56)); m = (((s-.5)/.3)**2+((t-.45)/.32)**2 < 1) | ((t > .6) & (t < .9) & (np.abs(s-.5) > .1) & (np.abs(s-.5) < .3-(t-.6)*.6))
        p[m] = (.97, .96, .94); p[m & (np.abs(t-.52) < .025) & (np.abs(np.abs(s-.5)-.13) < .07)] = (.85, .12, .15); p[m & (np.abs(s-.5) < .02) & (t > .6) & (t < .72)] = (.85, .12, .15); return p
    poster(.02, .42, .12, 1.48, city); poster(.45, .85, .22, 1.40, wave); poster(.88, 1.28, .16, 1.45, blossom); poster(1.31, 1.62, .32, 1.24, noodles); poster(1.65, 1.98, .28, 1.10, fox)
    maps("Shin_WallSet_Posters.png", np.dstack([np.clip(c, 0, 1), a]), None, P["materials"]["posters"], rough=np.full((H, W), .5))
posters()
B, S = Piece("Body"), Piece("Posters")
def flat(p, x0, x1, z0, z1, y, uv=(0, 0, 1, 1), name=None):
    """one flat quad facing -y at depth y, picture part uv"""
    n0, f0 = len(p.v), len(p.f); p.v += [Vector(q) for q in ((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1))]; p.f.append([n0, n0+1, n0+2, n0+3])
    u0, v0, u1, v1 = uv; p.uv.append([(u0, v0), (u1, v0), (u1, v1), (u0, v1)]); p.solids.append((f0, f0+1))
FOX = (1.65/2, .28/1.5, 1.98/2, 1.10/1.5)                              # the fox poster, used as a sticker
if VARIANT == 1:                                                       # two outdoor units on wall brackets; the wall is at y = +0.25
    for x0, x1 in ((-1.2, -.08), (.08, 1.2)):
        B.box("unit", (x0, -.25, 1.0), (x1, .15, 1.8))
        c = x0+.42; B.cyl("grille", (c, -.24, 1.4), (c, -.265, 1.4), .3, 8)
        for xb in (x0+.12, x1-.12):
            B.box("steel", (xb-.02, .21, 0), (xb+.02, .25, 1.0))      # wall plate
            B.bar("steel", (xb, .24, .985), (xb, -.25, .985), .04)    # arm under the unit
            B.bar("steel", (xb, .23, .06), (xb, -.2, .975), .035)     # brace
        flat(S, x1-.30, x1-.10, 1.12, 1.32, -.252, FOX)               # a sticker on the front
    B.bar("pipe", (-.10, .05, 1.15), (.10, .05, 1.15), .06)           # pipe between the two units
elif VARIANT == 2:                                                     # drain pipe, ends flat at 0 and 4 m so pipes stack
    B.cyl("pipe", (0, 0, 0), (0, 0, 4.0), .07, 8)
    for z in (1.0, 3.0): B.box("steel", (-.1, -.1, z-.05), (.1, .1, z+.05))   # clamps to the wall
    flat(S, -.06, .06, 2.0, 2.18, -.075, FOX)                          # small sticker on the pipe
else:                                                                  # posters flat on the wall, a small hidden backing piece for the Body part
    flat(S, -1.0, 1.0, 0, 1.5, -.01)
    flat(B, -.3, -.2, .5, .6, 0)
n = sum(len(f)-2 for p in (B, S) for f in p.f); assert n <= {1: 250, 2: 60, 3: 4}[VARIANT], n
finish(B, S)
