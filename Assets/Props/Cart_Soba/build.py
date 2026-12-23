# Cart_Soba, the noodle stand, after pictures 7-9 in "FOOD CARTS/": dark panelled counter, white shelf, blue curtain, red lantern, two steel pots; two stools added. ../_Carts/cart.py
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Carts"))
from cart import *
B, T = on("Base"), on("Top"); C = .95
bx(B, -1.12, 1.12, -.56, .56, 0, .12, "dark"); bx(B, -1.06, 1.06, -.5, .5, .11, C-.04, "dark", "sn")
for q in (-1, 1): [B.add([(x, q*.5, .11), (x+1.06, q*.5, .11), (x+1.06, q*.5, C-.04), (x, q*.5, C-.04)], [pic("coffer", a, b) for a, b in Q4], Y*q) for x in (-1.06, 0)]; B.add([(q*1.064, -.5, .14), (q*1.064, .5, .14), (q*1.064, .5, C-.06), (q*1.064, -.5, C-.06)], [pic("coffer", a, b) for a, b in Q4], X*q)
bx(B, -1.12, 1.12, -.54, .54, C-.05, C, "brown"); bx(B, -1.3, 1.3, -.98, -.52, C-.03, C+.05, "cream"); [B.add(p if q < 0 else p, [S("dark", a, b) for a, b in ((0, .1), (.4, .9), (0, .9))], X*q) for x in (-1.0, 1.0) for q in (-1, 1) for p in ([(x+q*.03, -.5, .5), (x+q*.03, -.9, C-.02), (x+q*.03, -.5, C-.02)],)]
[B.add([(x-.03, -.5, .5), (x+.03, -.5, .5), (x+.03, -.9, C-.02), (x-.03, -.9, C-.02)], [S("dark", a, b) for a, b in Q4], (0, -.45, -.4)) for x in (-1.0, 1.0)]
for x in (-1.05, 1.05):
    for y in (-.48, .48): bm_(T, (x, y, C-.01), (x, y, 2.32), .08, s="dark", caps="")
    for z in (1.3, 1.62): bx(T, *sorted((x, x*.86)), -.48, .48, z, z+.025, "brown")
    for k in range(9): y = -.46+k*.115; bx(T, *sorted((x*1.045, x*1.07)), y, y+.075, 1.12, 2.12, "brown")
    for z in (1.2, 2.04): bm_(T, (x*1.03, -.5, z), (x*1.03, .5, z), .05, .05, "dark")
    bm_(T, (x, -.62, 2.3), (x, .62, 2.3), .07, .08, "dark")
for y in (-.48, .48): bm_(T, (-1.24, y, 2.26), (1.24, y, 2.26), .07, .08, "dark")
gable(T, -1.36, 1.36, -.86, .86, 2.26, 2.72, "ribs", "white", .04, "dark"); bm_(T, (-1.38, 0, 2.77), (1.38, 0, 2.77), .1, .06, "dark")
for x in (-.93, 0, .93): bm_(T, (x, 0, 2.28), (x, 0, 2.72), .06, s="dark", caps="")
bm_(T, (-1.1, 0, 2.27), (1.1, 0, 2.27), .06, .06, "dark"); [bm_(T, (x, -.5, 2.27), (x, .5, 2.27), .05, .05, "dark") for x in (-.93, 0, .93)]
# curtain: the middle two panels share the picture, plain blue panels beside it
cyl(T, (-1.08, -.56, 2.2), (1.08, -.56, 2.2), .016, "bamboo", 6); [bm_(T, (x, -.56, 2.2), (x, -.47, 2.23), .03, s="dark", caps="") for x in (-1.04, 1.04)]
two(T, [(-.36, -.56, 1.78), (.36, -.56, 1.78), (.36, -.56, 2.19), (-.36, -.56, 2.19)], [pic("noren_word", a, b) for a, b in Q4], -Y)
for x0, x1 in ((-1.02, -.7), (-.69, -.37), (.37, .69), (.70, 1.02)): two(T, [(x0, -.57, 1.78), (x1, -.55, 1.78), (x1, -.56, 2.19), (x0, -.56, 2.19)], [pic("noren_word", .02+a*.1, b) for a, b in Q4], -Y)
# red lanterns with a paper label on both sides, sign board on the right wall
R_ = on("Lantern"); pr = [(.07, 0), (.14, .06), (.165, .2), (.165, .34), (.14, .48), (.07, .54)]; y = -.72
for x in (-1.2, 1.2):
    turn(R_, x, y, 1.62, pr, "red", 12, True); [turn(T, x, y, 1.62+z, [(.08, 0), (.08, .035)], "black", 10, True) for z in (-.03, .53)]; q = lambda t, z: (x+.171*cos(t), y+.171*sin(t), z)
    for j in range(4): a, b = [-pi/2-.62+.31*j, -pi/2-.62+.31*(j+1)]; T.add([q(a, 1.80), q(b, 1.80), q(b, 1.98), q(a, 1.98)], [pic("label", u, v) for u, v in ((j/4, 0), (j/4+.25, 0), (j/4+.25, 1), (j/4, 1))], (cos((a+b)/2), sin((a+b)/2), 0))
    for z in (1.795, 1.985): T.beam((x, y-.171, z), (x, y, z), (.006, .006), strip="black", caps="")
    bm_(T, (x, y, 2.16), (x, y, 2.31), .016, s="black", caps=""); bm_(T, (x, y, 1.55), (x, y, 1.61), .025, s="black"); bm_(T, (x, -.8, 2.3), (x, .1, 2.3), .03, .03, "dark"); R_.wire((x, y, 2.15), (x, y, 2.3), (x, -.48, 2.3), (x, -.48, 2.27), (0, -.48, 2.27))
bx(T, 1.115, 1.14, -.1, .1, 1.5, 1.94, "light", "", {"e": "open"})
# pots, noodle bowls, chopsticks, stacked bowls on the shelves
pot(T, -.32, .08, C, .2, .27); pot(T, .28, .08, C, .2, .27); s = C+.05
for x, f in ((-.95, "dough"), (-.3, "dough"), (.4, "dough")): bowl(T, x, -.75, s, .11, .08, "darkred" if x != -.3 else "navy", f, .02, 10); [ball(T, (x+d, -.75+e, s+.095), (.035, .035, .012), c, 6, 2, True) for d, e, c in ((-.035, .02, "nori"), (.04, .025, "yellow"), (.01, -.045, "lightpink"))]; [bm_(T, (x+.15+d, -.86, s+.004), (x+.15+d, -.64, s+.004), .008, s="brown") for d in (0, .022)]
turn(T, .86, -.72, s, [(.04, 0), (.045, .11)], "bamboo", 8); [bm_(T, (.86+d, -.72+e, s+.1), (.86+1.7*d, -.72+1.7*e, s+.21), .008, s="light") for d, e in ((.015, 0), (-.015, .01), (0, -.018))]; bottle(T, 1.06, -.72, s, .17, .03, "choc", "red"); bottle(T, 1.16, -.7, s, .15, .028, "amber", "red")
[turn(T, x*.95, y, z, [(.05, 0), (.085, .06), (.06, .061), (.088, .115)], c, 8) for x, y, z, c in ((-1, -.2, 1.325, "white"), (-1, .1, 1.325, "navy"), (1, -.1, 1.325, "white"), (1, .2, 1.325, "darkred"), (-1, 0, 1.645, "white"), (1, .05, 1.645, "navy"))]; [bowl(T, .72+.0*i, .2, C+.07*i, .1, .07, "white", "white", .001) for i in range(3)]
tie(s, *[(x+d, -.75) for x in (-.95, -.3, .4) for d in (.053, .15, .172)], (.82, -.72), (1.03, -.72), (1.13, -.7))
L = on("Light"); bx(L, -.75, .75, -.05, .05, 2.2, 2.25, "white")
for k, x in ((1, -.62), (2, .5)): S_ = on("Seat_%d" % k); turn(S_, x, -1.35, 0, [(.17, 0), (.17, .03), (.035, .05), (.035, .56)], "iron", 10, cap1=False); turn(S_, x, -1.35, .56, [(.17, 0), (.18, .02), (.18, .06), (.15, .075)], "darkred", 12, True)
done()
