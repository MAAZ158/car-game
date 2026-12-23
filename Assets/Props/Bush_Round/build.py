# Bush_Round: clipped round garden bush on short stems, after "Round clipped bush" in Maaz's bush pictures. How it is made: ../_Bushes/bush.py
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Bushes"))
from bush import *
b = Bush(); c, r = (0, 0, .34), (.6, .6, .68); b.body(c, r, .17)
for p, N in b.around([(c, r)], 210, .2): b.card(p, N, b.R.uniform(.3, .38), CLUSTER, .28)
for p, N in b.around([(c, r)], 120, .24): b.fin(p, N, b.R.uniform(.28, .36))
b.stems(6, Vector((0, 0, .36)), .035, .3); b.finish()
