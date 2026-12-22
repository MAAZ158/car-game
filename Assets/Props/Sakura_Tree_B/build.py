# Sakura_Tree_B: cherry tree after the photos in "trees/": thick trunk with surface roots, dark spreading limbs, a wide dome of separate blossom
# masses with a ragged outline and an open underside. V1 wide dome, V2 taller, V3 low and spreading. How it is made: ../_Trees/kit.py
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Trees"))
from kit import *

if PAINT:
    a = Art(5, (.96, .72, .81), shadow=(.25, 1, .7)); g = a.g; TW = (.27, .17, .13); PINK = np.array([(1, .72, .81), (1, .64, .76), (1, .82, .88), (.96, .5, .66)])
    def flower(x, y, r):
        a.shade(x, y-.2*r, r*1.1, .16); c = PINK[g.choice(4, p=[.45, .33, .13, .09])]; t = g.rand()*6; sq = g.uniform(.75, 1)
        for i in range(5): an = t+i*2*pi/5; a.blade(x, y, an, r*(sq+(1-sq)*abs(cos(an))), r*.42, c*.93, np.minimum(1, c*1.04), 1.35, .05, .4, .12)
        for i in range(5): an = t+.6+i*2*pi/5; a.blade(x, y, an, r*.34, r*.07, (.78, .28, .45), (.9, .5, .5), 1, 0)
    for a.t in (0, 1):
        pts = a.twig(.5, .0, pi/2+.1*(1-2*a.t), .86, .011, TW, .25*(2*a.t-1)); tips = []
        for i, (x, y, an) in enumerate(pts[1:]):
            for sd in (-1, 1):
                L = (.46-.036*i)*g.uniform(.8, 1.1); q = a.twig(x, y, an+sd*g.uniform(.75, 1.15), L, .007, TW, -sd*.5); tips += [q[4], q[-1]] if L > .2 else [q[-1]]
                if L > .22: q2 = a.twig(*q[4][:2], q[4][2]+sd*g.uniform(.5, .9), L*.5, .005, TW); tips.append(q2[-1])
        tips += [pts[-1], pts[5], pts[3]]
        for x, y, an in sorted(tips, key=lambda t: t[1]):
            for _ in range(g.randint(7, 12)):
                r = .068*sqrt(g.rand()); t = g.rand()*6; fx, fy = x+r*cos(t), y+r*sin(t)
                if abs(fx-.5) < .45*sin(pi*min(1, max(0, fy*.86+.1)))**.6 and fy < .95: flower(fx, fy, g.uniform(.032, .046))      # a rounded spray, not a square one
    a.save("Sakura_B_Leaves.png", (.95, .72, .8))
def f(n):
    r = .5*noise(n, 14, 5, 1)+.3*noise(n, 40, 9, 2)+.2*noise(n, 70, 60, 3); l = (noise(n, 9, 60, 4) > .76)*(noise(n, 6, 9, 5) > .45); return np.clip(1.5*r-.25+.3*l, 0, 1), (.25, .17, .12), (.62, .46, .34), .85+.3*noise(n, 5, 4, 6)
bark("Sakura_B_Bark.png", f)

R = seeded("shape"); V = VARIANT; H = SIZE[2]; RX = SIZE[0]/2-.35; FORK = (2.3, 2.7, 2.1)[V-1]; lean = rad(R.uniform(0, 6), .25)
zs = [0, .25, .6, 1.1, 1.7, FORK, FORK+.5]; k = Skeleton([lean*sin(z*.9)*.5+UP*z for z in zs], [.46, .41, .37, .345, .32, .28, .2], 2.2, .55, 6); k.roots(9, .75, .13)
lv = Leaves(); top = H-FORK-1.2
RING = [((8, .7, .24, 1.4), (6, .55, .58, 1.4), (4, .24, .92, 1.25)), ((7, .68, .2, 1.4), (6, .56, .5, 1.35), (5, .36, .77, 1.25), (2, .1, 1, 1.1)), ((9, .72, .26, 1.5), (6, .44, .68, 1.5), (2, .15, .95, 1.3))][V-1]
pads = []
for n, r, z, p in RING:
    a0 = R.uniform(0, 6)
    for i in range(n): a = a0+2*pi*(i+R.uniform(-.22, .22))/n; q = RX*r*R.uniform(.86, 1.1); pads.append((rad(a, q, FORK+.7+top*(z+R.uniform(-.13, .13))), rad(a), p*R.uniform(.85, 1.12)))
ends = [(k.grow(c-UP*.35, .3, first=4, m=4, kink=.03), c, o, p) for c, o, p in sorted(pads, key=lambda t: t[0].xy.length)]
k.flesh(.05, .62, .45, .2)
for e, c, o, p in ends:
    k.twigs(e, [c+rad(atan2(o.y, o.x)+t, p*.75, R.uniform(-.1, .3)) for t in (-1.3, -.45, .4, 1.25)], .028)
    lv.pad(c, (p*.9, p*.9, p*.72), (47, 43, 48)[V-1], 1.2, 1.15, .42, .3, o, .12, stray=.2)
finish(k, lv, "Blossom", clear=2.45)
