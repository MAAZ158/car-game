# Cedar_Tree (Japanese cedar, sugi) after the photos in "trees/": tall straight red-brown trunk, bare at the bottom with spread roots, long level
# branches in loose tiers of dark drooping foliage with the trunk showing between them. V1 the photo's broad shape, V2 slimmer and taller for forests. ../_Trees/kit.py
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Trees"))
from kit import *

if PAINT:
    a = Art(8, (.36, .45, .15)); g = a.g; TW = (.36, .24, .15); C = np.array([(.35, .45, .15), (.43, .52, .19), (.26, .36, .12), (.52, .59, .25)])
    def frond(x, y, an, L, w):
        """a twig hidden under short scale-like leaves: a rope with a rounded tip"""
        a.shade(x+L*.5*cos(an), y+L*.5*sin(an)-.02, L*.5, .28); q = a.twig(x, y, an, L, .005, TW, g.uniform(-.5, .5), 10); c0 = C[g.choice(4, p=[.4, .3, .18, .12])]
        for i, (px, py, pa) in enumerate(q):
            for sd in (-1, 1, -1, 1): c = c0*g.uniform(.82, 1.12); a.blade(px, py, pa+sd*g.uniform(.25, .85), w*g.uniform(.8, 1.25)*(1-.25*i/10), w*.2, c*.75, np.minimum(1, c*1.15), .8, .05, .35)
    for a.t in (0, 1):
        pts = a.twig(.5, 0, pi/2+.1*(1-2*a.t), .82, .011, TW, .25*(2*a.t-1), 10); todo = [(*pts[-1], .15)]
        for i, (x, y, an) in enumerate(pts[1:]):
            for sd in (-1, 1):
                L = (.44-.031*i)*g.uniform(.8, 1.08); t = an+sd*g.uniform(.65, 1.); todo.append((x, y, t, L))
                if L > .22: todo += [(x+L*.45*cos(t), y+L*.45*sin(t), t+sd*.75, L*.5), (x+L*.55*cos(t), y+L*.55*sin(t), t-sd*.75, L*.45)]
        for x, y, an, L in sorted(todo, key=lambda t: t[1]): frond(x, y, an, L, .045)
    a.save("Cedar_Leaves.png", (.58, .6, .6))
def f(n):
    r = .5*noise(n, 22, 3, 1)+.3*noise(n, 48, 6, 2)+.2*noise(n, 90, 20, 3); return np.clip(2*r-.5, 0, 1), (.2, .12, .08), (.64, .42, .28), .8+.4*noise(n, 5, 7, 6)
bark("Cedar_Bark.png", f)

R = seeded("shape"); V = VARIANT; H = SIZE[2]; RX = SIZE[0]/2-.25; BASE = (.27, .24)[V-1]; bend = lambda z: rad(z*.5, .07*sin(z*.45))
zs = [0, .3, .8, 1.6]+[H*(.17+.8*i/10) for i in range(11)]; k = Skeleton([bend(z)+UP*z for z in zs], [(.5-.45*(z/(H*.97))**.85) for z in zs], 3.6, .45, 7); k.roots(9, .95, .15, .45)
wide = lambda t: (min(1, .78+t*1.1) if t < .2 else (1-((t-.2)/.8)**1.45*.86)) if V == 1 else (.92 if t < .1 else 1-(t-.1)/.9*.92)      # crown radius from its base (0) to the top (1)
lv = Leaves(few=.46, big=1.5); pads = []; T = (8, 10)[V-1]
for j in range(T):
    t = j/(T-.35); w = RX*wide(t); m = max((2, 3)[V-1], round((5.2, 4.6)[V-1]*(1-t)**.6)); a0 = j*2.1+R.uniform(-.3, .3)
    for i in range(m):
        a = a0+2*pi*(i+R.uniform(-.2, .2))/m; q = w*R.uniform(.88, 1.1); z = H*(BASE+(1-BASE)*1.0*(t+R.uniform(-.035, .035)))
        pads.append((rad(a, q*.6, z), rad(a), max(.5, q*.44), max(.5, min(q*.5, 1.7)), 1-.38*t))
ends = [(k.grow(c-UP*.2, .1, only=lambda p, z=c.z: p.xy.length < .3 and p.z < z+.1, first=3, m=3, kink=.035, fall=1), c, o, p) for c, o, p, w, s in pads]
k.flesh(.075, .3, .4, .14)
for (e, c, o, p), (_, _, _, w, s) in zip(ends, pads):
    k.twigs(e, [c+rad(atan2(o.y, o.x)+t, p*.8, -.1) for t in (-.8, .8)], .03)
    lv.pad(c, (p*1.05, w, .5*s), round((14, 12)[V-1]+10*p), 1.6*s, 1.5*s, .22, .5, o, .16, 1.6, .22, .35)
lv.pad(Vector((*bend(H).xy, H*.925)), (.5, .5, 1.5), 26, 1.05, .9, .3, .3, None, 0, 2.3, 0, .3, comb=.7, stray=0)
finish(k, lv, "Leaves", clear=3)
