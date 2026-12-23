# Cart_HotDog: red and yellow hot dog cart, designed here (no picture given): steel top with roller grill, umbrella, giant hot dog on a board. ../_Carts/cart.py
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Carts"))
from cart import *
B, T = on("Base"), on("Top"); C = .96
bx(B, -.95, .95, -.42, .42, .3, C-.05, "red"); bx(B, -.98, .98, -.45, .45, .26, .33, "metal"); bx(B, -.965, .965, -.435, .435, .80, .86, "yellow"); bx(B, -1.02, 1.02, -.5, .5, C-.05, C, "metal")
bx(B, -.88, .16, -.46, -.42, .39, .78, "yellow", "n"); B.add([(-.86, -.466, .405), (.14, -.466, .405), (.14, -.466, .765), (-.86, -.466, .765)], [pic("hotdog", a, b) for a, b in Q4], -Y)
bx(B, -.8, -.1, .42, .435, .38, .76, "darkred", "s"); bx(B, .1, .8, .42, .435, .38, .76, "darkred", "s"); [bx(B, x-.06, x+.06, .43, .46, .66, .69, "metal", "s") for x in (-.45, .45)]
for y in (-.485, .485): wheel(B, (.55, y, .34), .34, .06, 10, .05, "rubber", "yellow", .03, 18, .05, along=True)
cyl(B, (.55, -.5, .34), (.55, .5, .34), .024, "metal", 6, caps=""); [caster(B, -.75, y, .28, .09) for y in (-.3, .3)]
for y in (-.32, .32): cyl(B, (-1.0, y, .84), (-1.3, y, .96), .02, "metal", 7)
cyl(B, (-1.29, -.36, .955), (-1.29, .36, .955), .025, "black", 8); bx(B, .97, 1.32, -.3, .3, .78, .81, "metal"); [bm_(B, (.96, y, .6), (1.25, y, .78), .025, s="metal", caps="") for y in (-.25, .25)]
# umbrella
PX, PY = -.06, .2; cyl(T, (PX, PY, C-.01), (PX, PY, 2.72), .028, "white", 8); turn(T, PX, PY, C, [(.07, 0), (.045, .05)], "metal", 10); M = 10; r0, z0, z1 = 1.32, 2.12, 2.66
rim = [Vector((PX+r0*cos(2*pi*(j+.5)/M), PY+r0*sin(2*pi*(j+.5)/M)*.86, z0)) for j in range(M)]; mid = [Vector((PX+(p.x-PX)*.52, PY+(p.y-PY)*.52, 2.5)) for p in rim]; top = Vector((PX, PY, z1))
for j in range(M):
    a, b, c = rim[j], rim[(j+1) % M], ("red", "yellow")[j % 2]; ma, mb = mid[j], mid[(j+1) % M]; o = (a+b)/2-Vector((PX, PY, z0)); two(T, [a, b, mb, ma], [S(c, 0, 0)]*4, o+Z*1.6, .012); two(T, [ma, mb, top], [S(c, 0, 0)]*3, o*.4+Z, .012)
    e = (b-a)/2; two(T, [a+Z*.004, b+Z*.004]+[(a+b)/2+e*cos(pi*i/4)-Z*(.03+.10*sin(pi*i/4)) for i in range(5)], [S(c, 0, 0)]*7, o, .012); T.beam(ma-Z*.012, Vector((PX, PY, 2.3)), (.012, .012), strip="metal", caps="")
turn(T, PX, PY, 2.62, [(.16, 0), (.12, .06)], "red", 10); bx(T, PX-.3, PX+.3, PY-.1, PY+.1, 2.67, 2.71, "red"); hotdog(T, PX, PY, 2.69, 1.05, "yellow", X, 2)      # the giant hot dog
bulbs([rim[j]+(rim[j]-Vector((PX, PY, z0))).normalized()*.012+Z*.0 for j in range(M)]+[rim[0]+Z*.0], .026, .015, 2)
L = on("Light"); cyl(L, (PX, PY, 2.24), (PX, PY, 2.29), .11, "white", 10); L.wire((PX, PY, 2.27), mid[0]-Z*.01, rim[0]+Vector((0, 0, -.004)), rim[0]+(rim[0]-Vector((PX, PY, z0))).normalized()*.012-Z*.002)
HUB = Vector((PX, PY, 2.3))
for j in (6, 8): e = mid[j].lerp(rim[j], .86)-Z*.012; T.beam(mid[j]-Z*.012, e, (.016, .016), strip="metal", caps=""); lantern(e.x, e.y, 1.64, e.z, .4, .135, mid[j]-Z*.012, HUB)
# on the counter: roller grill, hot dogs in paper trays, sauces, bun basket, drinks
bx(T, .0, .62, -.3, .14, C-.004, C+.1, "metal", "b"); [cyl(T, (.03, -.25+i*.056, C+.108), (.59, -.25+i*.056, C+.108), .018, "metal", 6) for i in range(7)]
for i in range(6): [cyl(T, (x, -.222+i*.056, C+.145), (x+.17, -.222+i*.056, C+.145), .022, "sausage", 6) for x in (.06, .29)] if i != 3 else 0
for x in (.02, .6): bm_(T, (x, -.3, C+.05), (x, -.3, C+.3), .016, s="metal"); bm_(T, (x, .13, C+.05), (x, .13, C+.3), .016, s="metal")
bx(T, .0, .62, -.31, .14, C+.295, C+.31, "metal")
for i, x in enumerate((-.88, -.7, -.52)): bx(T, x-.06, x+.06, -.42, -.22, C-.004, C+.035, "white", "b", taper=1.1); hotdog(T, x, -.32, C+.018, .17, ("yellow", "red", "yellow")[i])
bottle(T, -.34, -.38, C, .22, .04, "red", "red", "red"); bottle(T, -.22, -.38, C, .22, .04, "yellow", "yellow", "yellow"); bottle(T, -.1, -.38, C, .2, .036, "leaf", "white", "white")
bx(T, -.92, -.52, .06, .38, C-.004, C+.12, "weave", "b"); [ball(T, (-.83+.11*(i % 3), .14+.15*(i//3), C+.1), (.05, .085, .055), "bun", 7, 2, True) for i in range(6)]
for i, (x, c) in enumerate(((.74, "red"), (.84, "blue"), (.94, "green"), (.74, "orange"), (.84, "red"))): turn(T, x, -.36+.12*(i//3), C, [(.032, 0), (.034, .008), (.034, .105), (.028, .115)], c, 8)
bx(T, 1.02, 1.28, -.2, .2, .805, .87, "white", "b"); [bx(T, 1.05+.0*i, 1.25, -.17, .17, .87+.012*i, .882+.012*i, ("white", "cream")[i % 2], "b") for i in range(3)]
tie(C, (.6, -.3), (.71, -.36), (.81, -.36), (.91, -.36)); tie(C, (.6, 0), (.71, -.24), (.81, -.24)); tie(C, (.02, -.2), (-.065, -.38), (-.18, -.38), (-.3, -.38), (-.47, -.35), (-.65, -.35), (-.83, -.35)); tie(C, (0.02, .1), (-.06, .13), (-.53, .2))
done()
