# Cart_Sweets after pictures 14-17 in "FOOD CARTS/": four colours for four sweets, round signs, striped awning, display boxes, two shade lamps. Own drawings and plain words instead of the logos. ../_Carts/cart.py
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Carts"))
from cart import *
B, T = on("Base"), on("Top"); C = .96; W = 1.2; NAMES = ("dumpling", "mochi", "waffle", "parfait"); X4 = [-W+.6*i for i in range(4)]
bx(B, -W, W, -.44, .44, .36, C-.05, "cream", "s"); bx(B, -W-.03, W+.03, -.47, .47, .32, .38, "dark"); bx(B, -W-.09, W+.09, -.54, .54, C-.05, C, "dark")
[B.add([(x, -.44, .38), (x+.6, -.44, .38), (x+.6, -.44, C-.05), (x, -.44, C-.05)], [pic(n, a, .02+.96*b) for a, b in Q4], -Y) for x, n in zip(X4, NAMES)]
[bm_(B, (x, y, .33), (x, y, C-.04), .05, s="dark", caps="") for x in (-W, W) for y in (-.44, .44)]
for i, c in enumerate(("pink", "lime", "yellow")): [B.add([(q*(W+.004+.003*i), y+.21-.21*cos(pi*j/8), .38+(.26-.05*i)*sin(pi*j/8)) for j in range(9)], [S(c, 0, 0)]*9, X*q) for q in (-1, 1) for y in ((-.40, -.02, -.2)[i],)]
for y in (-.505, .505): wheel(B, (.9, y, .2), .2, .05, 12, .03, n=16, sp=.012, rim=.02, along=True)
cyl(B, (.9, -.5, .2), (.9, .5, .2), .02, "iron", 6, caps=""); [caster(B, -1.02, y, .34, .1) for y in (-.34, .34)]
for x in (-W-.0, W+.0):
    for y in (-.45, .45): bm_(T, (x, y, C-.01), (x, y, 2.06), .05, s="dark", caps="")
bx(T, -W-.12, W+.12, -.56, .56, 2.03, 2.08, "dark"); bx(T, -W-.02, W+.02, -.44, .44, 2.08, 2.62, "cream", "b", taper=.97)
[bm_(T, (-W-.03, y, z), (W+.03, y, z), .035, s="dark") for y in (-.45, .45) for z in (2.1, 2.61)]; [bm_(T, (x, y, 2.09), (x, y, 2.61), .035, s="dark", caps="") for x in (-W-.02, W+.02) for y in (-.45, .45)]
for x, n, c in zip(X4, NAMES, ("orange", "tuna", "blue", "green")):     # round signs
    cx, z, r = x+.3, 2.37, .3; cyl(T, (cx, -.43, z), (cx, -.53, z), r, c, 20, caps=""); T.add([(cx+r*cos(j*pi/10), -.53, z+r*sin(j*pi/10)) for j in range(20)], [pic(n, .5+.475*cos(j*pi/10), .5+.475*sin(j*pi/10)) for j in range(20)], -Y); T.add([(cx+r*cos(j*pi/10), -.43, z+r*sin(j*pi/10)) for j in range(20)], [S(c, 0, 0)]*20, Y)
awning(T, -W-.1, W+.1, -.54, 2.05, -.98, 1.86, (("orange", "cream", "yellow"), ("pink", "lightpink", "tuna"), ("sky", "white", "blue"), ("lime", "green", "leaf")), 16, .13, 4); [bm_(T, (x, -.46, 1.82), (x, -.97, 1.84), .03, s="dark") for x in (-W, W)]
cyl(T, (-W, 0, 1.98), (W, 0, 1.98), .012, "iron", 6); [bm_(T, (x, -.45, 1.98), (x, .45, 1.98), .04, s="dark", caps="") for x in (-W, W)]
for x, n in zip(X4, NAMES): bx(T, x+.1, x+.5, .0, .018, 1.6, 1.92, "dark", "", {"s": n, "n": n}); [bm_(T, (x+d, .009, 1.91), (x+d, .009, 1.98), .01, s="black", caps="") for d in (.16, .44)]
[lamp(x, -.22, 1.72, .12, 2.04) for x in (-1.0, 1.0)]; on("Light").wire((-1.0, -.22, 1.722), (-1.0, -.22, 2.05), (1.0, -.22, 2.05), (1.0, -.22, 1.722))
L = on("Light"); [bx(L, -W, W, -.60, -.565, z, z+.025, "white") for z in (2.055, 2.655)]; bx(T, -W, W, -.585, -.43, 2.625, 2.66, "dark"); bx(T, -W, W, -.575, -.5, 2.04, 2.06, "dark")      # light strips over and under the round signs
L.wire((-1.0, -.22, 2.05), (-1.19, -.58, 2.06), (-1.19, -.58, 2.66))
for q in (-1, 1): bm_(T, (q*W, -.45, 1.9), (q*1.58, -.45, 1.9), .04, s="dark"); lantern(q*1.5, -.45, 1.42, 1.9, .38, .125, (q*W, -.45, 1.9), (q*W, -.45, 2.055), (0, -.45, 2.055))
# four display boxes, open at the back
x0, x1 = -1.02, .92; w = (x1-x0)/4; bx(T, x0, x1, -.4, .12, C-.004, C+.03, "metal", "b"); z = C+.03
for i in range(5): x = x0+w*i; bm_(T, (x, -.39, z), (x, -.3, z+.3), .018, s="metal"); bm_(T, (x, .11, z), (x, .11, z+.3), .018, s="metal"); bm_(T, (x, -.3, z+.3), (x, .11, z+.3), .018, s="metal")
for y, h in ((-.39, .02), (-.3, .3), (.11, .3)): bm_(T, (x0, y, z+h), (x1, y, z+h), .018, s="metal")
c = [x0+w*(i+.5) for i in range(4)]; [steamer(T, c[0]+d, y, z-.003, k, .105) for d, y, k in ((-.115, -.22, 2), (.115, -.22, 2), (-.08, .0, 3), (.12, .0, 3))]
for i in range(13): r, a = .045*i**.5, i*2.4; ball(T, (c[1]+r*cos(a)*1.25, -.13+r*sin(a), z+.0+(.05 if i < 4 else 0)), (.052, .052, .06), ("lightpink", "rice", "leaf", "pink", "choc")[i % 5], 7, 3, True)
for i in range(5):
    x, y, k = c[2]+(-.1, .1, -.1, .1, 0)[i], (-.24, -.24, -.03, -.03, -.13)[i], .05*(i == 4); turn(T, x, y, z+k-.002, [(.09, 0), (.1, .025), (.09, .05)], "waffle", 10); [bm_(T, (x+d, y-.08, z+k+.052), (x+d, y+.08, z+k+.052), .014, s="gold") for d in (-.04, .0, .04)]; [bx(T, x-.08, x+.08, y+d-.007, y+d+.007, z+k+.047, z+k+.059, "gold", "b") for d in (-.04, .0, .04)]
for i in range(6): x, y = c[3]+(-.13, 0, .13)[i % 3], (-.24, -.04)[i//3]; turn(T, x, y, z, [(.04, 0), (.056, .12)], "white", 8, cap1=False); turn(T, x, y, z+.035, [(.049, 0), (.053, .04)], ("green", "pink", "yellow")[i % 3], 8, cap1=False); ball(T, (x, y, z+.11), (.055, .055, .06), ("yellow", "lightpink", "cream")[(i+i//3) % 3], 8, 2, True); ball(T, (x, y, z+.175), .018, "red", 5, 2); bm_(T, (x+.02, y, z+.13), (x+.05, y, z+.24), .008, s="green")
for i, y in enumerate((-.3, -.18, -.06)): [cup(T, 1.06, y, C+.06*k, .1, .04, "white", "white") for k in range((3, 4, 2)[i])]
turn(T, 1.18, -.42, C, [(.04, 0), (.045, .12)], "metal", 8); [bm_(T, (1.18+d, -.42+e, C+.1), (1.18+2*d, -.42+2*e, C+.22), .009, s="black") for d, e in ((.014, 0), (-.012, .01), (0, -.016))]; bx(T, 1.0, 1.24, .1, .4, C-.004, C+.05, "light", "b"); bx(T, 1.02, 1.22, .12, .38, C+.04, C+.09, "white", "b"); turn(T, -1.15, -.3, C, [(.05, 0), (.055, .1)], "metal", 8); turn(T, -1.15, -.1, C, [(.045, 0), (.045, .13), (.03, .15)], "pink", 8)
tie(C, (-1.02, -.3), (-1.1, -.3), (-1.105, -.1)); tie(C, (1.03, .2), (1.02, -.06), (1.02, -.18), (1.02, -.3), (1.14, -.42))
done()
