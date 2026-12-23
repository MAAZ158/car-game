# Bamboo after Maaz's sheet in "bamboo tree/": thin ringed stalks, bare below, drooping leaf plumes in the upper part. V1 straight stalk, V2 leaning
# stalk, V3 clump, V4 + V5 tall roadside clumps whose tops arch towards -Y (over the road), V6 the same height but straight. Leaf painter and cards: ../_Trees/kit.py
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Trees"))
from kit import *
NODE = .62                                                             # metres between two rings on a stalk; the stalk texture holds two of them
#            leaf tones, twig, four stalk tones (a quarter of the texture each), ring
VERSIONS = {"": ([(.33, .49, .11), (.47, .63, .16), (.6, .74, .21), (.74, .84, .31)], (.36, .42, .16), [(.36, .55, .17), (.27, .46, .17), (.25, .45, .22), (.5, .58, .2)], (.74, .72, .55)),
            "_Dry": ([(.56, .43, .22), (.68, .53, .28), (.78, .63, .36), (.85, .72, .46)], (.6, .46, .24), [(.76, .6, .3), (.68, .5, .23), (.8, .66, .38), (.63, .5, .27)], (.42, .29, .15))}
if PAINT:
    for ver, (C, TW, ST, RING) in VERSIONS.items():
        a = Art(4, C[1]); g = a.g; C = np.array(C)
        def fan(x, y, an, L):
            """a twig end: long narrow leaves spread like fingers, hanging a little"""
            for d in sorted((-1.25, -.85, -.5, -.18, .15, .48, .8, 1.2), key=lambda d: -abs(d)):
                c = C[g.choice(4, p=[.2, .35, .3, .15])]*g.uniform(.9, 1.1); l = L*g.uniform(.8, 1.12)*(1-.18*abs(d)); a.shade(x+l*.5*cos(an+d), y+l*.5*sin(an+d)-.01, l*.28, .12)
                a.blade(x, y, an+d+g.normal(0, .08), l, l*.074, np.minimum(1, c*.85), np.minimum(1, c*1.15), .75, .14, .4)
        for a.t in (0, 1):
            sg = 1-2*a.t; pts = a.twig(.5, 0, pi/2+.1*sg, .74, .008, TW, -.22*sg, 9); todo = [(*pts[-1], .27)]
            for i, (x, y, an) in enumerate(pts[1:-1]):
                for sd in (-1, 1):
                    e = a.twig(x, y, an+sd*g.uniform(.75, 1.1), (.33-.022*i)*g.uniform(.85, 1.1), .004, TW, -sd*.35, 5); todo += [(*e[-1], .23), (e[2][0], e[2][1], e[2][2]+sd*.5, .2), (x, y, an+sd*.45, .17)]
            for x, y, an, L in sorted(todo, key=lambda t: t[1]): fan(x, y, an, min(L, .98-y))
        a.save("Bamboo_Leaves%s.png" % ver, (.66, .7, .68), not ver)
        n = 512; y, x = np.mgrid[0:n, 0:n]/n; t = (y*2) % 1; q = (x*4).astype(int); up, dn = np.exp(-(t/.02)**2), np.exp(-((1-t)/.02)**2); bump = np.maximum(up, dn)
        s = .6*noise(n, 128, 3, 1)+.4*noise(n, 60, 8, 2); base = np.array(ST)[q]*(.8+.36*s)[..., None]*(1.06-.2*t)[..., None]          # a little darker towards the top of each joint
        bloom = np.exp(-((1-t)/.09)**2)*.3; base = base*(1-bloom[..., None])+np.array(RING)*bloom[..., None]                            # the pale dust under a ring
        base = base*(1-bump[..., None])+np.array(RING)*bump[..., None]; base *= (1-.6*np.exp(-((t-.035)/.012)**2))[..., None]
        px = np.dstack([np.clip(base, 0, 1), np.ones((n, n))])
        if ver: write_png(os.path.join(TEX, "Bamboo_Stalk%s.png" % ver), px)
        else: maps("Bamboo_Stalk.png", px, np.clip(.45+.1*s+.45*bump, 0, 1), P["materials"]["stalk"])

R = seeded("stalks%d" % VARIANT); lv = Leaves()
class Stalks: low, high = [], []
def stalk(x, y, h, r, reach, az, rings, first, n, L, power=2.3):
    """one stalk from (x, y): h high, its top `reach` m out along az; n leaf plumes of length L from height share `first` up to the tip"""
    o0 = Vector((x, y, 0)); at = lambda t: o0+rad(az, reach*t**power)+UP*h*(t-.1*min(1, reach/6)*t**4)/(1-.1*min(1, reach/6))
    ts = [0, min(.3, 3.6/h)]+[min(.3, 3.6/h)+(1-min(.3, 3.6/h))*(i/(rings-1)) for i in range(1, rings)]; rr = [r*(1-.82*t**1.5) for t in ts]
    m = 3 if LOD else 5; o = tube_along([at(t) for t in ts], rr, m); o["sides"] = m; col = R.randrange(4); d = [0]; off = R.randrange(2)/2
    for a, b in zip(ts, ts[1:]): d.append(d[-1]+(at(b)-at(a)).length/(2*NODE))
    u = lambda j: (col+.06+.88*abs(2*j/m-1))/4                          # there and back over one quarter: no seam
    o.data.uv_layers[0].data.foreach_set("uv", [c for i in range(len(ts)-1) for j in range(m) for c in (u(j), d[i]+off, u(j+1), d[i]+off, u(j+1), d[i+1]+off, u(j), d[i+1]+off)])
    a, b = cut(o, 1); Stalks.low.append(a); Stalks.high.append(b); a0 = R.uniform(0, 6)
    if LOD: n, L = max(3, round(n*.42)), L*1.3
    for i in range(n):
        s = (i+R.uniform(.1, .6))/n; t = first+(1-first)*s*.97; p = at(t); g = rad(a0+i*GOLD+R.uniform(-.3, .3)); l = L*(1-.38*s)*R.uniform(.85, 1.15); e = g+UP*R.uniform(.15, .5)
        for roll in ((0,) if LOD else (-.55, .6)): lv.spray(p, e+(rad(R.uniform(0, 6), .16)), l, l*.86, R.uniform(.5, .95), roll+R.gauss(0, .15), s < .3 and R.random() < .35, g*.8+UP, True)
    p = at(.96); d = (at(1)-at(.93)).normalized()
    for roll in ((0,) if LOD else (0, 1.5)): lv.spray(p, d, L*.75, L*.6, .4, roll, False, UP+d.cross(UP)*.2)

if VARIANT == 1: stalk(0, 0, 12, .095, .5, .4, 5 if LOD else 8, .6, 11, 1.75)
elif VARIANT == 2: stalk(0, 0, 12, .095, 2.2, 0, 5 if LOD else 8, .6, 11, 1.75, 1.7)
elif VARIANT == 3:
    for i in range(13): a, q = i*GOLD, 1.6*sqrt((i+.4)/13); stalk(q*cos(a), q*sin(a), 11.8*R.uniform(.84, 1), R.uniform(.075, .1), R.uniform(.3, 1.3), a+R.uniform(-.5, .5), 4 if LOD else 6, R.uniform(.52, .6), 8, 1.8)
elif VARIANT == 6:
    for i in range(12): a, q = i*GOLD, 2.3*sqrt((i+.4)/12); stalk(q*cos(a), q*sin(a), 21.5*R.uniform(.84, 1), R.uniform(.11, .145), R.uniform(.3, 1.5), a+R.uniform(-.6, .6), 5 if LOD else 8, R.uniform(.46, .56), 11, 2.7)
else:
    for i in range(11):                                                 # front stalks reach furthest, the ones behind stand steeper and fill the roof further out
        k = (i*5 % 11)/10; x = -2.8+5.6*(i+R.uniform(.2, .8))/11; y = -1.3+2.6*k; stalk(x, y, 21.5*R.uniform(.86, 1)*(1-.04*k), R.uniform(.11, .145), (11.9-6.3*k)*R.uniform(.88, 1.06), -pi/2+R.uniform(-.16, .16), 5 if LOD else 11, R.uniform(.4, .5), 12, 2.9)
finish(Stalks, lv)
for k in ("Trunk", "Branches"): bpy.data.objects[k].data.attributes.remove(bpy.data.objects[k].data.attributes["sharp_edge"])       # round stalks from 5 sides
