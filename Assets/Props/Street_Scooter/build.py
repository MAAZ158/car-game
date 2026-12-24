import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "..", "_Pipeline"), os.path.join(H, "..", "_PictureCards")]
from cards import *
colours(red=(186, 24, 24, "gloss"), cream=(226, 214, 184, "gloss"), turquoise=(44, 156, 154, "gloss"), navy=(34, 52, 104, "gloss"), black=(34, 35, 38), seat=(44, 43, 44), tyre=(30, 30, 32), silver=(176, 178, 182, "metal"), grey=(96, 98, 102, "metal"))
C = ("red", "cream", "turquoise", "navy")[VARIANT-1]                    # V1..V4: only the paint differs
# Front -y, wheels at y -.665 and .60, x+ is the rider's left side. Stands upright on its centre stand.
B = Piece("Body"); A = Cards("Art", "art.png", (0, .3, .45)); WF, WR, WH = -.665, .60, .22
def loft(c, rings): n = len(rings[0]); B.solid(c, [p for r in rings for p in r], [tuple(range(n)), tuple(range(len(rings)*n-n, len(rings)*n))]+[(k*n+i, k*n+(i+1) % n, k*n+n+(i+1) % n, k*n+n+i) for k in range(len(rings)-1) for i in range(n)])
def nose(z, w, yf, yb): m = yf+(yb-yf)*.45; return [(0, yf, z), (w*.7, yf+.035, z), (w, m, z), (w*.8, yb, z), (-w*.8, yb, z), (-w, m, z), (-w*.7, yf+.035, z)]      # level outline, pointed to the front
def hull(y, w, wt, z0, z1, z2): return [(-w*.7, y, z0), (w*.7, y, z0), (w, y, z1), (wt, y, z2), (-wt, y, z2), (-w, y, z1)]                                          # upright outline
for y in (WF, WR):                                                      # wheels
    ring = lambda x, r: [(x, y+r*cos(2*pi*i/16), WH+r*sin(2*pi*i/16)) for i in range(16)]
    loft("tyre", [ring(-.045, .185), ring(0, WH), ring(.045, .185)])
    for s in (1, -1): A.add([(s*.047, y+s*.184*cos(2*pi*i/16), WH+.184*sin(2*pi*i/16)) for i in range(16)], (0, 0, 256, 256), [(.5+.5*cos(2*pi*i/16), .5+.5*sin(2*pi*i/16)) for i in range(16)])
loft(C, [nose(.19, .15, -.38, -.22), nose(.38, .19, -.475, -.30), nose(.57, .185, -.555, -.33), nose(.72, .14, -.475, -.30), nose(.82, .075, -.385, -.26)])      # leg shield
loft("black", [[(x*w, y, z) for x, y in ((-1, a), (1, a), (1, b), (-1, b))] for z, w, a, b in ((.24, .135, -.34, -.20), (.42, .15, -.40, -.265), (.62, .135, -.42, -.275), (.83, .055, -.36, -.235))])      # its inside
H = [nose(.80, .065, -.385, -.25), nose(.855, .15, -.47, -.24), nose(.925, .15, -.455, -.235), nose(.97, .075, -.38, -.27)]; loft(C, H)                                 # head with the lamp
o = lambda p, d: Vector(p)+Vector(d); a, b = H[1], H[2]
for i, j, u in ((6, 0, 0), (0, 1, .5)): k = Vector((-.02 if i == 6 else .02, -.1, 0)).normalized()*.004; q = lambda r, i, t: Vector(a[i]).lerp(Vector(b[i]), t)+k; A.add([q(a, i, .08), q(a, j, .08), q(a, j, .95), q(a, i, .95)], (256, 0, 256, 96), ((u, 0), (u+.5, 0), (u+.5, 1), (u, 1)))
k = Vector((0, .045, .035)).normalized()*.004; A.add([o(H[2][3], k), o(H[2][4], k), o(H[3][4], k), o(H[3][3], k)], (256, 100, 256, 120), ((0, 0), (1, 0), (.75, 1), (.25, 1)))                                    # dials
B.cyl("black", (-.33, -.29, .885), (.33, -.29, .885), .017, 6)
for s in (1, -1):
    B.bar("silver", (s*.13, -.33, .90), (s*.31, -.345, .885), .012); B.cyl("black", (s*.17, -.30, .89), (s*.275, -.30, 1.02), .007, 3); B.cyl("black", (s*.285, -.315, 1.035), (s*.285, -.292, 1.035), .065, 8); B.cyl("silver", (s*.062, WF, WH), (s*.075, -.50, .60), .016, 4)      # brake lever, mirror, fork
    B.cyl("black", (s*.07, .28, .20), (s*.14, .33, .012), .012, 3)                                                                                                     # stand
    B.bar("silver", (s*.125, .46, .665), (s*.10, .815, .775), .026, .034)                                                                                                    # grab rail
B.box("silver", (-.112, .79, .755), (.112, .825, .787)); B.cyl("silver", (-.08, WF, WH), (.08, WF, WH), .022, 4)
loft(C, [[(x*w, WF+r*cos(t), WH+r*sin(t)) for x, r in ((-1, .232), (-.85, .262), (0, .285), (.85, .262), (1, .232), (0, .240))] for t, w in ((radians(d), e) for d, e in ((158, .045), (125, .07), (88, .078), (50, .075), (22, .06)))])          # front fender
B.box("black", (-.13, -.33, .215), (.13, .16, .262)); B.box(C, (-.145, -.31, .175), (.145, .20, .238))                                                                  # floor
loft(C, [hull(.03, .115, .09, .20, .30, .40), hull(.17, .15, .11, .24, .38, .55), hull(.38, .172, .13, .33, .47, .625), hull(.62, .155, .11, .43, .55, .665), hull(.80, .10, .075, .50, .58, .655)])            # rear body
loft("seat", [hull(.0, .085, .07, .52, .58, .625), hull(.06, .125, .10, .52, .63, .685), hull(.30, .135, .105, .58, .655, .69), hull(.44, .13, .10, .60, .67, .715), hull(.68, .095, .07, .63, .675, .72)])       # seat
B.box("black", (-.095, .015, .23), (.095, .20, .56)); B.box("black", (-.085, .16, .13), (.075, .55, .42)); B.box("grey", (.05, .30, .15), (.115, .66, .28))                       # under the seat, engine, drive cover
B.cyl("silver", (-.125, .36, .20), (-.135, .74, .285), .047, 8); B.cyl("grey", (-.06, WR, WH), (.06, WR, WH), .03, 4)                                                            # exhaust, axle
B.prism("black", [(.74, .52), (.79, .52), (.90, .29), (.88, .28)], -.055, .055, axis="x"); n = Vector((0, .23, .11)).normalized()*.004
A.add([Vector(p)+n for p in ((.052, .895, .300), (-.052, .895, .300), (-.052, .858, .378), (.052, .858, .378))], (0, 260, 160, 120)); A.add([(.088, .805, .53), (-.088, .805, .53), (-.072, .805, .64), (.072, .805, .64)], (256, 224, 256, 96))      # plate, tail light
a, b, c, d, e, f, g, h, i, j, k, l = (0, WR, WH), (0, .42, .38), (0, .20, .36), (0, .12, .24), (0, -.30, .24), (0, -.35, .50), (0, -.33, .80), (0, -.36, .90), (0, .70, .56), (.075, -.505, .585), (.062, WF, WH), (0, WF, WH)
for p in ((a, b), (b, c), (c, d), (d, e), (e, f), (f, g), (g, h), (b, i), (f, j), (j, k), (k, l)): A.thread(*p)      # one hidden line through engine, floor, shield, head and fork
for n, p in enumerate((l, l, a, a, h, None, h, i, i)): p and A.thread(A.q[n][0][0], p)      # wheels, headlight, dials, plate, tail light
finish(B); A.build([]); bpy.data.objects["Body"].data.set_sharp_from_angle(angle=radians(42))
