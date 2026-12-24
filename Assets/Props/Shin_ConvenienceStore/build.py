# Shinbaya convenience store after the owner's picture: one storey of grey panels, warm glass front, two lit bands, blank sign. Metres, front -Y. Built like Shin_DepartmentStore.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_ShinTowers"))
from walls import *
HX, HY, TOP, RF, F0 = 7.70, 5.40, 5.00, 4.55, 4.00                     # half width, half depth, parapet top, roof floor, bottom of the fascia
Hub.LEVELS, Hub.ROOF = (4.15, 4.3), RF                                 # join points above the shop ceiling, out of sight
front, right, back, left = (Wall(m, n) for m, n in (((0, -HY, 0), -Y), ((HX, 0, 0), X), ((0, HY, 0), Y), ((-HX, 0, 0), -X)))
GW, SW = 13.4, 2.8                                                     # glass front width, side glass width

def shelves():
    """warm shop inside, seen through the glass: coolers, shelf rows of goods, counter, plants; front 13.4 m then side 2.8 m, 3.95 m high"""
    h, w = 256, 1024; L = GW+SW; x, y = np.meshgrid((np.arange(w)+.5)/w*L, (np.arange(h)+.5)/h*3.95); r = np.random.RandomState(8)
    c = np.ones((h, w, 3))*np.array((.98, .91, .78)); c[y < .25] = (.86, .80, .70); c[y > 3.55] = (.96, .92, .84)
    for x0 in np.arange(.6, L, 2.0): c[(y > 3.72) & (y < 3.82) & (np.abs(x-x0) < .5)] = (1, 1, .96)        # ceiling lights
    P = np.array(((.85, .2, .15), (.95, .65, .1), (.2, .5, .85), (.25, .7, .3), (.95, .9, .8), (.8, .3, .6), (.9, .45, .15), (.3, .3, .35)))
    def rows(x0, x1, top=2.1):
        m = (x > x0) & (x < x1) & (y > .25) & (y < top); c[m] = (.45, .44, .43)
        for k in range(int((x1-x0)/.14)+1):
            for j in range(5):
                q = m & (x > x0+k*.14+.01) & (x < x0+(k+1)*.14-.01) & (y > .3+j*.36) & (y < .3+j*.36+r.uniform(.2, .3)); c[q] = P[r.randint(len(P))]
    m = (x > .3) & (x < 2.3) & (y > .2) & (y < 2.4); c[m] = (.86, .93, .97); c[m & (np.abs(((x-.3) % .5)-.25) > .22)] = (.3, .32, .35)   # coolers
    for a, b in ((2.6, 4.5), (4.8, 6.0), (7.5, 10.5), (13.5, 16.1)): rows(a, b)
    m = (x > 10.8) & (x < 12.8) & (y > .25) & (y < 1.05); c[m] = (.58, .55, .5); c[m & (y > .98)] = (.35, .33, .3)        # counter
    c[(x > 11.6) & (x < 12.1) & (y > 1.05) & (y < 1.4)] = (.15, .15, .17)                                             # till
    for a, b, q in ((.15, .7, .45), (13.05, .7, .45)):
        d = np.hypot(x-a, (y-b)*1.3); c[d < q] = (.18, .45, .2); c[(d < q) & (np.sin(x*40)*np.sin(y*30) > .3)] = (.25, .58, .28)
    texs("Shin_ConvenienceStore_Shelves.png", c)
sheet(); shelves(); B, L, A, C, SC, SG, GL = Faces(), Hub(), Hub(), Hub(), Hub(), Faces(), Hub()
col = np.ones((8, 8, 3))*np.array((.80, .90, .95)); maps("Shin_ConvenienceStore_Glass.png", np.dstack([col, np.full((8, 8), .16)]), None, {"rough": .05})   # faint clear glass

# ---- walls: right and left keep a glass end at the front on the right, back with a door
for w, h in ((back, HX), (left, HY)): quad(B, w, -h, h, 0, F0, 0, "stone")
quad(B, right, -HY+SW, HY, 0, F0, 0, "stone")
for w, h in ((front, HX), (right, HY), (back, HX), (left, HY)):        # dark fascia all round, two lit bands, roof inside the parapet
    box(B, w, -h-.06, h+.06, F0, TOP, 0, .06, "dark", "")
    tube(A, w, -h-.06, h+.06, 4.20, 4.36, .06, .11); tube(C, w, -h-.06, h+.06, 4.62, 4.74, .06, .11)
    B.add([w(-h, RF), w(h, RF), w(h, TOP), w(-h, TOP)], [cell("stone", a, b*.07) for a, b in Q4], -w.n)
B.add([(-HX, -HY, RF), (HX, -HY, RF), (HX, HY, RF), (-HX, HY, RF)], [cell("roof", *a) for a in Q4], Z)
def tie(a, b): a, b = Vector(a), Vector(b); B.add([a, a+Z*.006, b], [(0, 0)]*3, (b-a).cross(Z))    # hidden sliver on the surface: joins a loose piece
for x0, x1, y0, y1, h, t in ((-4.6, -3.0, 1.2, 2.6, .62, "fan"), (-2.4, -1.4, 1.6, 2.4, .45, "metal"), (2.6, 3.0, 1.4, 1.9, .3, "metal")):
    unit(B, x0, x1, y0, y1, RF, h, t); tie((x0, y0, RF), (-HX, -HY, RF))
# ---- front: stone ends, glass front set back 0.35 m, blank sign over the bands
w = front; IN = -.35; a0, a1 = -GW/2, GW/2
for a, b in ((-HX, a0), (a1, HX)): quad(B, w, a, b, 0, F0, 0, "stone")
q = [w(a0, 0, IN+.04), w(a1, 0, IN+.04), w(a1, 3.95, IN+.04), w(a0, 3.95, IN+.04)]; GL.add(q, Q4, w.n); GL.hub(q[0], q[0]+Z*.006)      # glass, the shop behind it
B.add([w(a0, 3.95, IN), w(a1, 3.95, IN), w(a1, 3.95, 0), w(a0, 3.95, 0)], [cell("dark", u, v*.1) for u, v in Q4], -Z)        # soffit
for u, n in ((a0, w.r), (a1, -w.r)): B.add([w(u, 0, IN), w(u, 0, 0), w(u, 3.95, 0), w(u, 3.95, IN)], [cell("stone", s*.05, t) for s, t in Q4], n)
for i in range(9):                                                     # frames: doors in the middle, tall panes each side
    u = a0+.06+i*(GW-.12)/8; box(B, w, u-.07, u+.07, 0, 3.95, IN, IN+.08, "dark", "bt")
for z0, z1 in ((0, .1), (3.30, 3.42), (3.82, 3.95)): box(B, w, a0, a1, z0, z1, IN, IN+.07, "dark", "lr")
for u in (-.10, .10): box(B, w, u-.04, u+.04, 1.0, 1.9, IN+.06, IN+.11, "metal")      # handles on the middle frame
box(B, w, -3.7, 3.7, 3.88, TOP, 0, .26, "dark", "")                     # sign box over the bands
SG.add([w(-3.6, 3.98, .265), w(3.6, 3.98, .265), w(3.6, 4.92, .265), w(-3.6, 4.92, .265)], Q4, w.n)
for u in (-7.2, 7.2): glow(L, w, u-.12, u+.12, 3.30, 3.45, .10)        # wall lamps
glow(L, w, a0+.1, a1-.1, 3.44, 3.80, -.34)                              # warm light along the top of the glass: the shop glows at night
# ---- right side: glass end by the front corner
w = right; IN = -.25
q = [w(-HY, 0, IN+.04), w(-HY+SW, 0, IN+.04), w(-HY+SW, 3.95, IN+.04), w(-HY, 3.95, IN+.04)]; GL.add(q, Q4, w.n); GL.hub(q[0], q[0]+Z*.006)
B.add([w(-HY, 3.95, IN), w(-HY+SW, 3.95, IN), w(-HY+SW, 3.95, 0), w(-HY, 3.95, 0)], [cell("dark", u, v*.1) for u, v in Q4], -Z)
B.add([w(-HY+SW, 0, 0), w(-HY+SW, 0, IN), w(-HY+SW, 3.95, IN), w(-HY+SW, 3.95, 0)], [cell("stone", s*.05, t) for s, t in Q4], -w.r)
for u in (-HY+.08, -HY+SW/2, -HY+SW-.08): box(B, w, u-.06, u+.06, 0, 3.95, IN, IN+.07, "dark", "bt")
glow(L, w, 1.4, 1.64, 3.30, 3.45, .10)
# ---- left side: vent and an outdoor unit; back: door and two lamps
tie(back(-.55, .02, 0), back(-HX, 0, 0)); tie(back(5.0, .02, 0), back(-HX, 0, 0))
w = left; box(B, w, -.6, .6, 2.4, 3.0, 0, .03, "vent")
w = back; box(B, w, -.55, .55, .02, 2.15, 0, .05, "dark", "b", front="door"); box(B, w, 5.0, 6.0, .02, .8, 0, .38, "metal", "b")      # outdoor unit, back limit 0.4
for u in (-4.5, 4.5): glow(L, w, u-.12, u+.12, 3.30, 3.45, .10)

# ---- inside the shop: floor, ceiling with lights, walls, back wall picture, shelf units with goods, wall shelf, counter
X0, X1, Y0, Y1, CZ = -7.44, 7.40, -5.04, 2.50, 3.94                     # room: left, right, front (glass line), back, ceiling
T = GW+SW                                                               # picture width in metres: u in the picture = metres / T
def goods(p, d, l, h, a=2.6, b=4.5):
    """a picture of goods on shelves on a flat face: p corner, d along, l long, h high, picture from a to b metres"""
    q = [p, p+d*l, p+d*l+Z*h, p+Z*h]; n = d.cross(Z); SC.add(q, [((a+(b-a)*u)/T, (.25+1.85*v)/3.95) for u, v in Q4], -n); SC.hub(q[0], q[0]+Z*.006)
B.add([(X0, Y0, .01), (X1, Y0, .01), (X1, Y1, .01), (X0, Y1, .01)], [cell("tile", u*3, v*2) for u, v in Q4], Z)
B.add([(X0, Y1, CZ), (X1, Y1, CZ), (X1, Y0, CZ), (X0, Y0, CZ)], [cell("wall", u, v) for u, v in Q4], -Z)
B.add([(X0, Y0, 0), (X0, Y1, 0), (X0, Y1, CZ), (X0, Y0, CZ)], [cell("wall", u, v) for u, v in Q4], X)
B.add([(X1, Y1, 0), (X1, -2.60, 0), (X1, -2.60, CZ), (X1, Y1, CZ)], [cell("wall", u, v) for u, v in Q4], -X)
for x0, x1 in ((X0, -GW/2), (GW/2, X1)): B.add([(x1, -5.03, 0), (x0, -5.03, 0), (x0, -5.03, CZ), (x1, -5.03, CZ)], [cell("wall", u*.1, v) for u, v in Q4], Y)   # backs of the front piers
q = [Vector(p) for p in ((X1, Y1, 0), (X0, Y1, 0), (X0, Y1, CZ), (X1, Y1, CZ))]; SC.add(q, [(GW/T*(1-u), v) for u, v in Q4], -Y); SC.hub(q[0], q[0]+Z*.006)   # back wall: coolers and shelves
for y in (-4.3, -1.8, .8):                                              # ceiling lights
    for x in (-4.6, 0, 4.6): q = [Vector(p) for p in ((x-1.4, y, CZ-.01), (x+1.4, y, CZ-.01), (x+1.4, y+.3, CZ-.01), (x-1.4, y+.3, CZ-.01))]; L.add(q, Q4, -Z); L.hub(q[0], q[0]+Z*.006)
def tie(a, b): a, b = Vector(a), Vector(b); B.add([a, a+Z*.006, b], [(0, 0)]*3, (b-a).cross(Z))
for k, (x, a, b) in enumerate(((-5.2, 2.6, 4.5), (-3.0, 7.5, 9.4), (2.4, 13.5, 15.4))):   # shelf units, goods on both long sides
    unit(B, x-.3, x+.3, -3.4, -.4, .01, 1.5, "metal"); tie((x-.3, -3.4, .01), (X0, Y0, .01))
    goods(Vector((x-.31, -3.38, .06)), Vector((0, 1, 0)), 2.96, 1.4, a, b); goods(Vector((x+.31, -.42, .06)), Vector((0, -1, 0)), 2.96, 1.4, a+.3, b+.3)
unit(B, X0, X0+.55, -4.6, 1.6, .01, 2.0, "metal"); tie((X0+.55, -4.6, .01), (X0, Y0, .01))                       # wall shelf on the left
goods(Vector((X0+.56, 1.58, .06)), Vector((0, -1, 0)), 6.16, 1.9, 7.5, 10.4)
unit(B, 4.6, 6.6, -3.5, -2.8, .01, 1.0, "dark"); tie((4.6, -3.5, .01), (X0, Y0, .01))                            # counter
unit(B, 5.4, 5.8, -3.3, -3.0, 1.01, .35, "dark"); tie((5.4, -3.3, 1.01), (4.6, -3.5, 1.01))                       # till

for F in (L, A, C, SC, GL): F.chain()
check(B, L, A, C, SC, SG, GL, hx=HX, hy=HY, h=TOP)
finish_(Body=B, Shelves=SC, Windows=L, Neon_A=A, Neon_B=C, Sign=SG, Glass=GL)
