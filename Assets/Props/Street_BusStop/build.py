# Bus stop after Maaz's sheet: curved see-through roof on brown posts, lit poster with cherry blossoms, bench, green rail, light under the roof. Open side to -Y (the street).
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Street"))
from street import *
sheet(); g = load("street_glass.png"); g[:200, 260:] = (.90, .91, .91, .55); g[:200, 260:, 3] += .08*np.random.RandomState(2).rand(200, 252); maps("Street_BusStop_Glass.png", g, None, {"rough": .35})
B, G, L, PT = Faces(), Faces(), Faces(), Faces(); HX, HY, E = 1.96, .80, 2.06       # half roof, its lower edge
FROST = lambda a, b: (.60+.30*a, .05+.28*b); K, RISE = 8, .44
AR = [(HY-.04)*-cos(k*pi/K) for k in range(K+1)]; ZR = [E+.12+RISE*sin(k*pi/K)**.8 for k in range(K+1)]
# roof: frame, seven bows, frosted panes
for y in (-HY, HY): slab(B, (0, y*.97, E+.06), (2*HX, .06, .13), "brown")
for x in (-HX+.03, HX-.03): slab(B, (x, 0, E+.06), (.06, 2*HY-.08, .13), "brown")
for i in range(7):
    x = (HX-.03)*(i/3-1)
    for a in range(K): B.beam((x, AR[a], ZR[a]), (x, AR[a+1], ZR[a+1]), (.045, .05), strip="brown", caps="", up=X)
    if 0 < i < 6: B.beam((x, -HY+.03, E+.05), (x, HY-.03, E+.05), (.045, .05), strip="brown", caps="")
for a in range(K): G.add([(-HX+.03, AR[a], ZR[a]), (HX-.03, AR[a], ZR[a]), (HX-.03, AR[a+1], ZR[a+1]), (-HX+.03, AR[a+1], ZR[a+1])], [FROST(i, (a+j)/K) for i, j in Q4], Vector((0, (AR[a]+AR[a+1])/2, .4)))
for s in (-1, 1):                                                      # lit roof ends with the bus, the stop's name under them
    x = s*(HX-.03); u = Y*s; end = [(x-s*.01, y, z) for y, z in zip(AR, ZR)]; L.add(end, [(0, 0)]*len(end), X*s); L.add([(p[0]-s*.02, p[1], p[2]) for p in end], [(0, 0)]*len(end), -X*s)
    q = .19; c = Vector((x+s*.012, 0, E+.335)); G.add([c+u*(a*q)+Z*(b*q) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [((384+a*66)/512, 1-(100-b*66)/512) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], X*s)
    face(B, (s*(HX+.003), 0, E+.06), u, Z, .78, .118, X*s, "place")
# posts at the back, light strips under the roof
for x in (-1.62, 1.62): slab(B, (x, .52, E/2+.02), (.13, .13, E), "brown", skip="zZ"); slab(B, (x, .52, .03), (.24, .24, .06), "brown", skip="z"); slab(B, (x, .10, E+.02), (.09, 1.5, .08), "brown")
for x in (-.66, .66): slab(L, (x, .10, E-.005), (1.18, .07, .05), "white"); 
slab(B, (0, .10, E+.045), (3.3, .12, .055), "brown")
# lit poster across the left end
px = -1.80; slab(B, (px, -.05, 1.12), (.15, .92, 1.62), "dark"); slab(B, (px, -.05, .16), (.13, .60, .32), "dark", skip="zZ")
for s in (-1, 1):
    x = px+s*.078; L.add([(x, -.05+a*.39, 1.12+b*.74) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 0)]*4, X*s)
    for a, b, q, t in ((0, 0, .27, .1), (.25, .52, .08, .5), (-.24, -.50, .09, .2), (.22, -.52, .06, .9), (-.22, .50, .055, .3)):      # glowing blossoms: they would be black at night as a picture
        c = Vector((x+s*.006, -.05+s*a, 1.12+b)); PT.wire(c, (px, c.y, c.z), (px, -.05, 1.12))
        for k in range(5): e = t+k*2*pi/5; u, v = Y*s*sin(e)+Z*cos(e), Y*s*cos(e)-Z*sin(e); PT.add([c+u*(q*i)+v*(q*j) for i, j in ((0, 0), (.38, -.24), (.72, -.31), (.97, -.15), (.86, 0), (.97, .15), (.72, .31), (.38, .24))], [(0, 0)]*8, X*s)
# rail behind the bench
rz = [(-1.40, 0), (-1.40, .62), (-1.32, .72), (1.40, .72), (1.48, .62), (1.48, 0)]
for a, b in zip(rz, rz[1:]): B.beam((a[0], .66, a[1]), (b[0], .66, b[1]), (.055, .055), strip="green", caps="")
B.beam((-1.40, .66, .36), (1.48, .66, .36), (.04, .04), strip="green", caps=""); B.beam((.04, .66, 0), (.04, .66, .72), (.05, .05), strip="green", caps="")
bench(B, (.62, .28, 0), 1.40, "alu")
# joins of the glowing pieces: inside the poster, the post and the beams
L.wire((px-.078, -.44, .38), (px+.078, -.44, .38)); L.wire((px-.078, -.44, .38), (px, .10, 1.9), (px, .10, E+.06), (-1.25, .10, E+.045), (-.07, .10, E-.03), (.07, .10, E-.03), (1.25, .10, E+.045), (HX-.03, .10, E+.06), (HX-.04, AR[0], ZR[0])); L.wire((px, .10, E+.06), (-HX+.03, .10, E+.06), (-HX+.04, AR[0], ZR[0]))
for s in (-1, 1): L.wire((s*(HX-.04), AR[0], ZR[0]), (s*(HX-.06), AR[0], ZR[0]))
for s in (-1, 1): G.wire((s*(HX-.018), -s*.19, E+.145), (s*(HX-.03), AR[0], ZR[0]))
weld("Body", B); weld("Glass", G); weld("Light", L); weld("Petals", PT)
