# Bush_Wild: untrimmed roadside bushes, V1 low and wide, V2 tall and leaning, after "Wild bush A" and "B" in Maaz's bush pictures. How it is made: ../_Bushes/bush.py
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Bushes"))
from bush import *
b = Bush()
B = [[((0, 0, .42), (.62, .55, .38)), ((-.55, .08, .33), (.45, .42, .27)), ((.55, -.06, .34), (.45, .44, .25)), ((-.12, .4, .32), (.42, .32, .24)), ((.1, -.4, .32), (.42, .32, .24))],
     [((-.08, 0, .55), (.44, .34, .3)), ((.02, .02, .88), (.36, .28, .32)), ((.2, 0, 1.2), (.25, .2, .26)), ((.38, 0, 1.45), (.14, .12, .16))]][VARIANT-1]
zmin = (.15, .32)[VARIANT-1]; axis = Vector(((0, 0, 0), (.5, 0, .87))[VARIANT-1])
for c, r in B: b.body(c, r, zmin, .8, 6, 4)
for p, N in b.around(B, (190, 170)[VARIANT-1], zmin+.04): b.card(p, N, b.R.uniform(.36, .46), CLUSTER, .4)
for p, N in b.around(B, (170, 170)[VARIANT-1], zmin+.04):
    out = Vector((p.x, p.y, 0)); out = out.normalized() if out.length > .05 else N; t = out*(1, .45)[VARIANT-1]+UP*(.55, .5)[VARIANT-1]+axis*.5; t = t-N*t.dot(N); d = t.normalized()+N*max(.1, b.R.gauss(.75, .3)); L = b.R.uniform(.36, .5)*(1.35 if b.R.random() < .14 else 1)
    b.spray(p-N*.06-d.normalized()*L*.2, d, N, L, L*.85)
b.stems(7, Vector(((0, 0, .34), (-.03, 0, .5))[VARIANT-1]), .032, (.4, .2)[VARIANT-1]); b.finish()
