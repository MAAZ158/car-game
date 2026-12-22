# Pine_Tree (Japanese black pine, kuromatsu) after the photos in "trees/": thick S-bent trunk with plated bark and spread roots, a few level
# branches, each with its own flat pad of upright needle tufts. V1 the photo's S bend, V2 leaning, V3 taller and straighter. ../_Trees/kit.py
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Trees"))
from kit import *

if PAINT:
    a = Art(4, (.38, .5, .16)); g = a.g; C = np.array([(.42, .55, .17), (.52, .65, .24), (.31, .45, .13), (.62, .72, .32)])
    def tuft(x, y, an, r, n, fan):
        a.shade(x+.4*r*cos(an), y+.4*r*sin(an), r*.6, .4)
        for i in range(n):
            t = g.uniform(-1, 1); c = C[g.choice(4, p=[.4, .28, .2, .12])]*(.75+.25*(i/n)); a.blade(x, y, an+fan*t, r*(1-.22*abs(t))*g.uniform(.72, 1.05), r*.021+.0012, c*.72, np.minimum(1, c*1.15), .75, .05, .3)
        a.blade(x-.02*cos(an), y-.02*sin(an), an, r*.3, .013, (.5, .34, .2), (.62, .47, .28), 1, 0)
    TW = (.36, .24, .16)
    a.t = 0; a.twig(.5, 0, pi/2, .3, .016, TW)
    for x, y, an, r in ((.42, .2, 2.5, .4), (.58, .2, .64, .4), (.45, .28, 2.0, .5), (.55, .28, 1.14, .5), (.5, .3, pi/2, .64)): tuft(x, y, an, r, 125, .85)
    a.t = 1; q = a.twig(.5, 0, pi/2, .5, .016, TW)
    for sd in (-1, 1): a.twig(.5, .1, pi/2+sd*.9, .28, .01, TW)
    for x, y, an, r in ((.29, .26, 2.6, .27), (.71, .26, .54, .27), (.3, .3, 1.9, .38), (.7, .3, 1.24, .38), (.5, .36, 2.1, .4), (.5, .36, 1.04, .4), (.5, .45, pi/2, .5)): tuft(x, y, an, r, 105, .9)
    a.save("Pine_Needles.png", (.6, .62, .6))
def f(n):
    d, t = plates(n, 9, 4, 3, .05); d = np.clip(d*2.2, 0, 1)**.6; return np.clip(d*(.6+.4*noise(n, 44, 9, 4)), 0, 1), (.2, .13, .09), (.66, .45, .31), .78+.4*t
bark("Pine_Bark.png", f)

R = seeded("shape"); V = VARIANT; H = SIZE[2]
P0 = [[(0, 0, 0), (.05, 0, .3), (.02, 0, .8), (-.25, .03, 1.5), (-.55, .05, 2.3), (-.4, 0, 3.1), (.25, -.05, 3.9), (.65, -.05, 4.7), (.45, 0, 5.5), (-.1, .05, 6.2), (-.1, .05, 6.9), (.15, 0, 7.5)],
      [(0, 0, 0), (.08, 0, .3), (.25, 0, .8), (.65, .05, 1.5), (1.1, .1, 2.2), (1.35, .05, 2.9), (1.2, -.1, 3.6), (.8, -.1, 4.3), (.65, 0, 5.), (.95, .1, 5.6), (1.2, .1, 6.2)],
      [(0, 0, 0), (0, .03, .3), (.05, 0, .9), (.2, -.05, 1.8), (.25, -.05, 2.8), (.05, .05, 3.8), (-.2, .1, 4.8), (-.2, .05, 5.8), (.05, -.05, 6.8), (.2, 0, 7.7), (.1, 0, 8.6), (0, 0, 9.3)]][V-1]
n = len(P0); k = Skeleton(P0, [(.52-.43*(i/(n-1))**.9) if i else .58 for i in range(n)], (2.4, 1.6, 2.9)[V-1], .55, 6); k.roots(7, .7, .16, .4)
PADS = [[(180, 2.2, 3.6, 1.35), (5, 1.9, 3.3, 1.25), (95, 1.7, 4.1, 1.15), (212, 1.9, 4.6, 1.2), (12, 2.1, 5.2, 1.3), (165, 2., 5.5, 1.3), (340, 1.3, 6.2, 1.1), (60, 1.4, 6.3, 1.1), (25, 1.2, 7.0, 1.15), (190, 1., 7.2, 1.1), (80, .15, 7.8, 1.1)],
        [(185, 2.4, 3.7, 1.35), (0, 2.4, 3.2, 1.35), (80, 1.9, 3.9, 1.3), (275, 2., 3.6, 1.3), (20, 1.9, 4.8, 1.3), (200, 2., 5.0, 1.3), (110, 1.4, 5.4, 1.15), (300, 1.4, 5.5, 1.15), (0, .9, 6.3, 1.25), (180, .7, 6.5, 1.1)],
        [(0, 2.2, 4.0, 1.3), (175, 2.1, 4.4, 1.3), (95, 1.8, 4.9, 1.2), (265, 1.9, 5.2, 1.25), (20, 2., 6.1, 1.25), (200, 1.9, 6.5, 1.25), (110, 1.5, 7.1, 1.1), (320, 1.5, 7.4, 1.15), (180, 1.1, 8.3, 1.1), (10, .9, 8.7, 1.1), (90, .1, 9.5, 1.05)]][V-1]
def axis(z):
    i = next((i for i in range(n-1) if P0[i+1][2] >= z), n-2); a, b = Vector(P0[i]), Vector(P0[i+1]); return a.lerp(b, min(1, (z-a.z)/(b.z-a.z)))
lv = Leaves(few=.3, big=1.65); pads = []
for a, r, z, p in PADS: a = radians(a+R.uniform(-12, 12)); c = axis(z-.4); pads.append((Vector((c.x, c.y, 0))+rad(a, .86*r*R.uniform(.93, 1.08), z), rad(a), p))
ends = [(k.grow(c-UP*.2, 0, only=lambda q, z=c.z: q.z < z+.1, first=3, m=5, kink=.03, fall=1.2), c, o, p) for c, o, p in pads]
k.flesh(.11, .5, .4, .2)
for e, c, o, p in ends:
    k.twigs(e, [c+rad(atan2(o.y, o.x)+t, p*.7, R.uniform(-.08, .1)) for t in (-2., -1.15, -.4, .4, 1.15, 2.)], .034)
    for t, d, q in ((0, .52, .62), (2.2, .58, .56), (-2.2, .58, .56), (3.1, .1, .6)):      # each pad = four low bumps, so its outline is lumpy
        lv.pad(c+rad(atan2(o.y, o.x)+t, p*d, R.uniform(-.1, .2)+.12*(d < .2)), (p*q, p*q, .4), 33, .82, .92, .95, 0, o, 0, 1.5, .3, .9, False, .45, .05)
finish(k, lv, "Needles", clear=2.5)
