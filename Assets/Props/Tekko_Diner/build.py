# Tekko Yard truckers' diner after Maaz's picture: cream walls, red metal roof, glass front, a real room, lit sign on a pole. All four sides are finished.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Tekko"))
from tekko import *
tekko_sheet(); inside(); B, R, L = Plant("Body"), Plant("Rooms"), Plant("Lamps")
X0, X1, YF, YB, T = -7.23, 9.52, -3.20, 3.85, .20                       # outside of the walls, thickness
FL, SILL, HEAD, WALL, EAVE, RIDGE, YR = .40, 1.42, 3.62, 4.09, 4.46, 5.32, -.95      # floor, window from-to, top of the wall, roof edge, roof ridge and its place
RX0, RX1, RY0, RY1 = -7.50, 9.80, -4.08, 4.10                           # roof
D0, D1 = -.30, 2.60                                                     # door
GREY, DARK = "wreck_grey", "iron"
count = [0]
def tall(c, p, h=None):
    """face p (lower left, lower right, upper right, upper left): its edges are the seams of the strip, rust runs go up and down"""
    if REG[c][5] is None: return list(p), B.uvs(c, [0]*4, [0]*4)
    count[0] += 1; k = count[0]*5 % 8/8+.008; z = [q[2] for q in p]; h = max(h or max(z)-min(z), .01); m = min(h/10, .108)/h; a, b = B.at(c, 0), B.at(c, 1); a, b = (b, a) if count[0] % 2 else (a, b); return list(p), [(k+(q[2]-min(z))*m, v) for q, v in zip(p, (a, b, b, a))]
def at(face, a, o, z): return {"f": (a, YF-o, z), "k": (a, YB+o, z), "l": (X0-o, a, z), "r": (X1+o, a, z)}[face]      # a: x or y of the place, o: metres in front of the wall
def box(face, c, a0, a1, o0, o1, z0, z1, skip="", part=None): p, q = at(face, a0, o0, z0), at(face, a1, o1, z1); (part or B).block(c, tuple(map(min, p, q)), tuple(map(max, p, q)), skip)
rnd = np.random.RandomState(5); OUT = []
def wall(face, cuts, z0, z1, c="loco_pale", dirt=False):
    """solid piece of wall: outer face in panels between the cuts, inner face, top; seams and rain marks 8 mm in front of it"""
    on = lambda c, pts: OUT.append(([at(face, a, .008, z) for a, z in (pts if face in "fr" else pts[::-1])], B.uvs(c, [0]*len(pts), [0]*len(pts))))
    for u in cuts[1:-1]: on(DARK, [(u-.014, z0), (u+.014, z0), (u+.014, z1), (u-.014, z1)])
    if dirt:                                                            # thin rain marks under the roof
        for a, b in zip(cuts, cuts[1:]):
            for i in range(2): u = a+(b-a)*(i+rnd.uniform(.15, .85))/2; w = rnd.uniform(.012, .026); on("pipe_pale", [(u, z1-rnd.uniform(.5, 1.5)), (u+w, z1), (u-w, z1)])
    s = 1 if face in "fr" else -1; f = []; q = lambda a, b, o: [at(face, u, o, z) for u, z in ((a, z0), (b, z0), (b, z1), (a, z1))][::s]
    for a, b in zip(cuts, cuts[1:]): f.append(tall(c, [at(face, u, 0, z) for u, z in (((a, z0), (b, z0), (b, z1), (a, z1)) if s > 0 else ((b, z0), (a, z0), (a, z1), (b, z1)))]))
    a, b = cuts[0], cuts[-1]; g = [at(face, u, -T, z) for u, z in ((b, z0), (a, z0), (a, z1), (b, z1))]; t = [at(face, a, 0, z1), at(face, b, 0, z1), at(face, b, -T, z1), at(face, a, -T, z1)]
    for p in (g, t): p = p[::s]; f.append((p, B.uvs("tank", [0]*4, [0]*4)))
    B.skin(f)
def lathe(part, c, rows, at=(0, 0), n=6, top=None):
    """round thing in flat colour; rows (r, z) from the bottom up, top: colour of a flat lid"""
    g = [part.circle(r, z, n, at) for r, z in rows]; part.grid(g, lambda i, j: part.uvs(c, [0]*4, [0]*4))
    if top: part.skin([(g[-1], part.uvs(top, [0]*n, [0]*n))])

# ================================================================ foot, steps
B.block("concrete", (X0-.08, YF-.08, 0), (X1+.08, YB+.08, FL)); B.block("concrete", (-.77, -3.76, 0), (3.07, YF-.07, FL-.02), "bk"); B.block("concrete", (-.77, -4.20, 0), (3.07, -3.75, .19), "bk")
B.block("concrete", (3.35, YB+.07, 0), (5.15, 4.20, .20), "bf")
# ================================================================ walls
LB, RB = [-6.95, -4.73, -2.52, D0], [D1, 4.80, 7.00, 9.24]               # window bars in front
SB = [-2.92, -1.30, .35]                                                 # and on both sides
for bars in (LB, RB):
    wall("f", bars, FL-.02, SILL-.04); box("f", "band_red", bars[0], bars[-1], -.01, .03, 1.02, 1.28, "klr"); box("f", DARK, bars[0], bars[-1], -T-.03, .07, SILL-.08, SILL+.02, "lr")
    for x in bars: box("f", DARK, x-.045, x+.045, -.13, .03, SILL, HEAD+.02, "bt")
box("f", DARK, X0+.2, X1-.2, -.15, .05, HEAD, HEAD+.09, "lr"); wall("f", [X0+.1, LB[1], LB[2], D0, D1, RB[1], RB[2], X1-.1], HEAD+.05, WALL+.02)
for x in (D0, D1): box("f", DARK, x-.08, x+.08, -.16, .06, FL-.02, HEAD+.02, "bt")
box("f", DARK, D0, D1, -.14, .04, 2.90, 3.02, "lr")
for f in "lr":
    wall(f, SB, FL-.02, SILL-.04); wall(f, SB, HEAD+.05, WALL+.02); wall(f, [.35, 2.10, YB], FL-.02, WALL+.02, dirt=True)
    box(f, DARK, SB[0], SB[-1], -T-.03, .07, SILL-.08, SILL+.02); box(f, DARK, SB[0], SB[-1], -.15, .05, HEAD, HEAD+.09)
    for y in SB[1:]: box(f, DARK, y-.045, y+.045, -T-.02 if y > 0 else -.13, .04, SILL, HEAD+.02, "bt")
    box(f, "band_red", YF+.2, YB, -.01, .025, 1.02, 1.28, "b"+("r" if f == "l" else "l")); box(f, "band_red", .40, YB, -.01, .025, 1.40, 1.48, "b"+("r" if f == "l" else "l"))
wall("k", [X0, -5.4, -3.6, -1.75, .05, 1.85, 3.45, 5.05, 7.05, X1], FL-.02, WALL+.02, dirt=True)
B.skin(OUT)
for a, b in ((X0, 3.40), (5.08, X1)): box("k", "band_red", a, b, -.01, .025, 1.02, 1.28, "bf"); box("k", "band_red", a, b, -.01, .025, 1.40, 1.48, "bf")
RED = ("wreck_red", "loco_red", "wreck_red", "pipe_red", "wreck_red")     # the panels of the roof are not all equally faded
for x in (X0+.12, X1-.12): B.block(GREY, (x-.16, YF-.05, FL-.02), (x+.16, YF+.28, WALL+.02), "bt")      # corner posts
for x in (-4.92, 7.36):                                                 # small windows at the back
    box("k", DARK, x-.95, x+.95, -.01, .07, 2.92, 3.68, "f"); B.skin([B.sheet("win_off", at("k", b, .075, 0)[:2], at("k", a, .075, 0)[:2], 3.0, 3.60) for a, b in ((x-.87, x-.03), (x+.03, x+.87))])
box("k", DARK, 3.44, 5.04, -.01, .06, FL-.02, 3.0, "bf"); box("k", GREY, 3.54, 4.94, .05, .085, FL-.01, 2.90, "bf"); box("k", DARK, 3.66, 3.72, .08, .16, 1.45, 1.75, "f"); box("k", DARK, 3.60, 3.86, .08, .13, 1.56, 1.63, "f")
box("k", DARK, 3.98, 4.50, -.01, .12, 3.20, 3.44, "f"); box("k", "lampglow", 4.02, 4.46, .06, .20, 3.17, 3.33, "f")
# ================================================================ roof: seams as real ribs, closed below
n = 26; xs = np.linspace(RX0, RX1, n+1); F = []; slope = lambda y: EAVE+(RIDGE-.05-EAVE)*((y-RY0)/(YR-RY0) if y < YR else (RY1-y)/(RY1-YR))
for y, d in ((RY0, 1), (RY1, -1)):
    lo, hi = EAVE, slope(YR)
    for i, (a, b) in enumerate(zip(xs, xs[1:])): F.append(tall(RED[(i*3+d) % 5], [(a, y, lo), (b, y, lo), (b, YR, hi), (a, YR, hi)] if d > 0 else [(b, y, lo), (a, y, lo), (a, YR, hi), (b, YR, hi)]))
    for x in xs[1:-1]:
        for s in (-1, 1):
            p = [(x+s*.045, y, lo), (x, y, lo+.075), (x, YR, hi+.075), (x+s*.045, YR, hi)]; F.append((p if s*d < 0 else p[::-1], B.uvs("loco_red", [0]*4, [0]*4)))
for x, s in ((RX0, -1), (RX1, 1)):                                      # gables
    ys = [RY0, -2.5, YR, .35, 1.6, 2.85, RY1]
    for i, (a, b) in enumerate(zip(ys, ys[1:])): p = [(x, a, WALL), (x, b, WALL), (x, b, slope(b)), (x, a, slope(a))]; F.append(tall(RED[(i*3+s) % 5], p if s > 0 else [p[1], p[0], p[3], p[2]], 1.2))
B.skin(F)
B.skin([([(RX0, RY1, WALL), (RX1, RY1, WALL), (RX1, RY0, WALL), (RX0, RY0, WALL)], B.uvs("loco_pale", [0]*4, [0]*4))]+[([(a, y, WALL), (b, y, WALL), (b, y, EAVE), (a, y, EAVE)], B.uvs("band_red", [0, 17, 17, 0], [0, 0, .4, .4])) for a, b, y in ((RX0, RX1, RY0), (RX1, RX0, RY1))])
B.block("band_red", (RX0-.0, YR-.17, RIDGE-.09), (RX1, YR+.17, RIDGE), "b")
for y, s in ((RY0, -1), (RY1, 1)): B.block(DARK, (RX0, min(y-s*.02, y+s*.09), EAVE-.10), (RX1, max(y-s*.02, y+s*.09), EAVE+.04), "f" if s > 0 else "k")      # gutters
for x in (RX0+.03, RX1-.03):
    for y in (RY0, RY1): B.beam(DARK, (x, y, EAVE+.02), (x, YR, slope(YR)+.02), .06, .12, "")
for x in (X0+.38, X1-.38):                                              # rain pipes at the back
    p = [(x, RY1+.02, EAVE-.08), (x, RY1+.02, 4.12), (x, YB+.08, 3.80), (x, YB+.08, .12)]; [B.beam(GREY, a, b, .10) for a, b in zip(p, p[1:])]
    for z in (1.9, 3.3): B.block(DARK, (x-.09, YB-.01, z), (x+.09, YB+.145, z+.06), "f")
# air conditioners, chimney
for x in (-4.02, -1.76):
    y0, y1, z0, z1 = .95, 1.78, slope(1.78)+.10, 6.12; B.block("tank", (x-.74, y0, slope(.95)+.10), (x+.74, y1, z1)); B.block(DARK, (x-.80, y0-.05, slope(1.78)-.02), (x+.80, y0+.10, slope(.95)+.13)); B.block(DARK, (x-.80, y1-.15, slope(1.9)-.03), (x+.80, y1+.05, z0+.05))
    c = (x-.22, 5.70); q = lambda r, y, n=12: [(c[0]+r*cos(2*pi*(i+.5)/n), y, c[1]+r*sin(2*pi*(i+.5)/n)) for i in range(n)]; B.skin([(q(.34, y0-.006), B.uvs("hollow", [0]*12, [0]*12)), (q(.10, y0-.012, 6), B.uvs("tank", [0]*6, [0]*6))])
    for i in range(5): a = 2*pi*i/5; B.skin([([(c[0]+r*cos(a+e), y0-.009, c[1]+r*sin(a+e)) for r, e in ((.09, 0), (.30, .0), (.30, .5))], B.uvs(DARK, [0]*3, [0]*3))])
    B.skin([([(x+b, y1+.006, z0+.12), (x+a, y1+.006, z0+.12), (x+a, y1+.006, z1-.1), (x+b, y1+.006, z1-.1)], B.uvs("hollow", [0]*4, [0]*4)) for a, b in ((-.62, .10),)]+[([(x+.10, y1+.012, z), (x-.62, y1+.012, z), (x-.62, y1+.012, z+.05), (x+.10, y1+.012, z+.05)], B.uvs("tank", [0]*4, [0]*4)) for z in np.arange(z0+.2, z1-.15, .13)])
    B.beam(DARK, (x+.80, 1.2, 5.55), (x+.80, 1.2, 5.0), .07); B.beam(DARK, (x+.70, 1.2, 5.55), (x+.82, 1.2, 5.55), .07)
v = (6.92, 2.45); B.block(DARK, (v[0]-.36, v[1]-.36, slope(2.81)-.02), (v[0]+.36, v[1]+.36, slope(2.09)+.05)); lathe(B, GREY, [(.21, 4.7), (.21, 6.12)], v, 8); lathe(B, "tank", [(.15, 6.04), (.38, 6.12), (.02, 6.36)], v, 8, "tank")
# ================================================================ sign on its pole, turned towards the street
A = radians(45.5); HW, HT, Z0, Z1 = 1.95, .20, 8.27, 11.07; tx, ty = cos(A), sin(A); C = (-9.80+HW*tx+HT*ty, -2.52); P = lambda s, o, z: (C[0]+s*tx+o*ty, C[1]+s*ty-o*tx, z)      # s: along the sign, o: in front of it
B.block("concrete", (C[0]-.72, C[1]-.72, 0), (X0, C[1]+.72, .07)); B.block("band_red", (C[0]-.56, C[1]-.56, .05), (C[0]+.56, C[1]+.56, .24)); lathe(B, GREY, [(.29, .2), (.29, 2.0), (.15, 2.18)], C, 8); lathe(B, GREY, [(.21, 1.9), (.17, Z0+.05)], C, 8); lathe(B, DARK, [(.33, 1.90), (.33, 2.04), (.20, 2.10)], C, 8)
def rim(w, r):
    """outline of the sign w metres inside its edge"""
    h = (Z1-Z0)/2-w; m = (Z0+Z1)/2; a = HW-w; return [(sx*(a-r)+r*cos(t), m+sz*(h-r)+r*sin(t)) for sx, sz, t0 in ((1, -1, -pi/2), (1, 1, 0), (-1, 1, pi/2), (-1, -1, pi)) for t in (t0, t0+pi/4, t0+pi/2)]
O, I = rim(0, .26), rim(.15, .15); F = []; n = len(O)
for s in (1, -1):
    for i in range(n): j = (i+1) % n; p = [P(O[i][0], s*HT, O[i][1]), P(O[j][0], s*HT, O[j][1]), P(I[j][0], s*HT, I[j][1]), P(I[i][0], s*HT, I[i][1])]; F.append((p[::s], B.uvs("loco_red", [0]*4, [0]*4)))
    F.append(([P(a, s*HT, z) for a, z in I][::s], B.uvs("sign", [0]*n, [0]*n)))
for i in range(n): j = (i+1) % n; p = [P(O[j][0], HT, O[j][1]), P(O[i][0], HT, O[i][1]), P(O[i][0], -HT, O[i][1]), P(O[j][0], -HT, O[j][1])]; e = (Vector(p[1])-Vector(p[0])).length; F.append((p, B.uvs("band_red", [0, e, e, 0], [0, 0, .4, .4])))
B.skin(F)
# "diner" in katakana on both sides (Maaz's wish): brush lines of each letter in a box 1 x 1, u to the right, v up
DA = [[(.40, .98), (.05, .48)], [(.30, .79), (.86, .79), (.64, .36), (.18, .00)], [(.32, .56), (.68, .33)], [(.86, 1.09), (.95, .91)], [(1.04, 1.14), (1.13, .96)]]
I_ = [[(.88, .98), (.56, .66), (.06, .42)], [(.58, .69), (.58, .00)]]; NA = [[(.04, .66), (.96, .66)], [(.54, .99), (.52, .44), (.20, .00)]]; BAR = [[(.05, .50), (.95, .50)]]
def stroke(pts, w=.085):
    """line of even width with mitred corners -> four-cornered pieces"""
    q = [Vector(p) for p in pts]; d = [(b-a).normalized() for a, b in zip(q, q[1:])]; l, r = [], []
    for i, p in enumerate(q): e, g = d[max(i-1, 0)], d[min(i, len(d)-1)]; n = Vector((-e.y-g.y, e.x+g.x)).normalized(); n *= w/max(.5, n.dot(Vector((-e.y, e.x)))); l.append(p+n); r.append(p-n)
    return [(r[i], r[i+1], l[i+1], l[i]) for i in range(len(d))]
for s in (1, -1):
    B.skin([([P(s*(-1.60+.81*k+.74*c.x), s*(HT+.009), 8.96+1.30*c.y) for c in q], B.uvs("loco_red", [0]*4, [0]*4)) for k, letter in enumerate((DA, I_, NA, BAR)) for line in letter for q in stroke(line, .085 if line[0][1] < 1 else .047)])
for s in (-1, 1): B.beam(DARK, P(s*.10, 0, Z0-.42), P(s*.55, 0, Z0+.04), .06)
for s in (-.95, .95):                                                   # two lamps over each side
    for d in (-1, 1):
        q = [P(s, d*.05, Z1-.05), P(s, d*.16, Z1+.20), P(s, d*.52, Z1+.20), P(s, d*.60, Z1-.10)]; [B.beam(DARK, a, b, .05) for a, b in zip(q, q[1:])]
        c = P(s, d*.60, 0)[:2]; lathe(B, DARK, [(.17, Z1-.26), (.015, Z1)], c, 6); lathe(B, "lampglow", [(.01, Z1-.32), (.175, Z1-.25)], c, 6)
lathe(B, DARK, [(.05, Z1-.05), (.05, 11.30), (.15, 11.34), (.15, 11.44)], C, 6, DARK); lathe(B, "beacon", [(.11, 11.42), (.12, 11.70), (.07, 11.80)], C, 6, "beacon")

# ================================================================ the room
G0 = FL+.012; IX0, IX1, IY0, IY1, CE = X0+T+.012, X1-T-.012, YF+T+.012, YB-T-.012, 3.97
def bx(c, x0, x1, y0, y1, z0, z1, skip="b"): R.block(c, (x0, y0, G0+z0-(.03 if z0 == 0 else 0)), (x1, y1, G0+z1), skip)
def q4(c, p): e, h = (Vector(p[1])-Vector(p[0])).length, (Vector(p[3])-Vector(p[0])).length; return p, R.uvs(c, [0, e, e, 0], [0, 0, h, h])
def inner(a, b, z0, z1): return q4("plaster", [(*a, z0), (*b, z0), (*b, z1), (*a, z1)])
R.skin([inner((IX0, IY1), (IX1, IY1), FL, CE), inner((IX0, .35), (IX0, IY1), FL, CE), inner((IX1, IY1), (IX1, .35), FL, CE)]+[inner(a, b, z0, z1) for z0, z1 in ((FL, SILL-.05), (HEAD+.05, CE)) for a, b in (((IX0, IY0), (IX0, .35)), ((IX1, .35), (IX1, IY0)), ((IX1, IY0), (D1, IY0)), ((D0, IY0), (IX0, IY0)))]+[inner((D1, IY0), (D0, IY0), HEAD+.05, CE)])
R.block("ceiling", (IX0-.05, IY0-.05, CE), (IX1+.05, IY1+.05, CE+.09), "t")
R.block("plaster", (LB[0], YF-.022, HEAD+.10), (RB[-1], YF+.01, WALL-.01), "kbt")      # band over the windows, lit by the light under the roof
for a, b in ((-6.75, D0-.15), (D1+.15, 9.05)): L.block(None, (a, YF-.20, WALL-.07), (b, YF-.10, WALL+.01), "t")
KY = .62                                                                # chequered floor up to the counter
t = .545; nx, ny = 30, 7; w = (IX1-IX0)/nx; R.skin([q4("grey", [(IX0, KY, G0-.004), (IX1, KY, G0-.004), (IX1, IY1, G0-.004), (IX0, IY1, G0-.004)]), q4("cream", [(IX0, IY0-.1, G0-.004), (IX1, IY0-.1, G0-.004), (IX1, KY, G0-.004), (IX0, KY, G0-.004)])]+[(p, R.uvs("cognac", [0]*4, [0]*4)) for i in range(nx) for j in range(ny) if (i+j) % 2 for h in [(KY-IY0)/ny] for p in [[(IX0+w*(i+a), IY0+h*(j+b), G0) for a, b in Q4]]])
def bench(x, d, y0=IY0+.03, y1=-1.72):
    """red bench whose back is at x and that looks along d"""
    a, b = sorted((x, x+d*.60)); bx("dark", a+.03, b-.03, y0, y1-.05, 0, .16, "bt"); bx("red", a, b, y0, y1, .14, .50, ""); p = [(x, .48), (x+d*.17, .48), (x+d*.09, 1.18), (x+d*.05, 1.22), (x, 1.22)]; R.prism("red", [(u, G0+z) for u, z in p], y0, y1)
def things(x, y, z):
    """napkins, ketchup, mustard"""
    bx("silver", x-.09, x+.09, y-.06, y+.06, z-.01, z+.17); lathe(R, "red", [(.045, G0+z-.01), (.045, G0+z+.17), (.012, G0+z+.25)], (x+.17, y+.05), 4); lathe(R, "yellow", [(.04, G0+z-.01), (.04, G0+z+.15), (.012, G0+z+.22)], (x-.17, y+.05), 4)
def table(x, y0=IY0+.03, y1=-1.80, w=1.10): bx("cream", x-w/2, x+w/2, y0, y1, .78, .85, ""); bx("silver", x-w/2-.012, x+w/2+.012, y0, y1+.012, .795, .835, "btk"); m = (y0+y1)/2; bx("dark", x-.06, x+.06, m-.06, m+.06, 0, .79, "bt"); bx("dark", x-.28, x+.28, m-.20, m+.20, 0, .05); things(x, y0+.42, .85)
def pendant(x, y): R.beam("black", (x, y, CE+.03), (x, y, 2.90), .03); lathe(R, "lampshade", [(.27, 2.70), (.24, 2.82), (.13, 2.94), (.012, 3.02)], (x, y), 8); R.skin([(R.circle(.27, 2.70, 8, (x, y))[::-1], R.uvs("lit", [0]*8, [0]*8))])
for s in (IX0+.08, IX1-.08-5.90):                                       # two booths on each side of the door
    bench(s, 1); table(s+1.47); bench(s+2.93, -1); bench(s+2.97, 1); table(s+4.43); bench(s+5.90, -1); pendant(s+1.47, -2.3); pendant(s+4.43, -2.3)
bx("cream", 8.05, IX1-.02, -.98, .02, .78, .85, ""); bx("dark", 8.62, 8.74, -.54, -.42, 0, .79, "bt"); things(8.8, -.48, .85)      # one more table at the side window
bx("dark", 8.08, IX1-.05, .25, .75, 0, .16, "bt"); bx("red", 8.05, IX1-.02, .20, .80, .14, .50, ""); bx("red", 8.05, IX1-.02, .66, .82, .48, 1.22); pendant(8.7, -.48)
# counter with seven stools
CX0, CX1 = -3.55, 4.20; bx("grey", CX0+.10, CX1-.10, .72, 1.30, 0, 1.06, "bt"); bx("dark", CX0+.08, CX1-.08, .70, 1.32, 0, .14, "bt"); bx("silver", CX0, CX1, .52, 1.40, 1.05, 1.13, ""); bx("red", CX0+.12, CX1-.12, .705, .73, .52, .62, "bkt")
for i in range(7): x = CX0+.55+(CX1-CX0-1.1)*i/6; lathe(R, "silver", [(.22, G0-.02), (.04, G0+.06), (.04, G0+.72)], (x, .16), 6); lathe(R, "silver", [(.02, G0+.66), (.21, G0+.75)], (x, .16), 8); lathe(R, "red", [(.21, G0+.75), (.21, G0+.82), (.15, G0+.86)], (x, .16), 8, "red")
for x in (-2.6, 0, 2.7): things(x, .95, 1.13)
for x in (-1.4, 1.5): lathe(R, "white", [(.05, G0+1.12), (.06, G0+1.23)], (x, .8), 6, "dark")
lathe(R, "glass", [(.17, G0+1.12), (.17, G0+1.32), (.03, G0+1.42)], (-3.1, .98), 8); bx("black", 3.45, 3.85, .78, 1.12, 1.12, 1.36); bx("silver", 3.50, 3.80, .77, .79, 1.24, 1.32, "bk")
# kitchen along the back wall
def front(x0, x1, y, rows, c="dark"): R.skin([q4(c, [(x0, y, G0+z0), (x1, y, G0+z0), (x1, y, G0+z1), (x0, y, G0+z1)]) for z0, z1 in rows])
def unit(x0, x1, c="grey", h=.96, n=2):
    y = IY1-.68; bx(c, x0, x1, y, IY1+.02, 0, h-.05, "bkt"); bx("silver", x0-.02, x1+.02, y-.04, IY1+.02, h-.06, h, "k")
    for i in range(n): a, b = x0+(x1-x0)*i/n+.05, x0+(x1-x0)*(i+1)/n-.05; front(a, b, y-.004, ((.12, .60), (.65, .84)), "silver"); front(a+.1, b-.1, y-.009, ((.72, .75), (.52, .55)), "black")
unit(-4.55, -1.70, n=4); unit(2.30, 4.80, n=3); unit(7.05, IX1-.02, n=3)
for a, b, k in ((-1.66, .26, 0), (.32, 2.26, 1)):                       # two stoves
    y = IY1-.74; bx("silver", a, b, y, IY1+.02, 0, .97, "bk"); front(a+.18, b-.18, y-.006, ((.16, .62),), "black"); front(a+.10, b-.10, y-.004, ((.74, .88),), "dark"); bx("white", a+.2, b-.2, y-.03, y+.01, .65, .69, "k"); [front(a+.24+i*.36, a+.31+i*.36, y-.009, ((.78, .84),), "silver") for i in range(4)]
    bx("black", a+.06, b-.06, y+.08, IY1-.10, .95, 1.0)
    if k: R.skin([q4("grey", [(a+.12+i*.3, y+.1, G0+1.006), (a+.22+i*.3, y+.1, G0+1.006), (a+.22+i*.3, IY1-.12, G0+1.006), (a+.12+i*.3, IY1-.12, G0+1.006)]) for i in range(6)])
    else: lathe(R, "silver", [(.22, G0+.99), (.22, G0+1.24)], (a+.55, IY1-.4), 8, "dark"); bx("silver", a+1.1, a+1.65, y+.14, IY1-.18, .99, 1.12)
    bx("silver", a, b, IY1-.10, IY1+.02, .95, 1.18, "bk")
front(-1.70, 2.30, IY1-.012, ((1.15, 2.40),), "silver")                 # steel wall and hood
R.prism("silver", [(IY1+.02, G0+2.30), (IY1-.98, G0+2.30), (IY1-.98, G0+2.48), (IY1-.45, G0+3.05), (IY1+.02, G0+3.05)], -1.80, 2.36, "x"); bx("dark", -1.72, 2.28, IY1-.92, IY1-.05, 2.285, 2.31, "t"); bx("grey", -1.81, 2.37, IY1-.99, IY1-.96, 2.42, 2.47, "bt")
for x in (-.9, 1.4): bx("grey", x-.28, x+.28, IY1-.42, IY1+.02, 3.03, CE-G0+.03, "kbt"); L.block(None, (x-.4, IY1-.62, G0+2.255), (x+.4, IY1-.5, G0+2.30), "t")
def shelf(x0, x1, z, k):
    """board on the wall with pots, plates and tins"""
    bx("wood", x0, x1, IY1-.34, IY1+.04, z-.05, z, "k"); m = int((x1-x0)/.36)
    for i in range(m):
        x = x0+(x1-x0)*(i+.5)/m; c = ("silver", "white", "red", "cognac", "white", "grey", "green")[(i*3+k) % 7]; h = (.24, .15, .28, .20)[(i+k) % 4]
        if (i+k) % 3: lathe(R, c, [(.10, G0+z-.01), (.13, G0+z+h)], (x, IY1-.17), 6)
        else: bx(c, x-.12, x+.12, IY1-.28, IY1-.06, z-.01, z+h)
for z, k in ((1.62, 0), (2.18, 3)): shelf(-4.45, -2.10, z, k); shelf(2.65, 4.75, z, k+1); 
shelf(7.20, 9.10, 1.95, 2)
def machine(x, c="silver", w=.42, h=.38): bx(c, x-w/2, x+w/2, IY1-.55, IY1-.15, .95, .96+h); front(x-w/2+.05, x+w/2-.05, IY1-.556, ((1.02, .96+h-.12),), "black"); front(x+w/2-.14, x+w/2-.08, IY1-.556, ((.96+h-.09, .96+h-.04),), "red")
for x, c, w, h in ((-4.2, "silver", .5, .34), (-3.3, "red", .40, .50), (-2.3, "silver", .62, .36), (2.75, "black", .5, .40), (3.5, "silver", .36, .52), (4.3, "silver", .56, .34), (7.6, "silver", .5, .40), (8.5, "black", .40, .52)): machine(x, c, w, h)
F0 = -6.25; bx("silver", F0, F0+1.15, IY1-.80, IY1+.02, 0, 2.20, "bk"); y = IY1-.806; front(F0+.02, F0+1.13, y, ((1.50, 1.53),), "dark"); front(F0+.95, F0+1.0, y-.002, ((.85, 1.38), (1.62, 2.0)), "black")      # fridge
bx("wood", IX0-.02, IX0+.62, 1.10, 2.60, 0, .92, "bl"); bx("silver", IX0+.10, IX0+.45, 1.3, 1.75, .91, 1.32); bx("red", IX0+.12, IX0+.40, 1.95, 2.3, .91, 1.18)      # side board
bx("wood", 5.10, 6.50, IY1-.05, IY1+.04, 0, 2.62, "bk"); bx("cognac", 5.22, 6.38, IY1-.08, IY1, 0, 2.50, "bk"); front(5.52, 6.08, IY1-.086, ((1.55, 2.15),), "cream"); front(6.20, 6.30, IY1-.087, ((1.08, 1.14),), "gold")      # door to the store
bx("wood", IX0-.03, IX0+.04, .72, 1.02+.6, 1.75, 2.45, "l"); R.picture("art1", [(IX0+.046, y, G0+z) for y, z in ((.78, 1.81), (1.56, 1.81), (1.56, 2.39), (.78, 2.39))])
for x in (-3.4, 1.2, 5.8): L.block(None, (x-1.1, 1.75, CE-.05), (x+1.1, 1.93, CE+.02), "t")      # tubes on the ceiling
# double door: in Rooms, so it looks closed and players walk through
DY = YF+.05; M = (D0+D1)/2
for a, b, s in ((D0+.07, M-.01, 1), (M+.01, D1-.07, -1)):
    for x in (a+.05, b-.05): R.block("dark", (x-.05, DY, FL-.01), (x+.05, DY+.06, 2.92), "bt")
    R.block("dark", (a, DY, FL-.01), (b, DY+.06, FL+.22), "lrb"); R.block("dark", (a, DY, 2.80), (b, DY+.06, 2.92), "lrt"); x = b-.05 if s > 0 else a+.05
    R.block("silver", (x-.025, DY-.09, 1.25), (x+.025, DY-.04, 2.05), ""); [R.block("silver", (x-.02, DY-.06, z), (x+.02, DY+.01, z+.04), "fk") for z in (1.35, 1.90)]
finish(B, R, L); print("BUILT parts", [sum(len(f)-2 for f in p.f) for p in (B, R, L)])
for p in (B,):                                                          # the way in stays free for players
    for f in p.f: q = [p.v[i] for i in f]; assert max(v.x for v in q) <= D0+.09 or min(v.x for v in q) >= D1-.09 or max(v.z for v in q) <= FL+.001 or min(v.z for v in q) >= 2.89 or min(v.y for v in q) > YF+.5, "something stands in the door: %s" % q
