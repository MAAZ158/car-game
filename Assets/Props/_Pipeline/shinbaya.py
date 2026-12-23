# Shared Shinbaya sheet (SHINBAYA_BUILDINGS.md section 5): one 1024 px sheet for every Shinbaya building, byte-identical for each of them
# (fixed seeds, fixed map strengths, no prop.json input). sheet() writes Shinbaya_Sheet.png (cool grey) + _Normal + _Rough, and the colour
# versions Shinbaya_Sheet_B.png (warm brown) and _C.png (dark blue): same layout, only wall, stone, tile, brick and metal change tone.
# Drawing, cell names and pattern sizes as in _ShinTowers/tower.py (without the two screen pictures): towers change over by importing
# CELL, cell() and sheet() from here. "stone", "metal" and "shop" are half as wide as in tower.py, with the same pattern size in metres.
#
# What one whole cell covers (u 0..1 across, v 0..1 up):
#   glass    17.52 x 17.50 m: 12 panes (1.46 m) by 5 floors (3.50 m), dark spandrel at the foot of each floor
#   wall     17.52 x 17.50 m: 6 windows (2.92 m apart, 1.30 x 2.05 with frame and sill) by 5 floors (3.50 m), dark panels
#   stone     8.76 x  8.40 m: 4 by 4 blocks of 2.19 x 2.10 m (tower.py: 8 by 4 on 17.52 m); 2 shop floors high
#   brick     2.40 x  2.40 m: dark brick, 10 bricks of 0.24 m by 32 rows of 0.075 m, running bond
#   roof      any size: 4 by 4 slabs; fan: 2 by 2 round fans (one cell = 2 fan units)
#   metal     4.17 x any: 3 sheet panels of 1.39 m (tower.py: 6 on 8.33 m; kit bars: u = metres x 0.24)
#   tile      3.55 x  3.50 m: one floor of small dark wall tiles (12 by 14, 0.30 x 0.25 m), floor joint line along the top
#   shutter   one roller shutter, 14 slats; door: one door with handles; vent: one grille, 9 slats
#   dark      plain dark; louvre: 4 louvre panels by 16 slats
#   shop      8.76 m x one shop floor: 3 shop bays with frames (tower.py: 6 on 17.52 m)
#   inside    4.80 x  2.40 m: shop shelves, 3 units (gaps at u 1/3 and 2/3) by 4 shelves of boxes and bottles, warm browns, no writing
import os, numpy as np
from math import pi
from lib import maps, write_png, TEX

N, FLOOR = 1024, 3.50
CELL = {"glass": (0, 512, 512, 512), "wall": (512, 512, 512, 512), "stone": (0, 256, 256, 256), "brick": (256, 256, 256, 256), "roof": (512, 256, 256, 256), "fan": (768, 256, 256, 256),
        "metal": (0, 128, 256, 128), "tile": (256, 128, 256, 128), "shutter": (512, 128, 256, 128), "door": (768, 128, 128, 128), "vent": (896, 128, 128, 128),
        "dark": (0, 0, 256, 128), "louvre": (256, 0, 256, 128), "shop": (512, 0, 256, 128), "inside": (768, 0, 256, 128)}      # x, y from the bottom left, width, height in pixels
def cell(name, a, b): x, y, w, h = CELL[name]; return ((x+1+min(max(a, 0), 1)*(w-2))/N, (y+1+min(max(b, 0), 1)*(h-2))/N)
TONES = {"Shinbaya_Sheet_B.png": (1.3, 1.02, .76), "Shinbaya_Sheet_C.png": (.78, .95, 1.4)}      # warm brown, dark blue
TINTED = ("wall", "stone", "tile", "brick", "metal")

def sheet():
    g = np.random.RandomState(4); px, hgt, rgh = np.ones((N, N, 4)), np.full((N, N), .5), np.full((N, N), .7)
    def c(name): x, y, w, h = CELL[name]; return (slice(y, y+h), slice(x, x+w)), *np.meshgrid((np.arange(w)+.5)/w, (np.arange(h)+.5)/h)
    def put(q, col, h, r): px[q][..., :3] = col; hgt[q] = h; rgh[q] = r
    def grain(shape, a): return (1-a+2*a*g.rand(*shape))[..., None]
    q, x, y = c("glass"); i, k = (x*12).astype(int), (y*5).astype(int); fx, fz = x*12 % 1, y*5 % 1*FLOOR      # 12 panes by 5 floors: spandrel below, window above
    tone = g.uniform(.8, 1.25, (5, 12))[k, i][..., None]; pane = np.array((.085, .135, .175))*tone*(.8+.45*(fz/FLOOR))[..., None]; pane = np.where((g.rand(5, 12) < .16)[k, i][..., None], pane*np.array((.8, 1.5, 1.45)), pane)
    span = fz < .95; line = (fx < .035) | (fx > .965) | (np.abs(fz-.95) < .05) | (fz < .05) | (fz > FLOOR-.05); col = np.where(span[..., None], np.array((.095, .115, .14))*(.9+.2*tone), pane); col = np.where(line[..., None], np.array((.20, .22, .25)), col)
    put(q, col*grain(x.shape, .02), .4+.3*line+.1*span, np.where(line, .5, np.where(span, .4, .2)))
    q, x, y = c("wall"); i, k = (x*6).astype(int), (y*5).astype(int); fx, fz = (x*6 % 1-.5)*2.92, y*5 % 1*FLOOR      # 6 windows by 5 floors, each 1.3 x 2.05 with frame and sill
    win = (np.abs(fx) < .65) & (fz > .9) & (fz < 2.95); fr = (np.abs(fx) < .77) & (fz > .78) & (fz < 3.07) & ~win; sill = (np.abs(fx) < .88) & (fz > .62) & (fz <= .78); sash = win & (np.abs(fz-1.925) < .05)
    joint = (np.abs(np.abs(fx)-1.46) < .025) | (fz < .035) | (fz > FLOOR-.035); tone = g.uniform(.75, 1.3, (5, 6))[k, i]; col = np.array((.165, .178, .205))*grain(x.shape, .05)*(1-.35*joint)[..., None]
    gl = np.array((.075, .105, .135))*(tone*(.75+.25*fz))[..., None]; col = np.where(win[..., None], gl, col); col = np.where((fr | sash)[..., None], np.array((.095, .10, .115)), col); col = np.where(sill[..., None], np.array((.27, .285, .31)), col)
    put(q, col, .5-.35*win+.12*fr+.4*sill-.25*joint+.1*sash, np.where(win & ~sash, .22, .85))
    q, x, y = c("stone"); j = (np.abs(x*4 % 1-.5) > .485) | (np.abs(y*4 % 1-.5) > .48); t = g.uniform(.88, 1.12, (4, 4))[(y*4).astype(int), (x*4).astype(int)]; put(q, np.array((.31, .32, .34))*(t*(1-.4*j))[..., None]*grain(x.shape, .04), .6-.4*j, .75)
    q, x, y = c("roof"); j = (np.abs(x*4 % 1-.5) > .485) | (np.abs(y*4 % 1-.5) > .485); put(q, np.array((.225, .23, .24))*(1-.25*j)[..., None]*grain(x.shape, .08), .5-.2*j, .92)
    q, x, y = c("fan"); a, b = x*2 % 1-.5, y*2 % 1-.5; d = np.hypot(a, b); bl = np.sin(5*np.arctan2(b, a)+6*d) > .1; col = np.where((d < .38)[..., None], np.where(bl[..., None], np.array((.16, .165, .17)), np.array((.05, .05, .055))), np.array((.46, .475, .49)))
    col = np.where((d < .08)[..., None] | ((np.abs(d-.38) < .02)[..., None]), np.array((.30, .31, .32)), col); put(q, col, .5+.3*(d > .38), .6)
    q, x, y = c("metal"); put(q, np.array((.42, .435, .45))*grain(x.shape, .03)*(1-.3*(np.abs(x*3 % 1-.5) > .485))[..., None], .5, .5)
    q, x, y = c("shutter"); s = np.sin(2*pi*y*14); put(q, np.array((.30, .315, .33))*(1+.22*s)[..., None], .5+.4*s, .55)
    q, x, y = c("door"); e = (x < .06) | (x > .94) | (y > .95) | (np.abs(x-.5) < .015); kn = (np.abs(np.abs(x-.5)-.07) < .02) & (np.abs(y-.48) < .07); col = np.where(e[..., None], .09, np.array((.24, .26, .285))); put(q, np.where(kn[..., None], .6, col), .5-.3*e+.3*kn, .5)
    q, x, y = c("vent"); s = np.sin(2*pi*y*9); e = (np.minimum(x, 1-x) < .08) | (np.minimum(y, 1-y) < .08); put(q, np.where(e[..., None], .33, (.17+.13*s)[..., None])*np.ones(3), .5+.4*s*~e, .5)
    q, x, y = c("dark"); put(q, np.array((.075, .08, .092))*grain(x.shape, .03), .5, .45)
    q, x, y = c("louvre"); s = np.sin(2*pi*y*16); e = np.abs(x*4 % 1-.5) > .485; put(q, (np.array((.115, .122, .135))*(1+.5*s)[..., None])*(1-.4*e)[..., None], .5+.4*s, .55)
    q, x, y = c("shop"); e = (np.abs(x*3 % 1-.5) > .47) | (y > .95) | (y < .05); put(q, np.where(e[..., None], np.array((.19, .20, .215)), np.array((.07, .095, .115))*(.7+.6*y)[..., None]), .4+.3*e, np.where(e, .5, .2))
    # new cells
    q, x, y = c("brick"); row = (y*32).astype(int); bx = x*10+.5*(row % 2); j = (bx % 1 < .04) | (y*32 % 1 < .12); t = g.uniform(.75, 1.25, (32, 11))[row, bx.astype(int)]
    put(q, np.where(j[..., None], np.array((.11, .11, .11)), np.array((.18, .105, .085))*t[..., None]*grain(x.shape, .05)), .6-.45*j, np.where(j, .9, .8))
    q, x, y = c("tile"); j = (x*12 % 1 < .06) | (y*14 % 1 < .08); fl = y > .985; t = g.uniform(.9, 1.1, (14, 12))[(y*14).astype(int), (x*12).astype(int)]
    col = np.array((.15, .16, .185))*t[..., None]*grain(x.shape, .04)*(1-.3*j)[..., None]; put(q, np.where(fl[..., None], .05, col), .6-.3*j-.5*fl, .8)
    q, x, y = c("inside"); col = np.ones(x.shape+(3,))*np.array((.18, .11, .07)); h = np.full(x.shape, .3)
    gap = (np.abs(x-1/3) < .013) | (np.abs(x-2/3) < .013); r = np.random.RandomState(9)
    for s0 in (.02, .27, .52, .77):                                    # shelf boards, then boxes and bottles standing on each
        col[(y > s0) & (y < s0+.03)] = (.32, .2, .11); h[(y > s0) & (y < s0+.03)] = .7; xx = r.uniform(0, .03)
        while xx < .97:
            bottle = r.rand() < .35; w = r.uniform(.008, .013) if bottle else r.uniform(.02, .06); ht = r.uniform(.12, .19) if bottle else r.uniform(.07, .18)
            m = (x > xx) & (x < xx+w) & (y > s0+.03) & (y < s0+.03+ht)
            if bottle: m &= (y < s0+.03+.7*ht) | (np.abs(x-xx-w/2) < w/4)        # narrow neck
            pal = ((.45, .25, .1), (.38, .3, .12), (.6, .4, .15)) if bottle else ((.55, .38, .2), (.62, .45, .25), (.45, .3, .16), (.7, .55, .32))
            col[m] = np.array(pal[r.randint(len(pal))])*r.uniform(.85, 1.1); h[m] = .8; xx += w+r.uniform(.002, .02)
    col[gap] = (.06, .04, .03); col[y > .97] = (.05, .04, .03); put(q, col*grain(x.shape, .03), h, .6)
    maps("Shinbaya_Sheet.png", px, hgt, {"normal": .5}, rough=rgh)
    for name, t in TONES.items():
        v = px.copy()
        for n in TINTED: (sy, sx), *_ = c(n); v[sy, sx, :3] = np.clip(v[sy, sx, :3]*t, 0, 1)
        write_png(os.path.join(TEX, name), v)
