# Cart_Bike after "vendor cart" in "FOOD CARTS/": bicycle in front of a bamboo and wood cart with a barrel roof. An NPC rides it, so the three wheels and the steering are parts of
# their own. V1 food, V2 cloth. Drives towards -Y. Seat, grips, pedals and axles are in NOTES.md. ../_Carts/cart.py
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Carts"))
from cart import *
B, T, K, H = on("Base"), on("Top"), on("Bike"), on("Steer"); C = 1.04; HX, Y0, Y1 = .54, -.36, 1.62; AX, RW, WY = .70, .46, .60
# cart box: iron-cornered frame, woven panels, open tray, side shelves
bx(B, -HX, HX, Y0, Y1, .42, .5, "brown"); g = .03
for q in (-1, 1):
    x = q*HX; B.add([(x, Y0, .5), (x, Y1, .5), (x, Y1, C-.06), (x, Y0, C-.06)], [S("weave", a*2, b) for a, b in Q4], X*q); B.add([(x-q*g, Y0, .5), (x-q*g, Y1, .5), (x-q*g, Y1, C-.06), (x-q*g, Y0, C-.06)], [S("brown", a*2, b) for a, b in Q4], -X*q)
    for y in (Y0+.02, .1, .6, 1.1, Y1-.02): bm_(B, (x, y, .5), (x, y, C-.05), .05, s="brown", caps="")
    bx(B, *sorted((x-q*.06, x+q*.24)), Y0-.02, Y1+.1, C-.06, C-.02, "brown"); [bm_(B, (x, y, .82), (x+q*.2, y, C-.06), .035, s="brown", caps="") for y in (Y0+.1, Y1-.1)]
for y, n in ((Y0, -1), (Y1, 1)): bx(B, -HX, HX, *sorted((y, y-n*g)), .5, C-.06, "planks"); bx(B, -HX, HX, *sorted((y+n*.02, y-n*.06)), C-.06, C-.02, "brown")
bx(B, -HX, HX, Y0, Y1, .9, .915, "brown", "sewn")                      # the tray floor
[bx(B, *sorted((q*(HX+.035), q*(HX-.06))), *sorted((y+n*.035, y-n*.06)), .40, .54, "iron") for q in (-1, 1) for y, n in ((Y0, -1), (Y1, 1))]
cyl(B, (-AX-.02, WY, RW), (AX+.02, WY, RW), .03, "iron", 8); [bx(B, *sorted((q*.42, q*.5)), WY-.07, WY+.07, RW-.03, .43+.02, "dark") for q in (-1, 1)]
# bamboo posts, ties, barrel roof with iron bands, roof rack, rolled blinds
P_ = [(x, y) for x in (-HX+.02, HX-.02) for y in (Y0+.06, Y1-.06)]; R0, R1, ZR, RISE, HR = -.50, 1.80, 1.86, .40, .78
for x, y in P_: cyl(T, (x, y, .5), (x, y, 1.92), .045, "bamboo", 8, caps=""); [cyl(T, (x, y, z), (x, y, z+.045), .053, "tea", 6) for z in (1.07, 1.75)]
for y in (Y0+.06, Y1-.06): cyl(T, (-HX-.12, y, 1.86), (HX+.12, y, 1.86), .035, "bamboo", 7)
for x in (-HX+.02, HX-.02): cyl(T, (x, R0+.03, 1.92), (x, R1-.03, 1.92), .035, "bamboo", 7)
M = 8; arc = lambda r: [(-(HR+r)*cos(pi*j/M), ZR+(RISE+r)*sin(pi*j/M)) for j in range(M+1)]; O, I = arc(0), arc(-.04)
for j in range(M):
    (a, za), (b, zb), (c, zc), (d, zd) = O[j], O[j+1], I[j+1], I[j]; n = Vector(((a+b)/2/HR**2, 0, ((za+zb)/2-ZR)/RISE**2)); L = R1-R0
    T.add([(a, R0, za), (a, R1, za), (b, R1, zb), (b, R0, zb)], [S("brown", u*L+j*.3, v) for u, v in Q4], n); T.add([(d, R0, zd), (d, R1, zd), (c, R1, zc), (c, R0, zc)], [S("brown", u*L, v) for u, v in Q4], -n)
    for y, m in ((R0, -Y), (R1, Y)): T.add([(a, y, za), (b, y, zb), (c, y, zc), (d, y, zd)], [S("iron", u*.2, v) for u, v in Q4], m)
    for y0 in (R0-.005, .02, 1.22, R1-.065):                           # iron bands
        e = arc(.014); (a2, z2), (b2, z3) = e[j], e[j+1]; T.add([(a2, y0, z2), (a2, y0+.07, z2), (b2, y0+.07, z3), (b2, y0, z3)], [S("iron", u*.07, v) for u, v in Q4], n); [T.add([(a2, y, z2), (b2, y, z3), (b, y, zb), (a, y, za)], [S("iron", 0, .5)]*4, m) for y, m in ((y0, -Y), (y0+.07, Y))]
for q in (-1, 1): T.add([(q*HR, R0, ZR), (q*HR, R1, ZR), (q*(HR-.04), R1, ZR), (q*(HR-.04), R0, ZR)], [S("iron", 0, .5)]*4, -Z)
for y in (R0+.09, R1-.09): two(T, [(x, y, z) for x, z in arc(-.035)], [S("planks", x+HR, (z-ZR)/RISE) for x, z in arc(-.035)], Y)      # closed gable ends
top = lambda x: ZR+RISE*(1-(x/HR)**2)**.5; RY = (.0, 1.24)
for x in (-.36, .36):
    for y in (RY[0], .62, RY[1]): cyl(T, (x, y, top(x)-.02), (x, y, 2.60), .022, "bamboo", 6)
    for z in (2.40, 2.56): cyl(T, (x, RY[0]-.06, z), (x, RY[1]+.06, z), .02, "bamboo", 6)
for y in RY: [cyl(T, (-.42, y, z), (.42, y, z), .02, "bamboo", 6) for z in (2.38, 2.54)]
for q in (-1, 1):
    x = q*(HX+.09); cyl(T, (x, Y0+.1, 1.77), (x, .58, 1.77), .055, "weave", 8); cyl(T, (x, .68, 1.77), (x, Y1-.1, 1.77), .055, "weave", 8)
    for y in (Y0+.2, .48, .78, Y1-.2): bm_(T, (x, y, 1.70), (x, y, 1.88), .014, .115*0+.014, "tea"); bm_(T, (x, y, 1.88), (q*(HX-.02), y, 1.90), .014, s="tea", caps="")
# four paper lanterns at the roof corners, on two bamboo bars that end in the roof rails
for y in (-.44, 1.74):
    cyl(T, (-.68, y, 1.92), (.68, y, 1.92), .024, "bamboo", 6)
    for q in (-1, 1): lantern(q*.63, y, 1.45, 1.92, .36, .115, (q*(HX-.02), y, 1.92), (0, y, 1.92), hoops=(2,))
on("Lantern").wire((HX-.02, -.44, 1.92), (HX-.02, 1.74, 1.92))
# goods; z = tray floor and shelf
z, s = .912, C-.022
if VARIANT == 1:
    steamer(T, -.26, .1, z, 3, .19); steamer(T, -.22, .55, z, 2, .16); steamer(T, .66, .14, s, 2, .1); steamer(T, -.66, 1.3, s, 1, .1)
    pot(T, .22, .15, z, .17, .24, True, "iron"); pot(T, .2, .6, z, .15, .2)
    for x, y, c, f in ((-.66, -.18, "white", "dough"), (-.66, .08, "sky", "orange"), (-.66, .32, "white", "leaf"), (.66, -.16, "darkred", "dough"), (.66, .5, "white", "salmon"), (.66, .75, "navy", "rice")): bowl(T, x, y, s, .085, .065, c, f, .025, 7)
    for i in range(3): turn(T, .66, 1.05, s+i*.05, [(.05, 0), (.09, .06)], "white", 8)
    turn(T, .66, 1.32, s, [(.05, 0), (.055, .12)], "tea", 8); [bm_(T, (.66+d, 1.32+e, s+.1), (.66+2*d, 1.32+2*e, s+.26), .014, s="light") for d, e in ((.02, 0), (-.02, .012), (0, -.022))]
    bx(T, -.42, .42, 1.0, 1.45, z-.003, z+.13, "weave", "b"); [ball(T, (-.28+.14*(i % 5), 1.12+.2*(i//5), z+.12), (.075, .09, .07), ("bun", "gold")[i % 2], 6, 2, True) for i in range(10)]
    for q, y in ((-1, 1.3), (1, 1.36)): cyl(T, (q*(HX+.045), y, 1.5), (q*(HX+.075), y, 1.5), .1, "weave", 10); bm_(T, (q*(HX+.06), y, 1.59), (q*(HX+.09), y, 1.75), .01, s="black", caps="")
else:
    cols = ("red", "cream", "navy", "teal", "pink", "yellow", "white", "purple", "mint", "orange")
    for k, (x, y, n, w, d) in enumerate(((-.27, .05, 6, .4, .5), (.25, .02, 5, .4, .46), (-.27, .6, 4, .4, .44), (.26, .58, 6, .42, .5))):
        for i in range(n): bx(T, x-w/2+.01*(i % 2), x+w/2-.012*((i+1) % 2), y-d/2, y+d/2-.014*(i % 3), z-.002+i*.05, z+.05+i*.05, cols[(i*3+k*2) % 10], "b")
    for i in range(5): cyl(T, (-.44, 1.02+i*.11, z+.05), (.44, 1.02+i*.11, z+.05), .055, cols[i], 8)
    for i in range(4): cyl(T, (-.4, 1.075+i*.11, z+.145), (.4, 1.075+i*.11, z+.145), .055, cols[9-i], 8)
    tie(.914, (-.27, .7), (-.2, 1.02))
    for q in (-1, 1):
        for i in range(4): y = -.2+i*.4; bx(T, q*.66-.09, q*.66+.09, y-.13, y+.13, s, s+.05, cols[(i+q) % 10], "b"); bx(T, q*.66-.085, q*.66+.085, y-.125, y+.125, s+.05, s+.095, cols[(i*3+4+q) % 10], "b")
        two(T, [(q*.787, 1.32, .82), (q*.787, 1.56, .82), (q*.787, 1.56, 1.06), (q*.787, 1.32, 1.06)], [S("cream", 0, 0)]*4, X); bx(T, *sorted((q*.55, q*.79)), 1.32, 1.56, s, s+.04, "cream", "b")
    for i, (x, y) in enumerate(((-.3, .25), (-.3, .75), (.3, .5), (.3, 1.0), (-.3, 1.2))):      # shirts on hangers across the roof ties
        c = cols[(i*3) % 10]; o = [(-.13, 0), (.13, 0), (.13, .30), (.21, .20), (.26, .27), (.10, .43), (-.10, .43), (-.26, .27), (-.21, .20), (-.13, .30)]; q0 = Vector((x, y, 1.40)); f = [q0+Y*a+Z*b for a, b in o]
        for idx in ((0, 1, 2, 9), (9, 2, 5, 6), (2, 3, 4, 5), (6, 7, 8, 9)): two(T, [f[k] for k in idx], [S(c, 0, 0)]*4, X, .03)
        bm_(T, q0+Z*.42, (x, y, 1.90), .012, s="iron", caps=""); bm_(T, (x, y, 1.90), (0.52 if x > 0 else -.52, y, 1.92), .02, s="bamboo", caps="1")
# bicycle: frame, saddle, pedals; steering: fork, stem, handlebar, basket
bb, sd, hd, fx = Vector((0, -.95, .36)), Vector((0, -.80, .82)), Vector((0, -1.27, .82)), Vector((0, -1.46, .345)); FR = "darkred"
cyl(K, (0, Y0+.05, .45), bb, .024, FR, 7); [cyl(K, (q*.2, Y0+.03, .46), (q*.02, -.88, .39), .016, FR, 6) for q in (-1, 1)]; cyl(K, bb, sd, .022, FR, 7); cyl(K, bb, hd-Z*.12, .024, FR, 7); cyl(K, bb.lerp(sd, .55), hd-Z*.02, .02, FR, 7); cyl(K, hd-Z*.17+Y*-.0, hd+Z*.03, .03, "iron", 8)
ball(K, sd+Vector((0, .05, .03)), (.115, .10, .045), "choc", 8, 3); ball(K, sd+Vector((0, -.08, .03)), (.055, .14, .035), "choc", 8, 3)
cyl(K, bb-X*.035, bb+X*.035, .09, "metal", 12); cyl(K, bb-X*.08, bb+X*.08, .02, "metal", 6)
for q in (-1, 1): e = bb+X*q*.08+Vector((0, -q*.10, -q*.13)); bm_(K, bb+X*q*.075, e, .02, .025, "metal"); bx(K, *sorted((e.x-q*.005, e.x+q*.10)), e.y-.045, e.y+.045, e.z-.012, e.z+.012, "rubber")
cyl(H, hd-Z*.15, hd+Vector((0, .025, .2)), .02, "metal", 8); cr = hd+Vector((0, -.04, -.17)); bm_(H, cr-X*.065, cr+X*.065, .035, .03, "metal"); cyl(H, cr+Z*.0, hd-Z*.14, .02, "metal", 7)
for q in (-1, 1): cyl(H, cr+X*q*.055, fx+X*q*.055, .014, FR, 6)
cyl(H, fx-X*.065, fx+X*.065, .012, "metal", 6); st = hd+Vector((0, .025, .19))
for q in (-1, 1): p = [st, st+Vector((q*.13, -.05, .06)), st+Vector((q*.25, .01, .05)), st+Vector((q*.29, .16, .02))]; [cyl(H, a, b, .013, "metal", 6) for a, b in zip(p, p[1:])]; cyl(H, p[2].lerp(p[3], .3), p[3], .02, "black", 7)
bz = hd.z+.03; by = hd.y-.21; q4 = lambda t, z: [(-t, by-t*.75, z), (t, by-t*.75, z), (t, by+t*.75, z), (-t, by+t*.75, z)]; lo, up = q4(.13, bz), q4(.17, bz+.2)
for i in range(4): j = (i+1) % 4; n = (Vector(lo[i])+Vector(lo[j]))/2-Vector((0, by, bz)); two(H, [lo[i], lo[j], up[j], up[i]], [S("weave", a*.5, b) for a, b in Q4], n, .014)
two(H, lo, [S("weave", a*.3, b) for a, b in Q4], Z, .012); bm_(H, (0, by+.09, bz+.1), hd+Vector((0, .01, .1)), .03, s="metal", caps="")
wheel(on("Wheel_L"), (-AX, WY, RW), RW, .06, 12, .03, "iron", "brown", .06, 16, .075, .034); wheel(on("Wheel_R"), (AX, WY, RW), RW, .06, 12, .03, "iron", "brown", .06, 16, .075, .034)
wheel(on("Wheel_Front"), fx, .345, .04, 14, .032, "rubber", "metal", .02, 16, .03, .008)
done()
