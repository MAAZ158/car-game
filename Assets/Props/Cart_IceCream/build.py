# Cart_IceCream: pink and mint ice cream cart, designed here (no picture given): round-topped striped canopy with a giant soft-serve cone, tubs of ice cream, cones. ../_Carts/cart.py
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Carts"))
from cart import *
B, T = on("Base"), on("Top"); C = .96
bx(B, -.92, .92, -.44, .44, .3, C-.05, "lightpink"); bx(B, -.95, .95, -.47, .47, .26, .34, "pink"); bx(B, -.94, .94, -.46, .46, .72, .76, "mint"); bx(B, -1.0, 1.0, -.52, .52, C-.05, C, "white")
bx(B, -.52, .2, -.475, -.44, .4, .7, "pink", "n"); B.add([(-.505, -.48, .412), (.185, -.48, .412), (.185, -.48, .688), (-.505, -.48, .688)], [pic("ice", a, b) for a, b in Q4], -Y)
for x in (-.72,): B.add([(x+.13*cos(j*pi/6), -.4435, .53+.13*sin(j*pi/6)) for j in range(12)], [S("mint", 0, 0)]*12, -Y); B.add([(x-.055, -.446, .53), (x+.055, -.446, .53), (x, -.446, .425)], [S("waffle", 0, 0)]*3, -Y); B.add([(x+.065*cos(j*pi/5), -.449, .56+.065*sin(j*pi/5)) for j in range(10)], [S("white", 0, 0)]*10, -Y)
for y in (-.51, .51): wheel(B, (.58, y, .36), .36, .06, 12, .035, "pink", "white", .03, 18, .055, along=True)
cyl(B, (.58, -.5, .36), (.58, .5, .36), .024, "metal", 6, caps=""); [caster(B, -.72, y, .28, .09) for y in (-.32, .32)]
for y in (-.34, .34): cyl(B, (-.98, y, .82), (-1.28, y, .98), .02, "metal", 7); 
cyl(B, (-1.27, -.37, .975), (-1.27, .37, .975), .024, "pink", 8)
for x in (-.9, .9):
    for y in (-.42, .42): cyl(T, (x, y, C-.01), (x, y, 2.0), .026, "white", 8, caps=""); ball(T, (x, y, C+.01), .045, "mint", 6, 2, True)
# canopy: half-round stripes across, flaps at front and back
K, M, HW, YR, ZR = 10, 8, 1.06, .72, .34; w = 2*HW/K; arc = [(-YR*cos(pi*j/M), 2.0+ZR*sin(pi*j/M)) for j in range(M+1)]
for i in range(K):
    a, b, c = -HW+w*i, -HW+w*(i+1), ("pink", "white")[i % 2]
    for (y0, z0), (y1, z1) in zip(arc, arc[1:]): two(T, [(a, y0, z0), (b, y0, z0), (b, y1, z1), (a, y1, z1)], [S(c, 0, 0)]*4, (0, (y0+y1)/2/YR**2, ((z0+z1)/2-2.0)/ZR**2), .014)
    for q in (-1, 1): two(T, [(a, q*YR, 2.01), (b, q*YR, 2.01)]+[((a+b)/2+w/2*cos(pi*j/4), q*YR, 1.95-.075*sin(pi*j/4)) for j in range(5)], [S(c, 0, 0)]*7, Y*q)
for x, q in ((-HW+.03, -1), (HW-.03, 1)): two(T, [(x, y, z) for y, z in arc], [S("lightpink", 0, 0)]*len(arc), X*q, .012)
for x in (-.9, .9): bm_(T, (x, -.71, 2.0), (x, .71, 2.0), .04, s="white")
for y in (-.42, .42): bm_(T, (-1.03, y, 2.0), (1.03, y, 2.0), .04, s="white")
turn(T, 0, 0, 2.31, [(.17, 0), (.17, .06), (.1, .07)], "mint", 12); cone(T, 0, 0, 2.35, .82, .19, ("white",), 3); ball(T, (0, 0, 3.39), .055, "red", 8, 4)
for i in range(16): a, t = i*2.4, (i+.5)/16; z = 2.35+.82*(.66+.46*t); r = np.interp((z-2.35)/.82, [.62, .72, .82, .92, 1.02, 1.12, 1.26], [.183, .213, .131, .152, .078, .091, 0]); p = Vector((r*cos(a), r*sin(a), z)); d = Vector((-sin(a), cos(a), .5)).normalized()*.03; T.beam(p-d, p+d, (.016, .016), strip=("pink", "sky", "yellow", "lime")[i % 4], caps="01")
bulbs([(-HW, -YR-.02, 2.02), (-.53, -YR-.02, 2.02), (0, -YR-.02, 2.02), (.53, -YR-.02, 2.02), (HW, -YR-.02, 2.02)], .026, .02, 4)
L = on("Light"); cyl(L, (0, 0, 2.27), (0, 0, 2.31), .16, "white", 10); L.wire((0, 0, 2.3), (0, -.6, 2.19), (0, -YR-.02, 2.02)); bm_(T, (0, -.12, 2.315), (0, .12, 2.315), .05, s="white")
for q in (-1, 1): bm_(T, (q*.9, -.42, 1.93), (q*1.3, -.42, 1.93), .035, .04, "white"); lantern(q*1.24, -.42, 1.46, 1.93, .38, .125, (q*.9, -.42, 1.93), (q*.9, -.42, 2.0), (0, -.42, 2.0))
# counter: six tubs in a steel frame, cones in a rack, cups, sauce, one cone sign on the front corner
bx(T, -.62, .5, -.34, .3, C-.004, C+.07, "metal", "b"); TUB = ("lightpink", "choc", "cream", "mint", "yellow", "purple")
for i, c in enumerate(TUB): x, y = -.62+.187+.373*(i % 3), (-.18, .14)[i//3]; bx(T, x-.165, x+.165, y-.14, y+.14, C+.068, C+.1, "white", "bt"); T.add([(x-.16, y-.135, C+.085), (x+.16, y-.135, C+.085), (x+.16, y+.135, C+.085), (x-.16, y+.135, C+.085)], [S(c, 0, 0)]*4, Z); [ball(T, (x+d, y+e, C+.08), (.07, .065, .055), c, 8, 2, True) for d, e in ((-.075, -.05), (.07, -.045), (-.01, .06))]
bm_(T, (-.25, -.18, C+.09), (-.16, -.34, C+.26), .014, s="metal")
bx(T, .6, .94, -.06, .32, C-.004, C+.02, "white", "b"); bx(T, .6, .94, -.06, .32, C+.13, C+.145, "white"); [bm_(T, (x, y, C), (x, y, C+.14), .016, s="white", caps="") for x in (.615, .925) for y in (-.045, .305)]
for i, c in enumerate(("lightpink", "choc", "mint", "cream", "yellow", "pink")): cone(T, .67+.1*(i % 3), .05+.17*(i//3), C+.045, .19, .045, (c,), 2)
for k in range(4): [turn(T, x, -.36, C+.05*k, [(.035, 0), (.05, .075)], c, 8, cap1=k == 3) for x, c in ((.66, "mint"), (.8, "lightpink"))]
bottle(T, -.8, -.3, C, .2, .036, "choc", "white", "cream"); bottle(T, -.8, -.16, C, .2, .036, "red", "white", "cream"); turn(T, -.8, .1, C, [(.06, 0), (.065, .1)], "sky", 10); [bm_(T, (-.8+d, .1+e, C+.09), (-.8+2*d, .1+2*e, C+.2), .012, s=c) for d, e, c in ((.02, 0, "pink"), (-.02, .01, "yellow"), (0, -.02, "white"))]
tie(C, (-.62, -.3), (-.764, -.3), (-.764, -.16), (-.74, .1)); tie(C, (.5, -.3), (.625, -.36), (.765, -.36))
done()
