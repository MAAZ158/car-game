# Shinbaya no. 9, the department store, after the owner's picture and brief (References/): stone block with four tall lit pictures over a shop front. Metres, front -Y.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_ShinTowers"))
from walls import *
HX, HY, TOP, RF = 18.20, 11.76, 33.60, 33.00                           # half width, half depth, height, roof floor
Hub.LEVELS, Hub.ROOF = (3, 7, 12, 18, 25, 31), RF
front, right, back, left = (Wall(m, n) for m, n in (((0, -HY, 0), -Y), ((HX, 0, 0), X), ((0, HY, 0), Y), ((-HX, 0, 0), -X)))
PW, P0, P1, PX = 5.6, 8.7, 25.6, (-12.6, -4.2, 4.2, 12.6)              # the four pictures: width, bottom, top, middles

def pictures():
    """one sheet, a quarter each from left to right: violet and pink circles, pink flowers, blue waves, orange circles; drawn at double size, then halved"""
    h, w = 1536, 512; x, y = np.meshgrid((np.arange(w)+.5)/w*PW, (np.arange(h)+.5)/h*(P1-P0)); r = np.random.RandomState(5)
    def circles(bg, L):
        c = np.ones((h, w, 3))*np.array(bg)
        for a, b, q, col in L: c[np.hypot(x-a, y-b) < q] = col
        return c
    A_ = circles((.47, .42, .90), ((5.4, 14.6, 3.5, (.70, .22, .68)), (1.0, 13.2, 2.5, (.93, .47, .80)), (4.9, 9.2, 3.5, (.17, .15, .55)), (.6, 7.6, 2.3, (.33, .25, .75)), (1.2, 3.6, 2.7, (.96, .50, .82)), (5.2, .8, 2.7, (.24, .20, .66)), (3.3, 16.4, 1.1, (.98, .72, .88))))
    D_ = circles((.99, .66, .28), ((.6, 15.4, 3.1, (.98, .45, .16)), (5.0, 13.2, 2.4, (1, .80, .46)), (1.5, 9.6, 2.7, (1, .74, .36)), (5.4, 7.6, 3.3, (.90, .30, .14)), (.7, 4.9, 2.8, (.80, .20, .14)), (4.4, 2.2, 2.6, (.99, .55, .20)), (1.3, .4, 1.9, (1, .82, .50))))
    F_ = np.ones((h, w, 3))*np.array((.93, .50, .66)); F_[np.sin(1.1*x+.7*y+1.5*np.sin(.5*y)) > .25] = (.90, .42, .60)
    for a, b, k, t in ((.4, 1.05, .8, .13), (5.3, -.7, .9, .10), (2.2, .35, 1.3, .08)): F_[np.abs(x-(a+b*.24*y+.35*np.sin(k*y))) < t] = (.36, .16, .24)      # twigs
    spots = [(1.4, 15.4, 1.5), (4.5, 14.0, 1.35), (2.3, 11.9, 1.15), (4.7, 10.4, 1.5), (1.1, 9.2, 1.3), (3.4, 7.5, 1.2), (5.2, 6.0, 1.1), (1.5, 5.2, 1.5), (4.1, 3.4, 1.4), (1.0, 1.7, 1.15), (3.3, .7, 1.1)]
    for i, (a, b, q) in enumerate(spots):
        d, t = np.hypot(x-a, y-b), np.arctan2(y-b, x-a)+i*.9; e = np.abs(np.cos(2.5*t)); lim = q*(.42+.58*e**.55-.13*(e > .985))
        F_[d < lim] = ((1, .80, .87), (1, .88, .92))[i % 2]; F_[(d < lim*.52) & (e > .55)] = (.97, .62, .75); F_[d < q*.13] = (.98, .82, .40)
    u, v = x+.9*np.sin(.55*y+.6)+.35*np.sin(1.3*y), y+1.1*np.sin(.9*x+.35*y)+.5*np.sin(1.7*x-.6*y); s = np.sin(.95*u+.62*v+1.2*np.sin(.42*v)); K = np.array(((.05, .16, .46), (.08, .29, .68), (.16, .46, .86), (.40, .70, .95), (.80, .92, .99)))
    W_ = K[np.digitize(s, (-.62, -.05, .45, .86))]
    for a, b, q in ((3.5, 13.2, 2.3), (2.0, 5.2, 2.0)):               # two curling crests
        d, t = np.hypot(x-a, y-b), np.arctan2(y-b, x-a); m = d < q; W_[m] = K[np.digitize(np.sin(5.2*d/q*1.6-t), (-.6, 0, .5, .8))][m]
    c = np.concatenate((A_, F_, W_, D_), 1); texs("Shin_Store_Pictures.png", c.reshape(768, 2, 1024, 2, 3).mean((1, 3)))
sheet(); pictures(); rnd = random.Random(23); B, L, SH, A, C, SC, PL = Faces(), Hub(), Hub(), Hub(), Hub(), Hub(), Hub()

# ---- stone walls: four rows of the pattern; the front starts above the set-back shop floor
for w, h in ((right, HY), (back, HX), (left, HY)):
    for i in range(4): quad(B, w, -h, h, i*8.4, (i+1)*8.4, 0, "stone")
quad(B, front, -HX, HX, 5.0, 8.4, 0, "stone", (0, 5/8.4, 1, 1))
for i in range(1, 4): quad(B, front, -HX, HX, i*8.4, (i+1)*8.4, 0, "stone")
# roof: floor, low wall, neon line round the edge, railing
B.add([(-HX+.4, -HY+.4, RF), (HX-.4, -HY+.4, RF), (HX-.4, HY-.4, RF), (-HX+.4, HY-.4, RF)], [cell("roof", *a) for a in Q4], Z)
for w, h, o in ((front, HX, HY), (right, HY, HX), (back, HX, HY), (left, HY, HX)):
    q = [w(-h+.4, RF, -.4), w(h-.4, RF, -.4), w(h-.4, TOP, -.4), w(-h+.4, TOP, -.4)]; B.add(q, [cell("stone", a, b*.07) for a, b in Q4], -w.n)
    B.add([q[3], q[2], w(h, TOP), w(-h, TOP)], [cell("stone", a, b*.05) for a, b in Q4], Z)
    e = .12 if h == HX else 0; tube(A, w, -h-e, h+e, 33.16, 33.44, 0, .12)
    n = 8 if h == HX else 5; i0 = 0 if h == HX else 1
    for i in range(i0, n+1-i0): p = w(-h+.2+i*(2*h-.4)/n, TOP-.02, -.2); B.beam(p, p+Z*1.0, (.08, .08), strip="dark", caps="")
    for z in (.55, .98): B.beam(w(-h+.16, TOP+z, -.2), w(h-.16, TOP+z, -.2), (.07, .07), strip="dark", caps="")
unit(B, -3.4, 3.4, 1.6, 6.6, RF, 3.4); box(B, Wall((0, 1.6, 0), -Y), -.7, .7, RF, RF+2.3, -.02, .05, "dark", "b", front="door")
unit(B, 6.4, 10.0, .6, 4.2, RF, 2.1, "fan"); unit(B, 11.2, 14.0, 1.0, 3.8, RF, 1.7, "fan")
def bush(x, y, r, h):
    o, t = PL.n, rnd.uniform(0, 1); P_ = lambda j, q, z: Vector((x+r*q*cos(2*pi*(j+t)/7), y+r*q*.8*sin(2*pi*(j+t)/7), RF+z)); R_ = [[P_(j, q*rnd.uniform(.78, 1.12), z*h*rnd.uniform(.85, 1.15)) for j in range(7)] for q, z in ((.85, .12), (1, .45), (.62, .85))]; tp = Vector((x, y, RF+h))
    for a, b in zip(R_, R_[1:]):
        for j in range(7): m = (j+1) % 7; PL.add([a[j], a[m], b[m], b[j]], Q4, (a[j]+a[m])/2-Vector((x, y, RF+.2*h)))
    for j in range(7): PL.add([R_[-1][j], R_[-1][(j+1) % 7], tp], [(0, 0)]*3, Z)
    p = R_[0][0]; PL.hub(p, p+Z*.006)
def planter(x0, x1, y0, y1): unit(B, x0, x1, y0, y1, RF, .45, "dark")
planter(-17.2, -6.2, -10.8, -8.6); planter(8.0, 17.2, -10.8, -8.6); planter(-17.2, -15.2, -7.6, 6.0)
for x, y, r, h in ((-15.7, -9.7, 1.25, 1.5), (-13.3, -9.6, 1.15, 1.25), (-10.8, -9.7, 1.3, 1.55), (-8.0, -9.7, 1.3, 1.3), (9.5, -9.7, 1.25, 1.35), (12.2, -9.7, 1.3, 1.6), (15.3, -9.7, 1.4, 1.4), (-16.2, -5.6, 1.1, 1.4), (-16.2, -2.0, 1.15, 1.6), (-16.2, 2.6, 1.1, 1.35)): bush(x, y, r, h)

# ---- front: four pictures in thin dark frames, stone piers between them, one band of windows
w = front
for k, x in enumerate(PX):
    a, b, m = x-PW/2, x+PW/2, .22; box(B, w, a-m, b+m, P0-m, P1+m, 0, .14)
    for q in ((a-m, b+m, P0-m, P0), (a-m, b+m, P1, P1+m), (a-m, a, P0, P1), (b, b+m, P0, P1)): box(B, w, *q, .14, .28)
    q = [w(a, P0, .17), w(b, P0, .17), w(b, P1, .17), w(a, P1, .17)]; SC.add(q, [((k+i*.996+.002)/4, j) for i, j in Q4], w.n); SC.hub(q[0], q[0]+Z*.006)
for x in (-17.3, -8.4, 0, 8.4, 17.3): box(B, w, x-.85, x+.85, 7.38, 27.3, 0, .12, "stone", "b")
box(B, w, -HX, HX, 26.9, 27.35, 0, .16, "stone", "lr"); box(B, w, -16.6, 16.6, 27.8, 31.2, 0, .14); on = set(rnd.sample(range(14), 8)); p = 32.8/14
for i in range(14):
    a, b = -16.4+i*p+.07, -16.4+(i+1)*p-.07
    if i in on: glow(L, w, a, b, 28.0, 31.0, .18)
    else: quad(B, w, a, b, 28.0, 31.0, .148, "glass", ((i % 12)/12+.004, .06, (i % 12+1)/12-.004, .19))
# ---- shop floor: set back 0.35 m between stone pillars, flat roof with the second neon line above 5 m
IN = -.35; quad(B, w, -HX, HX, 0, 5.0, IN, "stone", (0, 0, 1, .6)); B.add([w(-HX, 5, 0), w(HX, 5, 0), w(HX, 5, IN), w(-HX, 5, IN)], [cell("stone", a, b*.05) for a, b in Q4], -Z)
for a, b, s in ((-HX, -16.4, "l"), (-8.0, -6.4, ""), (6.4, 8.0, ""), (16.4, HX, "r")): box(B, w, a, b, 0, 5.0, IN, 0, "stone", "bt")
box(B, w, -HX-.12, HX+.12, 5.8, 7.4, -.02, 1.12, "dark"); tube(C, w, -HX-.12, HX+.12, 6.06, 6.26, 1.12, 1.20)
for s in (-1, 1):                                                      # display windows: lit wall, shelves, boxes and bags in front of it
    a, b = sorted((s*8.0, s*16.4)); box(B, w, a, b, 0, .55, IN, -.04, "stone", "lrb"); glow(SH, w, a+.12, b-.12, .62, 4.72, IN+.05)
    box(B, w, a, b, 4.70, 5.0, IN, -.10, "dark", "lrt")
    for i in range(4): u = a+.06+(b-a-.12)*i/3; box(B, w, u-.06, u+.06, .55, 4.72, IN, -.06, "dark", "bt")
    for z in (1.95, 3.25): box(B, w, a, b, z, z+.07, IN, -.12, "metal", "lr")
    for z, n in ((.55, 5), (2.02, 5), (3.32, 4)):
        for i in range(n):
            u = a+.9+(b-a-1.8)*(i+.5+rnd.uniform(-.22, .22))/n; q, h = rnd.uniform(.20, .42), rnd.uniform(.45, .95); box(B, w, u-q, u+q, z, z+h, IN+.04, -.14, rnd.choice(("stone", "metal", "metal", "inside")), "b")
glow(SH, w, -6.28, 6.28, .10, 4.72, IN+.05); box(B, w, -6.4, 6.4, 4.70, 5.0, IN, -.10, "dark", "lrt")
for i in range(7): u = -6.34+i*12.68/6; box(B, w, u-.08, u+.08, 0.02, 4.72, IN, -.08, "dark", "bt")      # four doors in the middle, one fixed pane on each side
box(B, w, -6.3, 6.3, 3.30, 3.46, IN, -.10, "dark", "lr"); box(B, w, -6.3, 6.3, .02, .16, IN, -.10, "dark", "lrb")
for u in (-2.11, 2.11):
    for s in (-1, 1): box(B, w, u+s*.24-.05, u+s*.24+.05, 1.1, 2.1, IN, -.05, "metal")

# ---- sides: one tall narrow glass strip, some panes lit
for w, s in ((right, -1), (left, 1)):
    u = s*.9; box(B, w, u-1.1, u+1.1, .25, 32.6, 0, .05, "dark", "b"); on = set(rnd.sample(range(9), 4))
    for f in range(9):
        z = .55+f*3.55
        if f in on: glow(L, w, u-.95, u+.95, z+.75, z+3.2, .09)
        else: quad(B, w, u-.95, u+.95, z+.75, z+3.2, .058, "glass", (f/12+.004, .30, (f+1)/12-.004, .39))
        box(B, w, u-.04, u+.04, z+.70, z+3.25, .05, .12, "metal", "bt")
# ---- back: seven small windows, delivery shutter, three pipes
w = back
for i, (u, z) in enumerate(((-12.2, 24.4), (-12.2, 15.2), (0, 28.3), (0, 23.7), (0, 19.8), (0, 15.0), (0, 9.9))):
    box(B, w, u-1.0, u+1.0, z, z+2.3, 0, .10)
    if i in (2, 3, 5): glow(L, w, u-.8, u+.8, z+.2, z+2.1, .14)
    else: quad(B, w, u-.8, u+.8, z+.2, z+2.1, .108, "glass", (i/12+.004, .30, (i+1)/12-.004, .39))
box(B, w, -5.2, 5.2, .02, 5.6, 0, .12, "dark", "b"); quad(B, w, -4.8, 4.8, .1, 5.1, .128, "shutter")
for u in (-15.0, 5.9, 14.8):
    box(B, w, u-.13, u+.13, .1, 32.9, 0, .26, "metal", "")
    for z in (6, 14, 22, 30): box(B, w, u-.22, u+.22, z, z+.18, 0, .32, "metal")

for F in (L, SH, A, C, SC, PL): F.chain()
check(B, L, SH, A, C, SC, PL, hx=HX, hy=HY, h=TOP)
finish_(Body=B, Windows=L, Shops=SH, Neon_A=A, Neon_B=C, Screen=SC, Plants=PL)
bpy.data.objects["Plants"].data.polygons.foreach_set("use_smooth", [False]*len(bpy.data.objects["Plants"].data.polygons))      # leafy, not a shiny ball
