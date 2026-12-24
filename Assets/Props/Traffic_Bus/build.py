import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
colours(paint=(228, 230, 230, "gloss"), blue=(28, 74, 176, "gloss"), glass=(38, 44, 48, "gloss"), tyre=(22, 22, 22), hub=(150, 152, 156, "metal"), black=(30, 31, 33),
        seat=(34, 60, 120), line=(140, 143, 146), orange=(232, 120, 20, "gloss"), plate=(52, 92, 66), lens=(96, 100, 104, "gloss"), grille=(70, 72, 76, "slats"))
B, W, L, T = Piece("Body"), Piece("Windows"), Piece("Lamps"), Piece("TailLamps")
# length along y, front at -y; the bus drives on the left, so its doors are on its left side, +x
F, R, HW, ZM = -5.17, 5.17, 1.18, 1.34                                 # front, rear, half width, height where the upper body starts
AX = (-2.78, 2.48); WR = .46                                           # axles, wheel radius
fy = lambda z: F+.17*max(0, z-ZM)/(2.80-ZM)                            # the front leans back a little above ZM
arch = lambda y: [(y+.60*cos(a), .46+.60*sin(a)) for a in np.linspace(pi+.2, -.2, 9).tolist()]
B.prism("paint", [(F, .30), *arch(AX[0]), *arch(AX[1]), (R-.10, .34), (R, .50), (R, ZM+.01), (F, ZM+.01)], -HW, HW, axis="x")      # lower body with wheel arches
sec = [(-HW, ZM), (HW, ZM), (HW, 2.56), (HW-.05, 2.70), (HW-.17, 2.80), (-HW+.17, 2.80), (-HW+.05, 2.70), (-HW, 2.56)]; n = len(sec)
B.solid("paint", [(x, fy(z), z) for x, z in sec]+[(x, R-.10*max(0, z-ZM)/(2.80-ZM), z) for x, z in sec], [tuple(range(n)), tuple(range(n, 2*n))]+[(i, (i+1) % n, (i+1) % n+n, i+n) for i in range(n)])      # upper body, round roof edges
B.box("black", (-.80, -4.6, .26), (.80, 5.10, 1.10))                   # underside, closes the arches
for y in AX:
    for s in (-1, 1):
        B.cyl("tyre", (s*.70, y, WR), (s*1.12, y, WR), WR, 16); B.cyl("hub", (s*1.10, y, WR), (s*1.135, y, WR), .29, 14); B.cyl("black", (s*1.12, y, WR), (s*1.15, y, WR), .11, 8)
def slab(P, c, q, d=.012):
    """flat plate on the four points q, d thick to both sides of them"""
    q = [Vector(p) for p in q]; m = (q[1]-q[0]).cross(q[3]-q[0]).normalized()*d; P.solid(c, [p-m for p in q]+[p+m for p in q], [(0, 1, 2, 3), (4, 5, 6, 7)]+[(i, (i+1) % 4, (i+1) % 4+4, i+4) for i in range(4)])
def front(c, x0, x1, z0, z1, d=.012, P=B): slab(P, c, [(x0, fy(z0), z0), (x1, fy(z0), z0), (x1, fy(z1), z1), (x0, fy(z1), z1)], d)

# ---- sides: dark window band, lit panes, seats, doors, stripe
def side(P, c, s, y0, y1, z0, z1, d): P.box(c, (s*(HW-.02), y0, z0), (s*(HW+d), y1, z1))
DOORS = ((-4.72, -3.56), (-.46, .80))
def pane(s, y0, y1, seats=2, bar=True):
    side(W, None, s, y0, y1, 1.42, 2.46, .014)
    if bar: side(B, "black", s, y0-.02, y1+.02, 2.10, 2.14, .022)
    for k in range(seats): m = y0+(k+.5)*(y1-y0)/seats; side(B, "seat", s, m-.10, m+.18, 1.425, 1.74, .020)
side(B, "glass", 1, -4.98, 4.86, 1.36, 2.52, .006); side(B, "glass", -1, -4.98, 4.86, 1.36, 2.52, .006)
for a, b in ((-3.42, -2.06), (-1.94, -.58), (.94, 2.18), (2.30, 3.50), (3.62, 4.78)): pane(1, a, b)
for i in range(7): pane(-1, -3.72+i*1.22, -3.72+i*1.22+1.10)
side(B, "lens", -1, -4.86, -3.92, 1.42, 2.46, .012)                    # driver's window, not lit
for a, b in DOORS:
    side(B, "black", 1, a, b, .34, 2.56, .024); m = (a+b)/2
    for p, q in ((a+.09, m-.04), (m+.04, b-.09)): side(W, None, 1, p, q, .52, 2.42, .032)
    side(B, "line", 1, m-.02, m+.02, .40, 2.46, .040)
    for p in (m-.10, m+.08): side(B, "orange", 1, p, p+.025, 1.05, 1.60, .046)      # handrails behind the glass
for a, b in ((F+.02, DOORS[0][0]), (DOORS[0][1], DOORS[1][0]), (DOORS[1][1], R-.02)): side(B, "blue", 1, a, b, 1.10, 1.31, .008)
side(B, "blue", -1, F+.02, R-.02, 1.10, 1.31, .008)
for s in (1, -1):
    side(B, "line", s, 3.70, 3.71, .40, 1.09, .006); side(B, "line", s, 3.71, R-.02, .72, .73, .006); side(B, "grille", s, 4.92, 5.06, 1.62, 1.92, .010)      # engine flap seams, vent
    side(B, "orange", s, -1.98, -1.90, .72, .82, .012); side(B, "paint", s, 1.30, 1.55, .62, .82, .010)

# ---- front: windscreen, blank dark route board, wipers, lights, bumper
front("black", -1.12, 1.12, 1.36, 2.70); front("glass", -1.06, 1.06, 1.42, 2.28, .020); front("lens", -.98, .98, 2.36, 2.64, .020)
B.box("blue", (-HW-.008, F-.010, 1.10), (HW+.008, F+.05, 1.31))
for s in (1, -1): slab(B, "black", [(s*.10, fy(1.44)-.03, 1.44), (s*.13, fy(1.44)-.03, 1.44), (s*.55, fy(2.02)-.03, 2.05), (s*.52, fy(2.02)-.03, 2.05)], .010)
B.box("paint", (-HW-.01, F-.05, .28), (HW+.01, F+.10, .62)); B.box("black", (-.42, F-.058, .33), (.42, F-.04, .52)); B.box("plate", (-.19, F-.070, .30), (.19, F-.05, .50))
for s in (1, -1):
    B.box("black", (s*.66, F-.020, .70), (s*(HW+.006), F+.30, 1.02)); L.box(None, (s*.76, F-.034, .75), (s*1.08, F-.01, .97))      # headlight in its dark frame
    B.box("orange", (s*.80, F-.062, .42), (s*1.04, F-.04, .50))
    B.bar("black", (s*1.08, fy(2.6)+.02, 2.60), (s*1.20, F-.02, 2.56), .035); B.box("black", (s*1.13, F-.07, 2.02), (s*1.26, F+.01, 2.46)); B.bar("black", (s*1.20, F-.02, 2.58), (s*1.20, F-.02, 2.40), .035)      # mirrors
B.box("black", (-1.1, F+.05, .72), (1.1, F+.70, 1.0))                  # hidden, joins the headlights and the underside
# ---- rear
B.box("black", (-1.02, R-.12, 1.72), (1.02, R-.018, 2.56)); W.box(None, (-.94, R-.10, 1.80), (.94, R-.008, 2.48)); B.box("blue", (-HW-.008, R-.05, 1.10), (HW+.008, R+.010, 1.31))
for k in range(5): B.box("seat", (-.80+k*.34, R-.08, 1.76), (-.56+k*.34, R+.000, 2.02))
B.box("line", (-.86, R-.02, .66), (.86, R+.006, .67)); B.box("line", (-.86, R-.02, 1.40), (.86, R+.006, 1.41))
for s in (1, -1):
    B.box("line", (s*.86, R-.02, .66), (s*.87, R+.006, 1.41)); T.box(None, (s*.95, R-.02, .63), (s*1.10, R+.022, 1.06)); B.box("orange", (s*.95, R-.02, 1.055), (s*1.10, R+.022, 1.19)); T.box(None, (s*1.0, R-.02, .52), (s*1.09, R+.052, .65))
B.box("paint", (-HW-.01, R-.10, .38), (HW+.01, R+.04, .64)); B.box("plate", (.30, R-.02, .80), (.66, R+.014, 1.00)); B.box("grille", (-.60, R-.02, .74), (.10, R+.010, 1.02))
T.box(None, (-.16, R-.12, 2.60), (.16, R-.06, 2.65))                   # high stop light
# ---- roof: cooling unit and two hatches
B.solid("paint", [(x*k, y, z) for z, k, y0, y1 in ((2.79, 1, -2.70, .35), (3.0, .92, -2.50, .20)) for x, y in ((-.80, y0), (.80, y0), (.80, y1), (-.80, y1))], [(0, 1, 2, 3), (4, 5, 6, 7)]+[(i, (i+1) % 4, (i+1) % 4+4, i+4) for i in range(4)])
B.box("line", (-.70, -1.20, 2.98), (.70, -1.18, 3.004))
for y in (-4.0, 3.6): B.box("paint", (-.33, y-.33, 2.79), (.33, y+.33, 2.87))
finish(B, W, L, T)
bpy.data.objects["Body"].data.set_sharp_from_angle(angle=radians(24))      # panels stay flat, wheels round
