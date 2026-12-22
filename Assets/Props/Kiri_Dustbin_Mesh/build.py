# Kiri_Dustbin_Mesh: small open bin of see-through wire mesh with a dark green frame, some rubbish inside and a sign with a picture (no words).
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriStreet"))
from street import *
street_sheet(); B, M = Faces(), Faces(); n = 10
def wire(u, v):                                                        # diamond mesh, 4 x 4 diamonds a tile
    a, b = (u*4+v*4) % 1, (u*4-v*4) % 1; d = np.minimum(np.minimum(a, 1-a), np.minimum(b, 1-b)); on = np.clip((.115-d)*30, 0, 1)
    return np.dstack([np.full(u.shape, .045), np.full(u.shape, .12), np.full(u.shape, .09), on, on*(1-d*4)])
texture("Kiri_Wire_Mesh.png", 256, wire)
prof = [(.215, .03), (.225, .25), (.245, .55), (.275, .77)]; P = lambda i, j, d=0: Vector(((prof[i][0]+d)*cos(2*pi*j/n), (prof[i][0]+d)*sin(2*pi*j/n), prof[i][1]))
for i in range(3):
    for j in range(n): M.add([P(i, j), P(i, j+1), P(i+1, j+1), P(i+1, j)], [(a*1.0, b/.15) for a, b in ((j, prof[i][1]), (j+1, prof[i][1]), (j+1, prof[i+1][1]), (j, prof[i+1][1]))], P(i, j+.5)-Z*P(i, 0).z)
    for j in range(0, n, 2): B.beam(P(i, j, .004), P(i+1, j, .004), (.026, .01), strip="darkgreen", caps="", up=P(i, j)-Z*P(i, j).z)
ring(B, .20, .226, 0, .035, n, "darkgreen"); ring(B, .218, .236, .25, .28, n, "darkgreen"); ring(B, .262, .288, .755, .785, n, "darkgreen")
B.rev([(.0001, .03), (.21, .03)], n, strip="darkgreen"); r = seeded("litter")
B.rev([(.20, .03), (.212, .24), (.17, .30), (.0001, .33)], 9, strip="porcelain")                   # a full bag, with paper and packets on top
for k in range(7):
    a, d, w = r.uniform(0, 6.3), r.uniform(.02, .11), r.uniform(.06, .1); p = Vector((d*cos(a), d*sin(a), .30+.012*k)); B.beam(p, p+Vector((r.uniform(-.09, .09), r.uniform(-.09, .09), r.uniform(.03, .08))), (w, .04), (w*.8, .03), strip=("porcelain", "green", "grey")[k % 3])
q = lambda x, z, d=0: Vector((x, -(.232+(z-.4)*.13)-.011-d, z))         # sign: white plate, a paper-in-the-bin picture
B.beam(q(0, .44), q(0, .745), (.17, .012), strip="porcelain", up=-Y)
def pic(pts, s="darkgreen"): B.add([q(x, z, .009) for x, z in pts], [S(s, x, .5) for x, z in pts], -Y)
pic([(-.035, .50), (.035, .50), (.05, .60), (-.05, .60)]); pic([(-.012, .655), (.02, .645), (.03, .68), (-.002, .69)])
part("Body", [weld(B.obj("Body"))]); part("Mesh", [weld(M.obj("Mesh"))])
