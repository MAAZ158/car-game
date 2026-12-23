# Bush_Azalea: low azalea (tsutsuji) with pink flower clusters, V1 round, V2 wider and lower, after "Azalea" in Maaz's bush pictures. How it is made: ../_Bushes/bush.py
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Bushes"))
from bush import *
b = Bush(); B = [[((0, 0, .34), (.74, .74, .66))], [((-.4, .05, .33), (.72, .7, .62)), ((.5, -.05, .3), (.62, .62, .5))]][VARIANT-1]
for c, r in B: b.body(c, r, .17)
for p, N in b.around(B, (190, 270)[VARIANT-1], .2): b.card(p, N, b.R.uniform(.32, .4), CLUSTER, .28)
for p, N in b.around(B, (90, 130)[VARIANT-1], .24): b.fin(p, N, b.R.uniform(.3, .38))
for p, N in b.around(B, (135, 185)[VARIANT-1], .22): b.bloom(p+N*.02, N, b.R.uniform(.2, .28))
for c, r in B: b.stems(5, Vector((c[0]*.8, c[1], .36)), .035, .34)
b.finish()
