# Kiri_Dustbin: V1 tall slatted park bin (dark green), V2 big wheeled bin with two lids (clean green), V3 ribbed metal can with a lid.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriStreet"))
from street import *
street_sheet(); B = Faces()
if VARIANT == 1:
    n, NS = 20, 22; prof = [(.29, .15), (.29, .80), (.315, .93), (.372, 1.03)]
    B.rev([(.23, 0), (.23, .1)], 10, strip="black"); ring(B, .25, .302, .08, .2, n, "darkgreen"); ring(B, .28, .304, .755, .85, n, "darkgreen"); ring(B, .355, .388, 1.02, 1.05, n, "darkgreen")
    B.rev([(.25, .09), (.25, .80)], 9, strip="black"); B.rev([(.25, .80), (.18, .83), (.0001, .81)], 9, strip="darkgreen")   # the lining, its bag on top
    B.rev([(.0001, .09), (.29, .09)][::-1], 10, strip="black")
    for k in range(NS):                                                # flat upright bars, bending outward at the top
        a = 2*pi*k/NS; w = .024; t = Vector((-sin(a), cos(a), 0)); P = lambda i, s, d=0: Vector(((prof[i][0]-d)*cos(a), (prof[i][0]-d)*sin(a), prof[i][1]))+t*(s*w); out = Vector((cos(a), sin(a), 0))
        for i in range(3):
            uv = [S("darkgreen", x, y) for x, y in ((k*.11, .1), (k*.11, .9), (k*.11+.3, .9), (k*.11+.3, .1))]; B.add([P(i, -1), P(i, 1), P(i+1, 1), P(i+1, -1)], uv, out)
            if i: B.add([P(i, -1, .008), P(i, 1, .008), P(i+1, 1, .008), P(i+1, -1, .008)], uv, -out)   # their backs show across the opening
elif VARIANT == 2:
    g = "green"; x0, x1, yf, yb, ZB = .80, .845, -.50, .50, .22; top = lambda y: 1.0+.24*(y-yf)/(yb-yf)
    c = lambda sx, y, up: Vector((sx*(x1 if up else x0), y*(1 if up else .95), top(y) if up else ZB))
    for a, b, n in (((-1, yf), (1, yf), -Y), ((1, yf), (1, yb), X), ((1, yb), (-1, yb), Y), ((-1, yb), (-1, yf), -X)):
        L = 1.68 if n.y else .98; B.add([c(*a, 0), c(*b, 0), c(*b, 1), c(*a, 1)], [S(g, 0, .1), S(g, L, .1), S(g, L, .9), S(g, 0, .9)], n)   # panels
        p, q = c(*a, 0), c(*b, 0); B.beam(p+Z*.05, q+Z*.05, (.05, .1), strip=g); p, q = c(*a, 1), c(*b, 1); B.beam(p-Z*.05, q-Z*.05, (.13, .1), strip=g)     # bottom rail and wide rim
        B.beam(c(*a, 0), c(*a, 1), (.085, .085), strip=g, caps="0")                                                                      # corner posts
    B.add([c(-1, yf, 0), c(1, yf, 0), c(1, yb, 0), c(-1, yb, 0)], [S("black", *q) for q in ((0, 0), (1.6, 0), (1.6, 1), (0, 1))], -Z)
    ys = [-.545, -.40, -.05, .44]; lift = [.035, .10, .135, .10]; zs = [top(y)+h for y, h in zip(ys, lift)]                              # two lids, gently domed
    for s in (-1, 1):
        a, b = sorted((s*.018, s*.875)); q = lambda x, i, d=0: Vector((x, ys[i], zs[i]-d))
        for i in range(3):
            v = [.1+.27*j for j in range(4)]; B.add([q(a, i), q(b, i), q(b, i+1), q(a, i+1)], [S(g, x, y) for x, y in ((0, v[i]), (.86, v[i]), (.86, v[i+1]), (0, v[i+1]))], Z)
            for x, n in ((a, -X), (b, X)): B.add([q(x, i), q(x, i+1), Vector((x, ys[i+1], top(ys[i+1])-.01)), Vector((x, ys[i], top(ys[i])-.01))], [S(g, *w) for w in ((0, 1), (.3, 1), (.3, .7), (0, .7))], n)
            for f in (.27, .73):                                       # pressed ribs along each lid
                x = a+(b-a)*f; 
                if i: B.beam(q(x, i)+Z*.004, q(x, i+1)+Z*.004, (.03, .022), strip=g, caps="01")
        for i, n in ((0, -Y), (3, Y)): B.add([q(a, i), q(b, i), Vector((b, ys[i], top(ys[i])-.01)), Vector((a, ys[i], top(ys[i])-.01))], [S(g, *w) for w in ((0, 1), (.86, 1), (.86, .7), (0, .7))], n)
        B.beam((s*.06, .5, 1.33), (s*.84, .5, 1.33), (.028, .028), strip="steel")                                                       # hinge bar and its lugs
        for x in (.07, .83): B.beam((s*x, .5, 1.2), (s*x, .5, 1.35), (.035, .07), strip=g, caps="1")
        for y in (-.36, .36):
            wheel(B, (s*.66, y, .09), .09, .045); B.beam((s*.66, y, .21), (s*.66, y, .235), (.14, .16), strip="steel", caps="0")
            for d in (-.034, .034): B.beam((s*.66, y+d, .08), (s*.66, y+d, .215), (.06, .012), strip="steel", caps="")
else:
    n = 18; m = "galv"
    B.rev([(.0001, .02), (.235, .02)][::-1], n, strip=m); B.rev([(.236, 0), (.244, .015), (.236, .035), (.236, .085)], n, strip=m);
    B.rev([(.236, .085), (.246, .095), (.238, .11)], n, strip=m); B.rev([(.238, .11), (.252, .63)], n, strip="ribs"); B.rev([(.252, .63), (.262, .64), (.254, .655), (.254, .70)], n, strip=m)
    B.rev([(.254, .70), (.276, .70), (.276, .714), (.263, .724), (.260, .755), (.195, .779), (.185, .788), (.0001, .803)], n, strip=m)   # lid with pressed rings
    B.path([(-.10, 0, .79), (-.082, 0, .845), (-.05, 0, .858), (.05, 0, .858), (.082, 0, .845), (.10, 0, .79)], .035, .012, strip=m)
    for s in (-1, 1):                                                  # drop handles
        x = s*.268; B.beam((s*.25, 0, .60), (s*.272, 0, .60), (.10, .03), strip=m); p = [(x, -.05, .60), (x, -.072, .57), (x, -.06, .53), (x, .06, .53), (x, .072, .57), (x, .05, .60)]
        for a, b in zip(p, p[1:]): B.beam(a, b, (.012, .012), strip=m, caps="", up=X)
part("Body", [weld(B.obj("Body"))])
