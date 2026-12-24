import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
import quick
from quick import *
_maps = quick.maps
def _painted(f, px, hg, d, rough=None, metal=None): paint(px, hg, rough, metal); _maps(f, px, hg, d, rough=rough, metal=metal)
quick.maps = _painted                                             # colours() writes the sheet with paint() on top
def uv(since, fn, keep=lambda p: True):
    """faces added since number `since` whose corners pass keep(): new sheet positions in pixels, fn(point) -> (x, y)"""
    for i in range(since, len(B.f)):
        p = [B.v[k] for k in B.f[i]]
        if keep(p): B.uv[i] = [(x/N, y/N) for x, y in map(fn, p)]
RED, WHITE = (.76, .1, .08), (.9, .9, .89)
def paint(px, hg, rough, metal):                                  # cells 2 and 3: cone and barrel from the ground up, white reflecting bands
    z = (np.arange(CELL)+.5)/CELL
    for x, bands, ridges in ((2, ((.384, .527), (.645, .788)), (.13,)), (3, ((.29, .427), (.626, .758)), (.275, .442, .611, .773, .94))):
        for i, h in enumerate(z):
            w = any(a < h < b for a, b in bands); px[i, x*CELL:(x+1)*CELL] = WHITE if w else RED; rough[i, x*CELL:(x+1)*CELL] = .3 if w else .5
            if min(abs(h-r) for r in ridges) < .006: px[i, x*CELL:(x+1)*CELL] = [c*.72 for c in RED]
colours(rubber=(38, 39, 41), red=(194, 26, 20), cone=(194, 26, 20), barrel=(194, 26, 20))
B = Piece("Body"); H = SIZE[2]
def side(p): return max(v.z for v in p)-min(v.z for v in p) > .05
if VARIANT == 1:
    c, s = .2, .165
    B.prism("rubber", [(-s, -c), (s, -c), (c, -s), (c, s), (s, c), (-s, c), (-c, s), (-c, -s)], 0, .045, axis="z")       # square rubber foot, cut corners
    k = len(B.f); B.turned("red", [(.16, .035), (.145, .065), (.047, .688), (.036, .7)], sides=12)
else:
    k = len(B.f); B.turned("red", [(.3, 0), (.29, .035), (.245, .075), (.205, .972), (.185, 1)], sides=12)
    for i in range(k, len(B.f)):                                  # the foot is rubber
        if max(B.v[j].z for j in B.f[i]) < .08: B.uv[i] = [(.5*CELL/N, .5*CELL/N)]*len(B.f[i])
x = (1.5+VARIANT)*CELL; uv(k, lambda p: (x+30*p.x/.3, p.z/H*CELL), side)
finish(B)
