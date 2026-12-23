# Cart_Sushi after pictures 1-6 in "FOOD CARTS/": pale posts, two-step tiled roof, wave curtain, reed blinds, counter full of sushi, three benches. ../_Carts/cart.py
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Carts"))
from cart import *
B, T = on("Base"), on("Top"); C = .92
bx(B, -1, 1, -.46, .46, .16, C-.05, "planks"); bx(B, -1.02, 1.02, -.48, .48, .12, .17, "dark"); [bx(B, x-.05, x+.05, y-.05, y+.05, 0, .13, "dark", "t") for x in (.9,) for y in (-.38, .38)]
[wheel(B, (-.72, y, .2), .2, .1, 6, .06, n=14, sp=.03) for y in ()]; [cyl(B, (-.62, y, .21), (-.62, y+.1*q, .21), .21, "rubber", 14) or cyl(B, (-.62, y, .21), (-.62, y+.106*q, .21), .11, "metal", 10) for y, q in ((-.46, -1), (.46, 1))]
bx(B, -1.24, 1.24, -.72, .62, C-.05, C-.02, "dark"); bx(B, -1.24, 1.24, -.72, .62, C-.02, C, "light", "b"); [bm_(B, (x, -.47, .6), (x, -.68, C-.04), .05, s="dark", caps="") for x in (-.85, .85)]
B.add([(-.42, -.468, .3), (.42, -.468, .3), (.42, -.468, .76), (-.42, -.468, .76)], [pic("sushi", a, b) for a, b in Q4], -Y)
P_ = [(x, y) for x in (-.93, .93) for y in (-.4, .4)]
for x, y in P_: cyl(T, (x, y, C-.01), (x, y, 2.2), .06, "light", 10, caps="")
for y in (-.4, .4): bm_(T, (-1, y, 2.13), (1, y, 2.13), .06, .08, "light")
for x in (-.93, .93): bm_(T, (x, -.5, 2.05), (x, .5, 2.05), .05, .06, "brown"); two(T, [(x*1.06, .33, 1.72), (x*1.06, -.33, 1.72), (x*1.06, -.33, 2.05), (x*1.06, .33, 2.05)], [S("reed", a*.66, b) for a, b in Q4], X, .02); bm_(T, (x*1.0, 0, 2.05), (x*1.09, 0, 2.05), .05, .05, "brown")
# lower roof skirt, pale ceiling, upper gable
z0, z1 = 2.18, 2.34; o, i = [(-1.5, -1.0), (1.5, -1.0), (1.5, 1.0), (-1.5, 1.0)], [(-1.2, -.7), (1.2, -.7), (1.2, .7), (-1.2, .7)]; T.add([(*p, z0) for p in o], [S("light", p[0], .5+p[1]/2) for p in o], -Z)
for k in range(4):
    a, b, c, d = o[k], o[(k+1) % 4], i[(k+1) % 4], i[k]; n = Vector(((a[0]+b[0])/2/1.5, (a[1]+b[1])/2, 0)); L = (Vector(b)-Vector(a)).length
    T.add([(*a, z0+.05), (*b, z0+.05), (*c, z1), (*d, z1)], [S("tiles", 0, 0), S("tiles", L, 0), S("tiles", L-.3, 1), S("tiles", .3, 1)], n+Z*2); T.add([(*a, z0), (*b, z0), (*b, z0+.05), (*a, z0+.05)], [S("brown", u*L, v) for u, v in Q4], n)
bx(T, -1.2, 1.2, -.7, .7, z1-.005, z1+.05, "light", "bt"); gable(T, -1.32, 1.32, -.84, .84, z1+.04, z1+.33, "tiles", ends="light"); bm_(T, (-1.33, 0, z1+.375), (1.33, 0, z1+.375), .09, .04, "tiles")
cloth(T, -.86, .86, -.47, 1.80, 2.13, "noren_wave", k=6); cyl(T, (-.95, -.47, 2.13), (.95, -.47, 2.13), .014, "bamboo", 6)
# glass-free display case at the back, tray, sushi
z = board(T, -.72, .72, -.2, .42, C-.005, "brown", .09); z = board(T, -.68, .68, -.16, .38, z-.005, "light", .015)
for y, h in ((-.12, .1), (.3, .17)): [bm_(T, (x, y, z-.01), (x, y, z+h), .018, s="brown") for x in (-.6, 0, .6)]; bm_(T, (-.61, y, z+h), (.61, y, z+h), .02, s="brown")
two(T, [(-.61, .1, z+.16), (.61, .1, z+.16), (.61, .31, z+.175), (-.61, .31, z+.175)], [S("light", a, b) for a, b in Q4], Z)
for j, y in enumerate((-.04, .1, .22)):
    for k in range(9): nigiri(T, -.52+k*.13, y, z, ("salmon", "tuna", "yellow", "salmon", "nori", "tuna")[(k//2+j) % 6])
gunkan(T, .8, .02, C, "red", .06, .06); bottle(T, .82, .22, C, .3, .042, "choc")
for x, y, c, h in ((-1.1, .1, "amber", .4), (-1.1, .28, "amber", .4), (1.1, -.2, "amber", .4), (1.12, .3, "orange", .38), (.86, -.62, "bottle", .3)): bottle(T, x, y, C, h, h*.13, c, "navy" if c == "amber" else c)
for x, y, s in ((-1.05, -.55, "white"), (-.92, -.62, "white"), (-.26, -.58, "nori"), (.42, -.58, "white"), (-1.1, -.2, "white"), (.98, -.4, "nori")): cup(T, x, y, C, .11, .045, s)
gunkan(T, -.62, -.57, C, "yellow", .09, .07); gunkan(T, 1.08, -.55, C, "salmon", .07, .05); bowl(T, -.42, -.6, C, .05, .035, "darkred", "tea", .005)
for x, y, c in ((.02, -.58, "orange"), (.62, -.6, "salmon"), (-1.12, -.38, "salmon"), (1.1, .05, "tuna")): q = board(T, x-.09, x+.09, y-.06, y+.06, C-.004, "darkred" if x == .02 else "brown", .03); [nigiri(T, x+d, y, q, c) for d in (-.05, 0, .05)]
for x in (.22, -.8): [bm_(T, (x+d, -.66, C+.004), (x+d, -.48, C+.004), .008, s="brown") for d in (0, .02)]
tie(C, (-1.013, -.55), (-1.1, -.237), (-1.07, .1)); tie(C, (-1.013, -.55), (-.957, -.62), (-.8, -.6), (-.78, -.6), (-.7, -.57), (-.297, -.58), (-.26, -.543), (.02, -.58), (.22, -.6), (.24, -.6), (.383, -.58), (.62, -.6))
for q in (-1, 1): lantern(q*1.25, -.82, 1.62, 2.19, .46, .155, (0, -.82, 2.195))
L = on("Light"); [cyl(L, (x, .0, 2.1), (x, .0, 2.19), .09, "white", 10) for x in (-.55, .55)]; L.wire((-.55, 0, 2.185), (.55, 0, 2.185))
stool(1, 0, -1.05, 1.05, .28, .6); stool(2, -1.5, -.05, .28, .8, .6); stool(3, 1.5, -.05, .28, .8, .6)
done()
