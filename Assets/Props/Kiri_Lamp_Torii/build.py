# Kiri_Lamp_Torii: shrine lantern on a stone block, blue shingle roof with a red scale gable and a gold finial; one stands on each plinth of Kiri_Torii. Front -Y (front and back look the same).
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriTorii"))
from gate import *
gate_sheet(); B, G = Faces(), Faces()
def stone(c, s, taper):                                                # stone pictures on the sides and the top
    block(B, c, s, front="stone", back="stone", skip="tbew", taper=taper); x, y, z = s[0]/2*taper, s[1]/2*taper, c[2]+s[2]/2; B.add([(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)], [pic("stone", a, b) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], Z)
    for e in (-1, 1): x0, x1, y0, y1 = e*s[0]/2, e*s[0]/2*taper, s[1]/2, s[1]/2*taper; z0, z1 = c[2]-s[2]/2, c[2]+s[2]/2; B.add([(x0, -y0, z0), (x0, y0, z0), (x1, y1, z1), (x1, -y1, z1)], [pic("stone", a, b) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], X*e)
stone((0, 0, .06), (1.06, 1.06, .12), .96); stone((0, 0, .38), (.90, .90, .54), .96); stone((0, 0, .71), (1.14, 1.14, .13), .90)
for k in range(4):                                                     # gold waves on the stone
    n = Matrix.Rotation(k*pi/2, 3, 'Z')@-Y; r = Vector((-n.y, n.x, 0)); B.add([n*(.452-.018*(z > .3)*1)+r*x+Z*z for x, z in ((-.30, .20), (.30, .20), (.30, .56), (-.30, .56))], [pic("wave", a, b) for a, b in ((0, .15), (1, .15), (1, 1), (0, 1))], n)
block(B, (0, 0, .83), (.86, .86, .12), "red", skip="b")
for z, h in ((.99, .24), (1.79, .20)): block(B, (0, 0, z), (.62, .62, h), "red", skip="tb")
for x in (-1, 1):
    for y in (-1, 1): B.beam((x*.335, y*.335, .88), (x*.335, y*.335, 1.90), (.12, .12), strip="red", caps="")
panes(B, G, (0, 0), 1.10, 1.70, .285, .285, [("v", .333), ("v", .667), ("h", .5), ("v", .03, .05), ("v", .97, .05), ("h", .04, .05), ("h", .96, .05)], w=.026, post=.03, strip="gold")
block(B, (0, 0, 1.92), (.92, .92, .12), "red"); block(B, (0, 0, 2.02), (1.20, 1.20, .10), "red")
for x in (-1, 1):
    for y in (-1, 1): block(B, (x*.56, y*.56, 1.93), (.13, .13, .14), "gold", skip="t", front="swirl", back="swirl", taper=1.2)
# ---- roof: two shingle slopes that curve up at the corners, thick blue edges in front and behind with a scale gable between them
PR = [(1.06, 2.10, .98), (.60, 2.36, .78), (.09, 2.88, .60)]; K = [-1, -.5, 0, .5, 1]                    # x, z, half depth
Q = lambda s, i, k: Vector((s*PR[i][0], k*PR[i][2], PR[i][1]+(.15, .05, 0)[i]*k*k))
for s in (-1, 1):
    for i in (0, 1):
        for a, b in zip(K, K[1:]): B.add([Q(s, i, a), Q(s, i, b), Q(s, i+1, b), Q(s, i+1, a)], [S("shingle", p.y+s, v, 4) for p, v in ((Q(s, i, a), (.02, .28)[i]), (Q(s, i, b), (.02, .28)[i]), (Q(s, i+1, b), (.28, .62)[i]), (Q(s, i+1, a), (.28, .62)[i]))], Vector((s, 0, 1)))
    d = Z*.10; I = lambda k: Vector((s*.5, k*.72, 2.05))
    for a, b in zip(K, K[1:]):
        p, q = Q(s, 0, a), Q(s, 0, b); B.add([p-d, q-d, q, p], [S("teal", v.y, w) for v, w in ((p, .2), (q, .2), (q, .85), (p, .85))], X*s); B.add([p-d, q-d, I(b), I(a)], [S("red", v.y, w) for v, w in ((p, .1), (q, .1), (q, .9), (p, .9))], -Z)
    for t in (-1, 1):
        pts = [Q(s, 0, t)+Vector((s*.05, t*.02, .01)), Q(s, 1, t)+Vector((0, t*.02, .01)), Vector((0, t*.62, 2.97))]
        for a, b, w0, w1 in zip(pts, pts[1:], (.13, .19), (.19, .20)): B.beam(a, b, (.17, w0), (.17, w1), strip="teal", caps="0")
for t in (-1, 1):
    E_ = [Q(-1, 0, t)-Z*.10, Vector((-.5, t*.72, 2.05)), Vector((.5, t*.72, 2.05)), Q(1, 0, t)-Z*.10, Q(1, 1, t), Q(1, 2, t), Q(-1, 2, t), Q(-1, 1, t)]; B.add([p-Y*t*.03 for p in E_], [pic("scales", .5+p.x*.46, (p.z-2.0)*1.1) for p in E_], Y*t)
B.beam((0, -.68, 2.93), (0, .68, 2.93), (.24, .16), strip="teal", caps="01")
B.rev([(.20, 2.96), (.25, 3.05), (.13, 3.12), (.18, 3.20), (.07, 3.29), (.10, 3.38), (.045, 3.45), (.012, 3.62)], 8, strip="gold", uv=lambda a, z: S("gold", a*1.2, .15+.7*(z-2.96)/.66))
G.wire((-.285, -.285, 1.70), (0, 0, 1.72)); finish(B, G)
