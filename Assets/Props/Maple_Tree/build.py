# Maple_Tree (momiji) after the photos in "trees/": short twisting olive-grey trunk that forks low, flat drooping tiers of star-shaped leaves with
# gaps between them. V1 broad cone, V2 low and wide, V3 taller. Colour versions red, orange and green. How it is made: ../_Trees/kit.py
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Trees"))
from kit import *

TONES = {"": [(.93, .15, .13), (.98, .24, .17), (.8, .08, .11), (1, .38, .22)], "_Orange": [(.93, .45, .1), (.97, .58, .16), (.85, .3, .08), (.98, .7, .25)],
         "_Green": [(.36, .55, .15), (.45, .64, .2), (.27, .45, .13), (.57, .72, .27)]}
if PAINT:
    for ver, C in TONES.items():                                       # the same leaves in every version, only the colours differ
        a = Art(9, C[0]); g = a.g; TW = (.3, .2, .15)
        def leaf(x, y, an, r):
            a.shade(x, y-.15*r, r*.8, .3); c = np.array(C[g.choice(4, p=[.4, .3, .18, .12])])
            for t, l in ((2.15, .42), (-2.15, .42), (1.35, .74), (-1.35, .74), (.65, .94), (-.65, .94), (0, 1.08)): a.blade(x, y, an+t, r*l, r*.17, c*.88, np.minimum(1, c*1.1), .85, .14, .4)
        for a.t in (0, 1):
            pts = a.twig(.5, 0, pi/2+.08*(1-2*a.t), .84, .009, TW, .3*(2*a.t-1)); spots = [(*pts[-1], 0)]
            for i, (x, y, an) in enumerate(pts[1:]):
                for sd in (-1, 1):
                    L = (.43-.035*i)*g.uniform(.8, 1.1); q = a.twig(x, y, an+sd*g.uniform(.7, 1.1), L, .005, TW, -sd*.4)
                    spots += [(*q[-1], 0), (*q[5], sd*.7), (*q[3], -sd*.8)]+([(*q[6], -sd*.9)] if L > .25 else [])
            for x, y, an, da in sorted(spots, key=lambda t: t[1]+g.uniform(-.1, .1)):
                if abs(x-.5) < .43 and y < .9: leaf(x, y, an+da+g.normal(0, .25), g.uniform(.075, .105))
        a.save("Maple_Leaves%s.png" % ver, (.8, .68, .74) if not ver else (.74, .68, .62), not ver)
def f(n):
    r = .4*noise(n, 10, 4, 1)+.35*noise(n, 26, 14, 2)+.25*noise(n, 60, 50, 3); return np.clip(1.7*r-.35, 0, 1), (.24, .21, .15), (.6, .55, .43), .82+.36*noise(n, 5, 6, 6)
bark("Maple_Bark.png", f)

R = seeded("shape"); V = VARIANT; H = SIZE[2]; RX = SIZE[0]/2-.6; FORK = (1.7, 1.5, 2.1)[V-1]; ph = R.uniform(0, 6); tw = lambda z: rad(ph+z*1.9, .21*min(1, z))
zs = [0, .2, .5, .9, FORK*.75, FORK, FORK+.5, FORK+1.1, FORK+1.8]; k = Skeleton([tw(z)+UP*z for z in zs], [.42, .37, .32, .285, .265, .25, .2, .155, .11], FORK, .75, 5); k.roots(8, .7, .14, .32)
lv = Leaves()
RING = [((5, .7, .39, 1.35), (6, .68, .57, 1.4), (5, .46, .75, 1.3), (3, .18, .92, 1.15)), ((6, .7, .44, 1.6), (6, .56, .63, 1.55), (4, .27, .86, 1.45)), ((5, .7, .36, 1.25), (6, .66, .49, 1.3), (5, .52, .65, 1.25), (4, .32, .8, 1.15), (2, .1, .93, 1.))][V-1]
pads = []
for n, r, z, p in RING:
    a0 = R.uniform(0, 6)
    for i in range(n): a = a0+2*pi*(i+R.uniform(-.2, .2))/n; pads.append((rad(a, RX*r*R.uniform(.84, 1.12), H*(z+R.uniform(-.045, .045))), rad(a), p*R.uniform(.85, 1.15)))
ends = [(k.grow(c-UP*.12, .3, first=5, m=4, kink=.04), c, o, p) for c, o, p in sorted(pads, key=lambda t: t[0].xy.length)]
k.flesh(.055, .55, .4, .17)
for e, c, o, p in ends:
    k.twigs(e, [c+rad(atan2(o.y, o.x)+t, p*.8, -.05-.25*cos(t)) for t in (-1.2, -.4, .45, 1.2)], .022)
    lv.pad(c, (p*1.1, p*.95, .38), (44, 50, 40)[V-1], 1.15, 1.15, .2, .45, o, .28, 1.5, .22, .3)
finish(k, lv, clear=2.1)
