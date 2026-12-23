# Cart_Oden after pictures 10-13 in "FOOD CARTS/", without the snow and the wreaths: plank cart with canvas roof, red awning, light strings, oden pots, grilled buns, sweet potatoes. ../_Carts/cart.py
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Carts"))
from cart import *
B, T = on("Base"), on("Top"); C = .96
bx(B, -1.05, 1.05, -.5, .5, .32, C-.05, "planks"); bx(B, -1.08, 1.08, -.53, .53, .27, .34, "dark"); bx(B, -1.16, 1.12, -.6, .6, C-.05, C, "brown")
for y in (-.57, .57): wheel(B, (-.55, y, .36), .36, .07, 12, .05, n=18, along=True)
cyl(B, (-.55, -.56, .36), (-.55, .56, .36), .025, "iron", 6, caps=""); [caster(B, .86, y, .28, .1) for y in (-.4, .4)]
for y in (-.42, .42): bm_(B, (-1.1, y, C-.075), (-1.62, y, C-.075), .055, .05, "brown"); bm_(B, (-1.6, y, C-.075), (-1.6, y, C-.075+.001), .05, s="brown", caps="")
cyl(B, (-1.57, -.45, C-.075), (-1.57, .45, C-.075), .022, "dark", 7)
for y, h, c in ((-.505, .66, "oden"),): bx(B, -.02, .92, y-.02, y+.01, .47, .85, "dark", "n"); B.add([(0, y-.026, .49), (.9, y-.026, .49), (.9, y-.026, .83), (0, y-.026, .83)], [pic(c, a, b) for a, b in Q4], -Y)
for x in (-.98, .98):
    for y in (-.46, .46): bm_(T, (x, y, C-.01), (x, y, 2.12), .065, s="brown", caps="")
    bm_(T, (x, -.62, 2.1), (x, .62, 2.1), .06, .07, "brown")
for y in (-.46, .46): bm_(T, (-1.06, y, 2.06), (1.06, y, 2.06), .06, .07, "brown")
gable(T, -1.16, 1.16, -.7, .7, 2.12, 2.52, "canvas", "canvas", .03, "canvas")
for q, y in ((-1, -.7), (1, .7)):                                      # canvas edge in round flaps
    for i in range(8): w = 2.32/8; a = -1.16+w*i; two(T, [(a, y, 2.15), (a+w, y, 2.15)]+[(a+w/2+w/2*cos(pi*j/4), y, 2.10-.07*sin(pi*j/4)) for j in range(5)], [S("canvas", a+u, v) for u, v in ((0, .9), (w, .9), (w, .5), (w*.8, .2), (w/2, .1), (w*.2, .2), (0, .5))], Y*q)
awning(T, -1.1, 1.1, -.7, 2.09, -1.12, 1.92, ("red", "darkred"), 8, .16)
for x in (-1.0, 1.0): bm_(T, (x, -.45, 1.9), (x, -1.11, 1.9), .04, s="brown"); bm_(T, (x, -.46, 1.62), (x, -.85, 1.9), .035, s="brown", caps="")
bulbs([(-1.17, -.72, 2.13), (-.58, -.73, 2.13), (0, -.73, 2.13), (.58, -.73, 2.13), (1.17, -.72, 2.13), (1.18, 0, 2.5), (1.17, .72, 2.13), (.58, .73, 2.13), (0, .73, 2.13), (-.58, .73, 2.13), (-1.17, .72, 2.13), (-1.18, 0, 2.5), (-1.17, -.72, 2.13)], .026, .05, 3)
for q in (-1, 1): bm_(T, (q*.98, -.46, 1.96), (q*1.38, -.46, 1.96), .045, .05, "brown"); lantern(q*1.31, -.46, 1.46, 1.96, .4, .135, (q*.98, -.46, 1.96), (q*.98, -.46, 2.06), (0, -.46, 2.06))
# food: two oden pots with skewers, griddle with buns, sweet potatoes in a basket, bowl of kimchi, sauce, plates
for k, (x, y) in enumerate(((-.72, -.18), (-.72, .3))):
    bx(T, x-.2, x+.2, y-.17, y+.17, C-.004, C+.04, "black"); turn(T, x, y, C+.035, [(.17, 0), (.21, .19), (.22, .2)], "metal", 12, cap1=False); T.add([(x+.2*cos(j*pi/6), y+.2*sin(j*pi/6), C+.2) for j in range(12)], [S("tea", 0, 0)]*12, Z)
    for j in range(6): a = j*pi/3+k; skewer(T, x+.1*cos(a), y+.1*sin(a), C+.17, (("dough", "gold"), ("rice", "bun"), ("dough", "tea"))[j % 3], .19, .03*cos(a), .03*sin(a))
bx(T, -.42, .38, -.24, .2, C-.004, C+.07, "metal"); bx(T, -.38, .34, -.2, .16, C+.069, C+.075, "black", "b")
for i in range(5):
    for j in range(2): ball(T, (-.3+i*.14, -.11+j*.18, C+.07), (.055, .07, .035), "gold" if (i+j) % 3 else "bun", 7, 2, True)
turn(T, .72, .2, C, [(.16, 0), (.23, .15), (.235, .17)], "weave", 12, cap1=False); T.add([(.72+.22*cos(j*pi/6), .2+.22*sin(j*pi/6), C+.13) for j in range(12)], [S("choc", 0, 0)]*12, Z); g = seeded("potato")
for i in range(9): a = i*2.4; r = .05*i**.5; c = Vector((.72+r*cos(a), .2+r*sin(a), C+.2+.05*(1-i/9)-(.02 if i > 5 else 0))); d = Vector((cos(a*1.7), sin(a*1.7), .15)).normalized(); cyl(T, c-d*.03, c+d*.095, .045, "purple", 6, .008, "0"); cyl(T, c-d*.03, c-d*.095, .045, "purple", 6, .008, "")
ball(T, (.72, .2, C+.27), (.04, .06, .03), "yellow", 6, 2, True)
bowl(T, .62, -.36, C, .16, .11, "white", "orange", .035, 12); turn(T, -.36, -.42, C, [(.05, 0), (.07, .06)], "red", 8); bm_(T, (-.36, -.42, C+.05), (-.33, -.4, C+.16), .012, s="light")
for i in range(4): turn(T, .3, .42, C+i*.022, [(.07, 0), (.1, .02)], "white", 10)
cup(T, -.18, -.44, C, .1, .042); cup(T, -.05, -.46, C, .1, .042); bottle(T, 1.0, -.38, C, .22, .036, "red", "white", "white")
bx(T, .9, 1.12, .3, .56, C-.004, C+.10, "weave", "b"); bx(T, .92, 1.10, .32, .54, C+.09, C+.12, "white", "b")
tie(C, (.93, -.44), (.55, -.36), (-.015, -.46), (-.145, -.44), (-.31, -.42), (-.3, -.2)); tie(C, (.93, .4), (.8, .34), (.37, .42), (.3, .15))
done()
