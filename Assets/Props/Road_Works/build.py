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
BH, SL = .16, .235/1.1                                            # board height; how far a leg leans per metre of height
def paint(px, hg, rough, metal):
    r = 3*CELL; h = int(512/1.8*BH); y, x = np.mgrid[0:h, 0:N]+.5  # top row of the sheet: one board, slanted red and white stripes
    px[r:r+h] = np.where((((x-y*1.0)/N*8) % 1 < .5)[..., None], (.72, .09, .08), (.89, .89, .87)); rough[r:r+h] = .4; metal[r:r+h] = 0
    y, x = np.mgrid[0:CELL, 0:CELL]+.5; d = np.minimum.reduce([x, y, CELL-x, CELL-y]); s = np.s_[0:CELL, 2*CELL:3*CELL]
    px[s] = np.where(((d > 5) & (d < 9))[..., None], .03, (.9, .4, .06)); rough[s] = .4                                  # blank sign with a black line
    px[0:int(CELL*.075), 3*CELL:] = .035; rough[0:int(CELL*.075), 3*CELL:] = .9; metal[0:int(CELL*.075), 3*CELL:] = 0   # rubber feet
    px[int(CELL*.075):CELL, 3*CELL:] = (.42, .44, .47)
colours(white=(212, 212, 208), grey=(107, 112, 120, "metal"), sign=(230, 102, 15), leg=(107, 112, 120, "metal"), black=(28, 28, 30), amber=(205, 95, 14, "gloss"))
B, L = Piece("Body"), Piece("Lamps"); a = float(np.arctan(SL))
leg = lambda z: .265-SL*z                                         # middle of a leg, metres from the centre line
for s in (-1, 1):                                                 # front frame, back frame
    for X in (-.755, .755):
        k = len(B.f)
        B.prism("leg", [(s*.235, 0), (s*.295, 0), (s*(leg(1.1)+.03), 1.1), (s*(leg(1.1)-.03), 1.1)], X-.03, X+.03, axis="x")
        uv(k, lambda p: (3.5*CELL+p.x % .05*200, max(p.z/1.1, .001)*CELL), lambda p: max(v.z for v in p) > 1)
        uv(k, lambda p: (3.5*CELL, 3), lambda p: max(v.z for v in p) < .01)
    for z in (.354, .658, .963):
        k = len(B.f); y = s*(leg(z)+.04); B.box("white", (-.9, y-.0125, z-BH/2), (.9, y+.0125, z+BH/2), tilt=np.degrees(a)*s)
        uv(k, lambda p: ((p.x*-s+.9)/1.8*(N-2)+1, 3*CELL+1+(.5+(p.z-z)/BH*.98)*(512/1.8*BH-3)), lambda p: max(v.x for v in p)-min(v.x for v in p) > 1 and s*sum(v.y for v in p)/4 > abs(y)+.008)
u, n = Vector((0, np.sin(a), np.cos(a))), Vector((0, -np.cos(a), np.sin(a))); c = Vector((0, -leg(.658)-.04, .658))+n*.02
q = [c+Vector((x, 0, 0))+u*z for x, z in ((0, -.337), (.337, 0), (0, .337), (-.337, 0))]; k = len(B.f)
B.solid("sign", [p+n*d for d in (-.012, .006) for p in q], [(0, 1, 2, 3), (4, 5, 6, 7)]+[(i, (i+1) % 4, (i+1) % 4+4, i+4) for i in range(4)])
def on_sign(p):
    x, z = (p-c).x/.337, (p-c).dot(u)/.337; return 2*CELL+1+(CELL-2)*(x+z+1)/2, 1+(CELL-2)*(z-x+1)/2
uv(k, on_sign, lambda p: abs((p[1]-p[0]).cross(p[2]-p[0]).normalized().dot(n)) > .9)
B.box("grey", (-.74, -.02, 1.045), (.74, .02, 1.085))             # hinge rail
for X in (-.755, .755):
    B.box("black", (X-.055, -.035, 1.09), (X+.055, .035, 1.135))
    B.cyl("amber", (X, -.027, 1.205), (X, .027, 1.205), .0995, 10); L.cyl(None, (X, -.04, 1.205), (X, .04, 1.205), .076, 10)
finish(B, L)
