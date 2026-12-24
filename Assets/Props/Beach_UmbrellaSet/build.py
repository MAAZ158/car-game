# Beach umbrella with two sun loungers and a small table, after Maaz's picture. One mesh, colours are versions of the sheet. Metres, feet of the loungers (sea side) to -Y.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Beach"))
from beach import *
WH, ST = (.92, .91, .87), (.66, .67, .68)
def row(u, seat, band): return {**{"u%d" % i: u[i % len(u)] for i in range(6)}, "seam": WH, "pole": WH, "steel": ST, "seat": seat, "gap": tuple(.35*c for c in seat), "bar": band, "table": (.86, .82, .76)}
sheets({"": row([(.85, .13, .16), (.08, .34, .26), (.25, .74, .22), (.93, .42, .12), (.80, .72, .16), (.86, .22, .42)], (.05, .20, .62), (.95, .68, .10)),
        "_Red": row([(.83, .09, .08), WH], (.80, .09, .08), WH), "_Turquoise": row([(.05, .60, .62), WH], (.05, .55, .58), WH), "_Pink": row([(.94, .40, .60), (.98, .82, .35)], (.90, .32, .54), (.98, .82, .35))}, stripes=("seat", "gap", "bar"))
U, C = Faces(), Faces()
# umbrella: twelve panels, white seam round the edge, hanging flap; leans to one side like in the picture
A = Vector((0, .20, 2.32)); M = Matrix.Rotation(radians(17), 3, 'Y')@Matrix.Rotation(radians(7), 3, 'X'); T = lambda r, i, z: A+M@Vector((r*cos(2*pi*i/12), r*sin(2*pi*i/12), z))
RR = ((0, .30), (.75, .20), (1.36, -.08))
for i in range(12):
    s = "u%d" % (i % 6); mid = T(1, i+.5, 0)-A
    for (r0, z0), (r1, z1) in zip(RR, RR[1:]):
        q = [T(r0, i, z0), T(r1, i, z1), T(r1, i+1, z1), T(r0, i+1, z0)]; q = q[:3] if r0 == 0 else q; uv = [S(s, r, b) for r, b in ((r0, .1), (r1, .1), (r1, .9), (r0, .9))][:len(q)]
        U.add(q, uv, M@Z); U.add([p-M@Z*.012 for p in q], uv, -(M@Z))
    e, f = (1.36, -.08), (1.375, -.105); g = (1.36, -.27)
    U.add([T(e[0], i, e[1]), T(e[0], i+1, e[1]), T(f[0], i+1, f[1]), T(f[0], i, f[1])], [S("seam", 0, .2), S("seam", .5, .2), S("seam", .5, .8), S("seam", 0, .8)], mid)
    flap = [T(f[0], i, f[1]), T(f[0], i+1, f[1]), T(g[0], i+.85, g[1]), T(g[0], i+.15, g[1])]; uv = [S(s, 0, .1), S(s, .6, .1), S(s, .5, .9), S(s, .1, .9)]
    U.add(flap, uv, mid); U.add([p-mid.normalized()*.012 for p in flap], uv, -mid)
    if i % 2 == 0: U.beam(T(.02, i, -.14), T(.80, i, .165), (.016, .016), strip="pole", caps="")
top = A+M@Vector((0, 0, .36)); U.beam(A-Z*.02, top, (.045, .045), strip="pole"); U.beam((A.x, A.y, 0), A+Z*.02, (.055, .055), strip="pole", caps="")
U.beam(A+M@Vector((0, 0, -.18)), A+M@Vector((0, 0, -.10)), (.09, .09), strip="pole")
# loungers: steel frame, striped cloth, back raised
def lounger(cx):
    w = .30; ang = radians(48); hip = Vector((cx, .28, .36)); foot = Vector((cx, -.95, .33)); head = hip+Vector((0, .78*cos(ang), .78*sin(ang))); W = X*w
    for p, q, b0, b1 in ((foot, hip, 0, .60), (hip, head, .60, 1)):
        n = (q-p).cross(X).normalized(); n = n if n.z > 0 else -n
        for o, m in ((.012, n), (-.012, -n)): C.add([p-W+n*o, p+W+n*o, q+W+n*o, q-W+n*o], [cloth(0, b0), cloth(1, b0), cloth(1, b1), cloth(0, b1)], m)
    for s in (-1, 1):
        e = X*(s*(w+.015)); C.beam(foot+e, hip+e, (.032, .032), strip="steel"); C.beam(hip+e, head+e, (.032, .032), strip="steel")
        C.beam((cx+s*(w+.015), -.72, .345), (cx+s*(w+.015), -.80, 0), (.03, .03), strip="steel", caps=""); C.beam((cx+s*(w+.015), .10, .36), (cx+s*(w+.015), .52, 0), (.03, .03), strip="steel", caps="")
        o = X*(s*(w+.045)); arm = [Vector((cx, -.16, .33)), Vector((cx, -.10, .58)), Vector((cx, .47, .60))]; C.beam(arm[0]+o, arm[1]+o, (.028, .028), strip="steel", caps=""); C.beam(arm[1]+o, arm[2]+o, (.05, .025), strip="bar")
    for p in (foot, head): C.beam(p-W, p+W, (.03, .03), strip="steel", caps="")
    for y in (-.795, .505): C.beam((cx-w, y, .03), (cx+w, y, .03), (.03, .03), strip="steel", caps="")
lounger(-.86); lounger(.86)
slab(C, (0, -.12, .44), (.46, .46, .04), "table")
for x in (-1, 1):
    for y in (-1, 1): C.beam((x*.20, -.12+y*.20, 0), (x*.17, -.12+y*.17, .43), (.045, .045), strip="table", caps="")
weld("Umbrella", U); weld("Chairs", C)
