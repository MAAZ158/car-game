# Sakura_Cloud: the cherry tree of the sakura forests (shape of Sakura_Tree_B), its blossom in round clusters whose twigs point all ways instead of lying like roof tiles.
# V1 wide dome, V2 taller, V3 low and spreading. Pictures: Sakura_Blossom and the bark of Sakura_Tree_B. How it is made: ../_Trees/kit.py
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Trees"))
from kit import *

R = seeded("shape"); V = VARIANT; H = SIZE[2]; RX = SIZE[0]/2-.35; FORK = (2.3, 2.7, 2.1)[V-1]; lean = rad(R.uniform(0, 6), .25)
zs = [0, .25, .6, 1.1, 1.7, FORK, FORK+.5]; k = Skeleton([lean*sin(z*.9)*.5+UP*z for z in zs], [.46, .41, .37, .345, .32, .28, .2], 2.2, .55, 6); k.roots(9, .75, .13)
lv = Leaves(.56, 1.32); lv.tumble = .8; top = H-FORK-1.2
RING = [((8, .7, .24, 1.4), (6, .55, .58, 1.4), (4, .24, .92, 1.25)), ((7, .68, .2, 1.4), (6, .56, .5, 1.35), (5, .36, .77, 1.25), (2, .1, 1, 1.1)), ((9, .72, .26, 1.5), (6, .44, .68, 1.5), (2, .15, .95, 1.3))][V-1]
pads = []
for n, r, z, p in RING:
    a0 = R.uniform(0, 6)
    for i in range(n): a = a0+2*pi*(i+R.uniform(-.22, .22))/n; q = RX*r*R.uniform(.86, 1.1); pads.append((rad(a, q, FORK+.7+top*(z+R.uniform(-.13, .13))), rad(a), p*R.uniform(.85, 1.12)))
ends = [(k.grow(c-UP*.35, .3, first=4, m=4, kink=.03), c, o, p) for c, o, p in sorted(pads, key=lambda t: t[0].xy.length)]
k.flesh(.05, .62, .45, .2)
for e, c, o, p in ends:
    k.twigs(e, [c+rad(atan2(o.y, o.x)+t, p*.75, R.uniform(-.1, .3)) for t in (-1.3, -.45, .4, 1.25)], .028)
    lv.pad(c, (p*.9, p*.9, p*.72), (66, 60, 67)[V-1], .98, .98, .42, .3, o, .12, stray=.2)
finish(k, lv, "Blossom", clear=2.45)
