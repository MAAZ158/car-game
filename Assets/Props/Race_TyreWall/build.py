import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
# tyre skin, laid out in metres from the cell corner: a side face of a tyre covers u 0..0.4 m (its height) and v 0..0.2 m
v, u = np.meshgrid((np.arange(CELL)+.5)/CELL*2, (np.arange(CELL)+.5)/CELL*2, indexing="ij")
edge = (u < .045) | ((u > .355) & (u < .445))                    # dark rounded shoulders: each tyre gets an outline
groove = np.abs(u-.2) < .008         # one thin groove round the middle of the tread
sipe = (((v*18+u*6) % 1) < .18) & ~edge & ~groove                 # slanted tread blocks
def tread(s):
    b = np.ones((CELL, CELL)); b[sipe] = .8; b[groove] = .7; b[edge] = .3
    h = np.ones((CELL, CELL)); h[sipe] = .6; h[groove] = .4; h[edge] = .1
    return b*(.95+.08*np.random.default_rng(s).random((CELL, CELL))), h, .85, 0
PATTERNS["tread"] = tread
colours(red=(178, 28, 30, "tread"), white=(216, 216, 211, "tread"), hole=(16, 16, 18))
B = Piece("Body")
R = .3/cos(pi/10)                                                 # 10 sides, flats 0.30 from the middle: stacks touch, ends flat at x = +-1.2
for i, x in enumerate((-.9, -.3, .3, .9)):
    c = "red" if i % 2 == 0 else "white"
    for j, (z0, z1) in enumerate(((0, .40), (.39, .81), (.80, 1.2))):
        B.cyl(c, (x, 0, z0), (x, 0, z1), R-(.025 if j == 1 else 0), 10)   # middle tyre thinner: a deep seam between tyres, no shared faces
    B.cyl("hole", (x, 0, 1.205), (x, 0, 1.0), .2, 8, 0)                   # dark hole: flat top, cone hidden inside the tyre
finish(B)
