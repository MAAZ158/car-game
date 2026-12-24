# Japanese traffic light after Maaz's sheet: pole at the kerb, arm over the lanes to +X, lamps green, yellow, red from the pole outwards, walking light, push button, street name. Seen by drivers from -Y.
# Every lamp is its own part, so a script can switch them: Green, Yellow, Red, Walk, DontWalk.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Street"))
from street import *
sheet(); P_, B = Faces(), Faces(); G, Ye, R, Wk, Dw = (Faces() for _ in range(5)); HT, r = 6.16, .10
P_.rev([(r+.012, 0), (r, 1.0), (r*.86, HT)], 10, (0, 0), "steel", cap1=True, uv=lambda a, z: S("steel", z*1.1+a*.4, .1+.8*a))
arm, cx, y0 = 4.98, 2.34, -.10                                         # height of the arm, middle of the head
B.beam((.05, 0, arm), (2.7, 0, arm), (.07, .07), strip="steel"); B.beam((.05, 0, arm+.62), (cx, 0, arm+.10), (.022, .022), strip="steel", caps="")
pts = [(.06, 0, arm-.55), (.30, 0, arm-.50), (.52, 0, arm-.28), (.68, 0, arm-.02)]
for a, b in zip(pts, pts[1:]): B.beam(a, b, (.05, .05), strip="steel", caps="")
for z in (arm, arm-.55, arm+.62): B.rev([(r+.03, z-.06), (r+.03, z+.06)], 10, (0, 0), "steel", cap0=True, cap1=True)
# head: long rounded box, three lamps under hoods
w, h = .46, .23; out = [(cx+w*s+h*cos(a+s*0+k*pi/6), arm+h*sin(a+k*pi/6)) for s, a in ((1, -pi/2), (-1, pi/2)) for k in range(7)]
prism(B, out, y0-.10, y0+.12, "head")
for i, F in enumerate((G, Ye, R)):
    x, q = cx+(i-1)*.44, .155; f = y0-.10; disc(B, (x, f-.006, arm), X, Z, q+.025, -Y, 14, "dark"); disc(F, (x, f-.014, arm), X, Z, q, -Y, 14)
    A = [radians(-20+k*220/8) for k in range(9)]                       # hood: open below, longer on top
    for a, b in zip(A, A[1:]):
        o = lambda t, k: Vector((x+(q+.03)*cos(t), f-(.10+.16*max(0, sin(t)))*k, arm+(q+.03)*sin(t))); m = Vector((cos((a+b)/2), 0, sin((a+b)/2))); e = [o(a, 0), o(b, 0), o(b, 1), o(a, 1)]
        B.add(e, [S("head", i_, j_) for i_, j_ in ((0, .3), (.1, .3), (.1, .7), (0, .7))], m); B.add([p-m*.008 for p in e], [S("dark", i_, j_) for i_, j_ in ((0, .3), (.1, .3), (.1, .7), (0, .7))], -m)
slab(B, (cx, y0+.02, arm-.44), (.70, .03, .27), "head"); face(B, (cx, y0+.003, arm-.44), X, Z, .68, .255, -Y, "name"); face(B, (cx, y0+.037, arm-.44), -X, Z, .68, .255, Y, "name")
for s in (-.24, .24): B.beam((cx+s, y0+.02, arm-.32), (cx+s, y0+.02, arm-.15), (.03, .03), strip="steel", caps="")
# walking light on two brackets, black faces, glowing figures
px, pz = .40, 2.86
for z in (pz+.30, pz-.30): B.beam((.05, 0, z), (px+.02, 0, z), (.04, .04), strip="steel", caps="")
slab(B, (px, 0, pz), (.38, .20, .74), "dark")
for z in (pz+.18, pz-.18): slab(B, (px, -.13, z+.165), (.34, .10, .02), "dark"); [slab(B, (px+s*.165, -.12, z), (.02, .06, .32), "dark", skip="") for s in (-1, 1)]
def man(F, z, walk):
    y = -.106; q = lambda P: F.add([(px+a*.30, y, z+b*.30) for a, b in P], [(0, 0)]*len(P), -Y)
    q([(.07*cos(k*pi/4), .330+.075*sin(k*pi/4)) for k in range(8)])
    if walk: q([(-.08, -.04), (.08, -.04), (.08, .29), (-.08, .29)]); q([(-.08, -.04), (0, -.04), (-.13, -.42), (-.22, -.40)]); q([(0, -.04), (.08, -.04), (.22, -.40), (.12, -.42)]); q([(-.08, .29), (-.08, .19), (-.24, .02), (-.27, .09)]); q([(.08, .29), (.08, .19), (.24, .02), (.27, .09)])
    else: q([(-.09, -.06), (.09, -.06), (.09, .29), (-.09, .29)]); q([(-.09, -.06), (-.01, -.06), (-.01, -.43), (-.09, -.43)]); q([(.01, -.06), (.09, -.06), (.09, -.43), (.01, -.43)]); [q([(s*.105, .28), (s*.105, -.05), (s*.165, -.05), (s*.165, .26)]) for s in (-1, 1)]; q([(-.165, .26), (-.09, .20), (-.09, .29), (-.105, .28)]); q([(.165, .26), (.09, .20), (.09, .29), (.105, .28)])
man(Dw, pz+.18, False); man(Wk, pz-.18, True)
# push button
slab(B, (0, -.15, 1.22), (.17, .13, .26), "white", skip="y"); face(B, (0, -.216, 1.22), X, Z, .17, .26, -Y, "button")
for n, F in (("Pole", P_), ("Arm", B), ("Green", G), ("Yellow", Ye), ("Red", R), ("Walk", Wk), ("DontWalk", Dw)): weld(n, F)
