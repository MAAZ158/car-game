# Zelkova_Tree (keyaki) after the photos in "trees/": slim pale trunk, many steep limbs fanning up, an airy upright crown of fine leafy twigs.
# V1 the photo's oval, V2 vase shape (wider at the top, the classic street keyaki), V3 slim. How it is made: ../_Trees/kit.py
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Trees"))
from kit import *

if PAINT:
    a = Art(6, (.54, .65, .2)); g = a.g; TW = (.4, .33, .22); C = np.array([(.55, .66, .2), (.65, .75, .27), (.43, .55, .16), (.75, .82, .36)])
    def leafy(q, step=1):
        for i, (x, y, an) in enumerate(q[1::step]):
            for sd in (-1, 1):
                c = C[g.choice(4, p=[.4, .3, .18, .12])]; t = an+sd*g.uniform(.55, 1.1); r = g.uniform(.045, .065)
                if abs(x-.5) < .43 and y < .92: a.shade(x+r*.5*cos(t), y+r*.5*sin(t)-.008, r*.5, .28); a.blade(x, y, t, r, r*.27, c*.86, np.minimum(1, c*1.1), .8, .16, .4)
    for a.t in (0, 1):
        pts = a.twig(.5, 0, pi/2+.1*(1-2*a.t), .9, .009, TW, .3*(2*a.t-1), 10); todo = []
        for i, (x, y, an) in enumerate(pts[1:]):
            sd = 1-2*((i+a.t) % 2); L = (.62-.045*i)*g.uniform(.7, 1.1); q = a.twig(x, y, an+sd*g.uniform(.5, .8), L, .006, TW, -sd*.35, 10); todo.append(q)      # one twig at a time, left and right: gaps between them
            for j, s2 in ((3, sd), (5, -sd), (7, sd)): todo.append(a.twig(*q[j][:2], q[j][2]+s2*.7, L*.36, .004, TW, 0, 5))
        for q in sorted(todo, key=lambda q: q[0][1]): leafy(q)
        leafy(pts[4:])
    a.save("Zelkova_Leaves.png", (.64, .68, .6))
def f(n):
    d, t = plates(n, 9, 9, 5, .05); r = .55*noise(n, 18, 5, 1)+.45*noise(n, 50, 30, 2); return np.clip(1.3*r-.1-.25*(t > .8), 0, 1), (.32, .27, .21), (.66, .6, .5), .86+.26*t*np.clip(d*2, 0, 1)
bark("Zelkova_Bark.png", f)

R = seeded("shape"); V = VARIANT; H = SIZE[2]; RX = SIZE[0]/2-.6; FORK = (2.7, 2.9, 2.9)[V-1]; B0 = FORK+.9
zs = [0, .25, .7, 1.4, 2.1, FORK, FORK+.7, FORK+1.6, FORK+2.8]; k = Skeleton([rad(z*.7, .07*sin(z*.8))+UP*z for z in zs], [.36, .31, .285, .27, .26, .25, .19, .13, .08], 2.5, .35, 5); k.roots(6, .3, .1, .25)
wide = [lambda t: (4*t*(1-t))**.42*(1.04-.12*t), lambda t: .42+.62*t**.6 if t < .72 else 1.02*sqrt(max(0, 1-((t-.72)/.34)**2)), lambda t: (4*t*(1-t))**.45][V-1]
lv = Leaves(few=.42, big=1.5); pads = []; N = (24, 25, 22)[V-1]
for i in range(N):
    t = .06+.9*(i+.5)/N; a = i*GOLD+R.uniform(-.3, .3); inner = i % 5 == 4; w = RX*wide(t)*(.38 if inner else R.uniform(.68, .82)); z = B0+(H-B0-.6)*t
    pads.append((rad(a, w, z), rad(a), R.uniform(.95, 1.2)))
ends = [(k.grow(c-UP*.4, .55, first=5, m=4, kink=.03, fall=2.5), c, o, p) for c, o, p in pads]
k.flesh(.042, .58, .4, .15)
for e, c, o, p in ends:
    k.twigs(e, [c+rad(atan2(o.y, o.x)+t, p*.7, .3) for t in (-1.2, 0, 1.2)], .022)
    lv.pad(c, (p, p, p*1.05), 36, 1.55, 1.35, .75, .25, o, 0, 2.0, .12, .5, comb=.7, stray=.2)
finish(k, lv, clear=2.8)
