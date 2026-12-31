# Mountain_Pine (Japanese red pine, akamatsu, as it grows wild on slopes): a long bare trunk with a slight sway, a few dead stubs, and an open irregular crown of
# needle clouds in the upper half. Pictures of Pine_Tree (Textures copied). ../_Trees/kit.py
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Trees"))
from kit import *
R = seeded("mtn"); V = VARIANT; H = SIZE[2]; RX = SIZE[0]/2; ph = R.uniform(0, 6)
bend = lambda z: Vector((.34*sin(z*.33+ph)-.34*sin(ph), .26*sin(z*.27+ph*1.7)-.26*sin(ph*1.7), 0))
zs = [0, .3, .8]+[H*(.1+.86*i/12) for i in range(13)]; k = Skeleton([bend(z)+UP*z for z in zs], [(.40-.33*(z/(H*.96))**.9) for z in zs], 3.4, .4, 7); k.roots(6, .65, .12, .3)
lv = Leaves(few=.3, big=1.65); pads = []; n = (15, 14)[V-1]; Z0 = (.44, .50)[V-1]
for i in range(n):                                                       # golden angle round the trunk; longest in the middle of the crown, gaps by chance
    t = (i+.4)/n; a = i*GOLD+R.gauss(0, .35); prof = (.55+.45*sin(pi*min(1, t*1.25)))*(1-.62*max(0, t-.45)/.55); r = RX*.72*prof*R.uniform(.72, 1.1); z = H*(Z0+(.955-Z0)*t**.92)+R.uniform(-.3, .3); c = bend(z)+rad(a, r, z+r*.16)
    pads.append((c, rad(a), R.uniform(.85, 1.2)*(1.12-.35*t)))
pads.append((bend(H*.95)+UP*H*.955, rad(0), .85))
ends = [(k.grow(c-UP*.2, 0, only=lambda q, z=c.z: q.z < z-.2, first=3, m=5, kink=.05, fall=1.1), c, o, p) for c, o, p in pads]
for i in range(3):                                                       # dead stubs under the crown
    a = i*2.2+1; z = H*(Z0-.05-.07*i); k.grow(bend(z)+rad(a, .9, z+.12), 0, only=lambda q, z=z: q.z < z+.05, first=3, m=3, kink=.05, fall=1)
k.flesh(.07, .4, .4, .2)
for e, c, o, p in ends:
    k.twigs(e, [c+rad(atan2(o.y, o.x)+t, p*.7, R.uniform(-.08, .12)) for t in (-1.8, -.6, .6, 1.8)], .03)
    for t, d, q in ((0, .5, .62), (2.2, .55, .55), (-2.2, .55, .55)):
        lv.pad(c+rad(atan2(o.y, o.x)+t, p*d, R.uniform(-.1, .22)), (p*q, p*q, .42), (30, 32)[V-1], .84, .94, .9, .05, o, 0, 1.5, .3, .8, False, .45, .05)
finish(k, lv, "Needles", clear=4)
